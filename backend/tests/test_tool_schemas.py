import pytest
from pydantic import ValidationError

from app.tools.impl import ToolContext
from app.tools.registry import TOOLS, run_tool
from app.tools.schemas import (
    AggregateIn,
    EscalateIn,
    FinalResponse,
    SearchKbIn,
    SummarizeIn,
)


def test_all_seven_tools_registered():
    assert set(TOOLS) == {
        "search_knowledge_base",
        "get_document_chunk",
        "sql_lookup_ticket",
        "sql_aggregate_query",
        "summarize_thread",
        "classify_intent",
        "escalate_to_human",
    }


def test_declarations_match_input_models():
    for spec in TOOLS.values():
        required = spec.parameters.get("required", [])
        props = spec.parameters["properties"]
        assert set(required) <= set(props), spec.name
        model_fields = set(spec.in_model.model_fields)
        assert set(props) <= model_fields, spec.name


def test_search_top_k_bounds():
    assert SearchKbIn(query="rate limits").top_k == 4
    with pytest.raises(ValidationError):
        SearchKbIn(query="x", top_k=50)
    with pytest.raises(ValidationError):
        SearchKbIn(query="")


def test_aggregate_rejects_unknown_template():
    with pytest.raises(ValidationError):
        AggregateIn(template="drop_all_tables")


def test_summarize_requires_exactly_one_input():
    with pytest.raises(ValidationError):
        SummarizeIn()
    with pytest.raises(ValidationError):
        SummarizeIn(ticket_id=482, text="both given")
    assert SummarizeIn(ticket_id=482).ticket_id == 482


def test_escalation_reason_min_length():
    with pytest.raises(ValidationError):
        EscalateIn(reason="meh")


def test_final_response_rejects_thin_answers():
    with pytest.raises(ValidationError):
        FinalResponse(answer="ok")
    r = FinalResponse(answer="Here is a proper answer with actual content in it.")
    assert r.escalated is False


def test_run_tool_invalid_args_reports_error():
    ctx = ToolContext(trace_id="test")
    ok, payload = run_tool("sql_lookup_ticket", {"ticket_id": "not-a-number"}, ctx)
    assert not ok
    assert payload["error"] == "invalid arguments"


def test_run_tool_unknown_tool():
    ctx = ToolContext(trace_id="test")
    ok, payload = run_tool("rm_rf", {}, ctx)
    assert not ok
    assert "unknown tool" in payload["error"]


def test_classify_intent_tool_runs_without_db():
    ctx = ToolContext(trace_id="test")
    ok, payload = run_tool("classify_intent", {"query": "compare ticket 402 and 415"}, ctx)
    assert ok
    assert payload["tier"] == "pro"
