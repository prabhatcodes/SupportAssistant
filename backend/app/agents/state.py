from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    query: str
    trace_id: str
    tier: str
    intent: str
    ticket_ids: list[int]
    routing_reason: str
    plan: list[str]
    step: int
    evidence: list[dict[str, Any]]
    tool_failures: int
    response: dict[str, Any] | None
    validation_error: str | None
    retry_count: int
