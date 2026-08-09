import json
import re
import uuid
from collections.abc import Hashable
from typing import Any

from google.genai import errors as genai_errors
from langgraph.graph import END, StateGraph
from pydantic import ValidationError

from app import llm
from app.agents.state import AgentState
from app.agents.workers import WORKER_TOOLS, run_worker
from app.config import settings
from app.routing import classify, detect_intents
from app.telemetry import agent_span
from app.tools.impl import ToolContext
from app.tools.registry import run_tool
from app.tools.schemas import FinalResponse

COMPOSE_PROMPT = (
    "You are a support assistant for Beacon, an analytics product. Answer the user's question "
    "using ONLY the evidence collected below. Cite ticket ids and article titles you relied on. "
    "If the evidence does not contain the answer, say so plainly.\n\n"
    'Respond with JSON only, shaped as: {"answer": "...", "sources": ["..."]}\n'
    "The answer must be a complete, helpful reply of at least a couple of sentences."
)


def _plan_from_intents(intents: list[str]) -> list[str]:
    plan = []
    if "ticket" in intents or "aggregate" in intents:
        plan.append("sql")
    if "kb" in intents:
        plan.append("retrieval")
    if "summarize" in intents:
        plan.append("summarization")
    return plan or ["retrieval"]


def supervisor_node(state: AgentState) -> dict[str, Any]:
    decision = classify(state["query"])
    intents = detect_intents(state["query"])
    plan = _plan_from_intents(intents)
    with agent_span(
        state["trace_id"],
        "supervisor",
        model=llm.model_for_tier(decision.tier),
        routing_reason=decision.reason_text,
    ):
        pass
    return {
        "tier": decision.tier,
        "intent": decision.intent,
        "ticket_ids": decision.ticket_ids,
        "routing_reason": decision.reason_text,
        "plan": plan,
        "step": 0,
        "evidence": [],
        "tool_failures": 0,
        "retry_count": 0,
        "response": None,
    }


def make_worker_node(worker: str):
    def node(state: AgentState) -> dict[str, Any]:
        ctx = ToolContext(trace_id=state["trace_id"])
        with agent_span(state["trace_id"], f"worker.{worker}") as span:
            try:
                collected, failures = run_worker(
                    worker,
                    state["query"],
                    state["tier"],
                    state.get("evidence", []),
                    ctx,
                    max_rounds=settings.max_tool_rounds,
                )
            except genai_errors.APIError as e:
                # model unavailable even after backoff — hand off instead of 500ing
                collected = [{"worker": worker, "note": f"model call failed: {e.code}"}]
                failures = 1
            span.set_attribute("app.model", llm.model_for_tier(state["tier"]))
            span.set_attribute("app.tokens_in", ctx.usage.tokens_in)
            span.set_attribute("app.tokens_out", ctx.usage.tokens_out)
        return {
            "evidence": state.get("evidence", []) + collected,
            "tool_failures": state.get("tool_failures", 0) + failures,
            "step": state.get("step", 0) + 1,
        }

    return node


def _extract_json(text: str) -> dict[str, Any]:
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if not m:
        raise ValueError("no JSON object in model output")
    return json.loads(m.group(0))


def compose_node(state: AgentState) -> dict[str, Any]:
    evidence = json.dumps(state.get("evidence", []), default=str)[:12000]
    prompt = f"User question: {state['query']}\n\nEvidence:\n{evidence}"
    if state.get("validation_error"):
        prompt += (
            f"\n\nYour previous reply failed validation: {state['validation_error']}. "
            "Return valid JSON with a substantive answer this time."
        )

    ctx = ToolContext(trace_id=state["trace_id"])
    with agent_span(
        state["trace_id"],
        "compose",
        model=llm.model_for_tier(state["tier"]),
        retry_count=state.get("retry_count", 0),
    ) as span:
        try:
            result = llm.generate(state["tier"], prompt, system=COMPOSE_PROMPT, temperature=0.3)
        except genai_errors.APIError as e:
            return {
                "retry_count": state.get("retry_count", 0) + 2,
                "validation_error": f"model call failed: {e.code}",
                "response": None,
            }
        ctx.usage.add(llm.model_for_tier(state["tier"]), result)
        span.set_attribute("app.tokens_in", result.tokens_in)
        span.set_attribute("app.tokens_out", result.tokens_out)

    try:
        payload = _extract_json(result.text)
        final = FinalResponse.model_validate(payload)
    except (ValueError, ValidationError) as e:
        return {
            "retry_count": state.get("retry_count", 0) + 1,
            "validation_error": str(e)[:500],
            "response": None,
        }
    return {"response": final.model_dump(), "validation_error": None}


def escalate_node(state: AgentState) -> dict[str, Any]:
    reason = state.get("validation_error") or "tool schema failures exceeded retry budget"
    ticket_id = state["ticket_ids"][0] if state.get("ticket_ids") else None
    ctx = ToolContext(trace_id=state["trace_id"])
    with agent_span(state["trace_id"], "escalate", tool="escalate_to_human"):
        ok, payload = run_tool(
            "escalate_to_human",
            {"reason": f"automated fallback: {reason}", "ticket_id": ticket_id},
            ctx,
        )
    ref = payload.get("reference", "unavailable") if ok else "unavailable"
    final = FinalResponse(
        answer=(
            "I wasn't able to produce a reliable answer for this, so I've handed it to a "
            f"human agent. Your reference is {ref} — someone will follow up on this ticket."
        ),
        sources=[],
        escalated=True,
    )
    return {"response": final.model_dump()}


def next_step(state: AgentState) -> str:
    if state.get("tool_failures", 0) > 0:
        return "escalate"
    plan = state.get("plan", [])
    step = state.get("step", 0)
    if step < len(plan):
        return plan[step]
    return "compose"


def after_compose(state: AgentState) -> str:
    if state.get("response"):
        return "done"
    if state.get("retry_count", 0) <= 1:
        return "retry"
    return "escalate"


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("supervisor", supervisor_node)
    for worker in WORKER_TOOLS:
        g.add_node(worker, make_worker_node(worker))
    g.add_node("compose", compose_node)
    g.add_node("escalate", escalate_node)

    g.set_entry_point("supervisor")
    route_map: dict[Hashable, str] = {w: w for w in WORKER_TOOLS}
    route_map["compose"] = "compose"
    route_map["escalate"] = "escalate"
    g.add_conditional_edges("supervisor", next_step, route_map)
    for worker in WORKER_TOOLS:
        g.add_conditional_edges(worker, next_step, route_map)
    g.add_conditional_edges(
        "compose", after_compose, {"done": END, "retry": "compose", "escalate": "escalate"}
    )
    g.add_edge("escalate", END)
    return g.compile()


graph = build_graph()


def answer_query(query: str, trace_id: str | None = None) -> dict[str, Any]:
    trace_id = trace_id or uuid.uuid4().hex
    state: AgentState = {"query": query, "trace_id": trace_id}
    final = graph.invoke(state)
    response = final.get("response") or {
        "answer": "Something went wrong and no response was produced. Please try again.",
        "sources": [],
        "escalated": False,
    }
    return {
        "trace_id": trace_id,
        "tier": final.get("tier"),
        "routing_reason": final.get("routing_reason"),
        **response,
    }


def stream_query(query: str, trace_id: str | None = None):
    """Yields (node_name, partial_state) tuples as the graph executes."""
    trace_id = trace_id or uuid.uuid4().hex
    state: AgentState = {"query": query, "trace_id": trace_id}
    for update in graph.stream(state):
        for node, delta in update.items():
            yield trace_id, node, delta
