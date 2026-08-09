import json
import uuid
from dataclasses import dataclass, field

from sqlalchemy import func, select

from app import llm
from app.db import db_session
from app.embeddings import embed_one
from app.models import KbChunk, KbDocument, Ticket
from app.redis_client import get_redis
from app.routing import classify
from app.tools.schemas import (
    AggregateIn,
    AggregateOut,
    ClassifyIntentIn,
    ClassifyIntentOut,
    EscalateIn,
    EscalateOut,
    GetChunkIn,
    GetChunkOut,
    KbHit,
    LookupTicketIn,
    LookupTicketOut,
    SearchKbIn,
    SearchKbOut,
    SummarizeIn,
    SummarizeOut,
    TicketRecord,
)


@dataclass
class ToolContext:
    trace_id: str
    usage: llm.UsageTally = field(default_factory=llm.UsageTally)


def search_knowledge_base(args: SearchKbIn, ctx: ToolContext) -> SearchKbOut:
    vec = embed_one(args.query)
    with db_session() as db:
        dist = KbDocument.embedding.cosine_distance(vec).label("dist")
        rows = db.execute(select(KbDocument, dist).order_by(dist).limit(args.top_k)).all()
        counts: dict[int, int] = {
            row[0]: row[1]
            for row in db.execute(select(KbChunk.doc_id, func.count()).group_by(KbChunk.doc_id))
        }
        hits = [
            KbHit(
                doc_id=doc.id,
                title=doc.title,
                snippet=doc.content[:280],
                score=round(1 - d, 4),
                chunk_count=counts.get(doc.id, 0),
            )
            for doc, d in rows
        ]
    return SearchKbOut(hits=hits)


def get_document_chunk(args: GetChunkIn, ctx: ToolContext) -> GetChunkOut:
    with db_session() as db:
        row = db.execute(
            select(KbChunk, KbDocument.title)
            .join(KbDocument, KbChunk.doc_id == KbDocument.id)
            .where(KbChunk.doc_id == args.doc_id, KbChunk.chunk_index == args.chunk_id)
        ).first()
        if row is None:
            raise LookupError(f"no chunk {args.chunk_id} in document {args.doc_id}")
        chunk, title = row
    return GetChunkOut(
        doc_id=args.doc_id, chunk_id=args.chunk_id, title=title, text=chunk.chunk_text
    )


def sql_lookup_ticket(args: LookupTicketIn, ctx: ToolContext) -> LookupTicketOut:
    with db_session() as db:
        t = db.get(Ticket, args.ticket_id)
        if t is None:
            return LookupTicketOut(found=False)
        record = TicketRecord.model_validate(t, from_attributes=True)
    return LookupTicketOut(found=True, ticket=record)


def sql_aggregate_query(args: AggregateIn, ctx: ToolContext) -> AggregateOut:
    with db_session() as db:
        if args.template == "count_by_status":
            q = select(Ticket.status, func.count()).group_by(Ticket.status)
            if args.category:
                q = q.where(Ticket.category == args.category)
            rows = [{"status": s, "count": c} for s, c in db.execute(q)]

        elif args.template == "count_by_category":
            q = select(Ticket.category, func.count()).group_by(Ticket.category)
            if args.status:
                q = q.where(Ticket.status == args.status)
            rows = [{"category": cat, "count": c} for cat, c in db.execute(q)]

        elif args.template == "avg_resolution_hours":
            hours = func.avg(func.extract("epoch", Ticket.resolved_at - Ticket.created_at) / 3600)
            q = select(hours).where(Ticket.resolved_at.is_not(None))
            if args.category:
                q = q.where(Ticket.category == args.category)
            avg = db.scalar(q)
            rows = [{"avg_resolution_hours": round(float(avg), 1) if avg is not None else None}]

        elif args.template == "resolved_in_category":
            if not args.category:
                raise ValueError("resolved_in_category requires a category")
            tq = (
                select(Ticket)
                .where(Ticket.category == args.category, Ticket.status.in_(["resolved", "closed"]))
                .order_by(Ticket.resolved_at.desc())
                .limit(args.limit)
            )
            rows = [
                {
                    "id": t.id,
                    "subject": t.subject,
                    "status": t.status,
                    "resolved_at": t.resolved_at.isoformat() if t.resolved_at else None,
                }
                for t in db.scalars(tq)
            ]

        elif args.template == "oldest_open":
            tq = (
                select(Ticket)
                .where(Ticket.status == "open")
                .order_by(Ticket.created_at.asc())
                .limit(args.limit)
            )
            rows = [
                {
                    "id": t.id,
                    "subject": t.subject,
                    "category": t.category,
                    "created_at": t.created_at.isoformat(),
                }
                for t in db.scalars(tq)
            ]

        else:
            raise ValueError(f"unknown template {args.template}")

    return AggregateOut(template=args.template, rows=rows)


def summarize_thread(args: SummarizeIn, ctx: ToolContext) -> SummarizeOut:
    if args.ticket_id is not None:
        with db_session() as db:
            t = db.get(Ticket, args.ticket_id)
            if t is None:
                raise LookupError(f"ticket {args.ticket_id} not found")
            text = f"[{t.status}/{t.category}] {t.subject}\n\n{t.body}"
    else:
        text = args.text or ""

    result = llm.generate(
        "flash",
        f"Summarize this support content in 2-3 sentences. Keep concrete details "
        f"(ids, numbers, error messages):\n\n{text}",
        temperature=0.1,
    )
    ctx.usage.add(llm.model_for_tier("flash"), result)
    return SummarizeOut(summary=result.text.strip())


def classify_intent(args: ClassifyIntentIn, ctx: ToolContext) -> ClassifyIntentOut:
    d = classify(args.query)
    return ClassifyIntentOut(
        intent=d.intent, tier=d.tier, ticket_ids=d.ticket_ids, reasons=d.reasons
    )


def escalate_to_human(args: EscalateIn, ctx: ToolContext) -> EscalateOut:
    ref = f"ESC-{uuid.uuid4().hex[:8]}"
    entry = {
        "reference": ref,
        "trace_id": ctx.trace_id,
        "reason": args.reason,
        "ticket_id": args.ticket_id,
    }
    try:
        get_redis().lpush("escalations", json.dumps(entry))
    except Exception:
        pass  # escalation must not fail because redis is down; the reference still goes back
    return EscalateOut(escalated=True, reference=ref)
