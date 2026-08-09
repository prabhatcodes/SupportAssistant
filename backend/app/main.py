import asyncio
import hashlib
import json

from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import case, func, select

from app.agents.graph import answer_query, stream_query
from app.config import settings
from app.db import db_session
from app.embeddings import embed_one
from app.models import TelemetryRow
from app.redis_client import get_redis

app = FastAPI(title="Beacon Support Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def warm_embedder() -> None:
    embed_one("warmup")


class QueryIn(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    session_id: str | None = None


class QueryOut(BaseModel):
    answer: str
    sources: list[str]
    escalated: bool
    trace_id: str
    tier: str | None
    routing_reason: str | None


def _check_rate_limit(ip: str) -> None:
    r = get_redis()
    key = f"rl:{ip}"
    try:
        n = r.incr(key)
        if n == 1:
            r.expire(key, 60)
    except Exception:
        return  # redis down shouldn't take the API with it
    if n > settings.rate_limit_per_min:
        raise HTTPException(429, "rate limit exceeded, try again in a minute")


def _with_history(query: str, session_id: str | None) -> str:
    if not session_id:
        return query
    r = get_redis()
    try:
        history = [str(h) for h in r.lrange(f"hist:{session_id}", 0, 3)]
    except Exception:
        return query
    if not history:
        return query
    turns = "\n".join(reversed(history))
    return f"Earlier in this conversation:\n{turns}\n\nCurrent question: {query}"


def _store_history(session_id: str | None, query: str, answer: str) -> None:
    if not session_id:
        return
    r = get_redis()
    try:
        r.lpush(f"hist:{session_id}", f"Q: {query}\nA: {answer[:300]}")
        r.ltrim(f"hist:{session_id}", 0, 7)
        r.expire(f"hist:{session_id}", 3600)
    except Exception:
        pass


@app.post("/query", response_model=QueryOut)
def post_query(body: QueryIn, request: Request) -> QueryOut:
    ip = request.client.host if request.client else "unknown"
    _check_rate_limit(ip)

    r = get_redis()
    dedup_key = "q:" + hashlib.sha256(f"{body.session_id}:{body.query}".encode()).hexdigest()
    try:
        cached = r.get(dedup_key)
        if cached:
            return QueryOut(**json.loads(cached))
    except Exception:
        pass

    result = answer_query(_with_history(body.query, body.session_id))
    out = QueryOut(**result)
    _store_history(body.session_id, body.query, out.answer)
    try:
        r.setex(dedup_key, 15, out.model_dump_json())
    except Exception:
        pass
    return out


@app.websocket("/stream")
async def ws_stream(ws: WebSocket) -> None:
    await ws.accept()
    try:
        while True:
            msg = await ws.receive_json()
            query = str(msg.get("query", "")).strip()
            if not query:
                await ws.send_json({"type": "error", "detail": "empty query"})
                continue
            loop = asyncio.get_running_loop()
            events: asyncio.Queue = asyncio.Queue()

            def produce(q=query, lp=loop, out=events) -> None:
                try:
                    for item in stream_query(q):
                        lp.call_soon_threadsafe(out.put_nowait, item)
                except Exception as e:
                    lp.call_soon_threadsafe(out.put_nowait, ("error", str(e), None))
                finally:
                    lp.call_soon_threadsafe(out.put_nowait, None)

            producer = asyncio.create_task(asyncio.to_thread(produce))

            trace_id = None
            final = None
            while True:
                item = await events.get()
                if item is None:
                    break
                tid, node, delta = item
                if tid == "error":
                    await ws.send_json({"type": "error", "detail": node})
                    break
                trace_id = tid
                payload: dict = {"type": "node", "node": node, "trace_id": tid}
                if node == "supervisor":
                    payload["tier"] = delta.get("tier")
                    payload["routing_reason"] = delta.get("routing_reason")
                    payload["plan"] = delta.get("plan")
                if isinstance(delta, dict) and delta.get("response"):
                    final = delta["response"]
                await ws.send_json(payload)
            await producer
            await ws.send_json({"type": "final", "trace_id": trace_id, "response": final})
    except WebSocketDisconnect:
        return


FLASH_COST_IN = settings.flash_price_in / 1_000_000
FLASH_COST_OUT = settings.flash_price_out / 1_000_000
PRO_COST_IN = settings.pro_price_in / 1_000_000
PRO_COST_OUT = settings.pro_price_out / 1_000_000


@app.get("/telemetry/summary")
def telemetry_summary() -> dict:
    with db_session() as db:
        total_traces = db.scalar(select(func.count(func.distinct(TelemetryRow.trace_id)))) or 0

        is_pro = TelemetryRow.model_used == settings.pro_model
        per_model = db.execute(
            select(
                case((is_pro, "pro"), else_="flash").label("tier"),
                func.count(),
                func.sum(TelemetryRow.tokens_in),
                func.sum(TelemetryRow.tokens_out),
            )
            .where(TelemetryRow.model_used.is_not(None), TelemetryRow.tokens_in > 0)
            .group_by("tier")
        ).all()

        avg_latency = db.scalar(
            select(func.avg(TelemetryRow.latency_ms)).where(TelemetryRow.agent_name == "compose")
        )
        retries = db.scalar(select(func.count()).where(TelemetryRow.retry_count > 0)) or 0
        escalations = (
            db.scalar(select(func.count()).where(TelemetryRow.agent_name == "escalate")) or 0
        )

    tiers = {
        row[0]: {"calls": row[1], "tokens_in": int(row[2] or 0), "tokens_out": int(row[3] or 0)}
        for row in per_model
    }
    flash = tiers.get("flash", {"calls": 0, "tokens_in": 0, "tokens_out": 0})
    pro = tiers.get("pro", {"calls": 0, "tokens_in": 0, "tokens_out": 0})

    actual_cost = (
        flash["tokens_in"] * FLASH_COST_IN
        + flash["tokens_out"] * FLASH_COST_OUT
        + pro["tokens_in"] * PRO_COST_IN
        + pro["tokens_out"] * PRO_COST_OUT
    )
    all_pro_cost = (flash["tokens_in"] + pro["tokens_in"]) * PRO_COST_IN + (
        flash["tokens_out"] + pro["tokens_out"]
    ) * PRO_COST_OUT

    return {
        "total_queries": total_traces,
        "flash": flash,
        "pro": pro,
        "avg_compose_latency_ms": round(float(avg_latency), 1) if avg_latency else None,
        "retried_calls": retries,
        "escalations": escalations,
        "estimated_cost_usd": round(actual_cost, 6),
        "all_pro_baseline_usd": round(all_pro_cost, 6),
        "cost_saved_usd": round(all_pro_cost - actual_cost, 6),
    }


def _tier_of(model: str | None) -> str | None:
    if model == settings.pro_model:
        return "pro"
    if model == settings.flash_model:
        return "flash"
    return None


@app.get("/telemetry/recent")
def telemetry_recent(limit: int = 20) -> list[dict]:
    with db_session() as db:
        latest = (
            select(
                TelemetryRow.trace_id,
                func.max(TelemetryRow.timestamp).label("ts"),
            )
            .group_by(TelemetryRow.trace_id)
            .order_by(func.max(TelemetryRow.timestamp).desc())
            .limit(limit)
            .subquery()
        )
        rows = (
            db.execute(
                select(TelemetryRow)
                .join(latest, TelemetryRow.trace_id == latest.c.trace_id)
                .order_by(latest.c.ts.desc(), TelemetryRow.id.asc())
            )
            .scalars()
            .all()
        )

    traces: dict[str, dict] = {}
    for row in rows:
        t = traces.setdefault(
            row.trace_id,
            {
                "trace_id": row.trace_id,
                "started_at": row.timestamp.isoformat(),
                "steps": [],
                "tokens_in": 0,
                "tokens_out": 0,
                "latency_ms": 0,
                "retries": 0,
                "routing_reason": None,
                "model_used": None,
            },
        )
        t["steps"].append(
            {
                "agent": row.agent_name,
                "tool": row.tool_name,
                "model": row.model_used,
                "tier": _tier_of(row.model_used),
                "tokens_in": row.tokens_in,
                "tokens_out": row.tokens_out,
                "latency_ms": row.latency_ms,
            }
        )
        t["tokens_in"] += row.tokens_in
        t["tokens_out"] += row.tokens_out
        if row.tool_name is None:
            t["latency_ms"] += row.latency_ms
        if row.retry_count:
            t["retries"] = max(t["retries"], row.retry_count)
        if row.routing_reason:
            t["routing_reason"] = row.routing_reason
        if row.model_used and row.agent_name != "supervisor":
            t["model_used"] = row.model_used
            t["tier"] = _tier_of(row.model_used)

    return list(traces.values())


@app.get("/health")
def health() -> dict:
    return {"ok": True}
