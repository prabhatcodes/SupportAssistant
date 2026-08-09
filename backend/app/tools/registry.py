from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, ValidationError

from app.tools import impl
from app.tools.impl import ToolContext
from app.tools.schemas import (
    AggregateIn,
    ClassifyIntentIn,
    EscalateIn,
    GetChunkIn,
    LookupTicketIn,
    SearchKbIn,
    SummarizeIn,
)


@dataclass
class ToolSpec:
    name: str
    description: str
    in_model: type[BaseModel]
    handler: Callable[[Any, ToolContext], BaseModel]
    parameters: dict[str, Any]


TOOLS: dict[str, ToolSpec] = {}


def _register(spec: ToolSpec) -> None:
    TOOLS[spec.name] = spec


_register(
    ToolSpec(
        name="search_knowledge_base",
        description="Semantic search over help articles. Returns ranked documents with snippets.",
        in_model=SearchKbIn,
        handler=impl.search_knowledge_base,
        parameters={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "natural language search query"},
                "top_k": {"type": "integer", "description": "number of results, 1-10, default 4"},
            },
            "required": ["query"],
        },
    )
)

_register(
    ToolSpec(
        name="get_document_chunk",
        description="Fetch the full text of one chunk of a knowledge base document, "
        "by document id and zero-based chunk index. Use after search to pull complete context.",
        in_model=GetChunkIn,
        handler=impl.get_document_chunk,
        parameters={
            "type": "object",
            "properties": {
                "doc_id": {"type": "integer"},
                "chunk_id": {"type": "integer", "description": "zero-based chunk index"},
            },
            "required": ["doc_id", "chunk_id"],
        },
    )
)

_register(
    ToolSpec(
        name="sql_lookup_ticket",
        description="Fetch a single support ticket by its numeric id.",
        in_model=LookupTicketIn,
        handler=impl.sql_lookup_ticket,
        parameters={
            "type": "object",
            "properties": {"ticket_id": {"type": "integer"}},
            "required": ["ticket_id"],
        },
    )
)

_register(
    ToolSpec(
        name="sql_aggregate_query",
        description="Run one of a fixed set of ticket aggregations. Templates: "
        "count_by_status, count_by_category, avg_resolution_hours, "
        "resolved_in_category (recent resolved/closed tickets in a category, use for finding "
        "tickets similar to a given one), oldest_open.",
        in_model=AggregateIn,
        handler=impl.sql_aggregate_query,
        parameters={
            "type": "object",
            "properties": {
                "template": {
                    "type": "string",
                    "enum": [
                        "count_by_status",
                        "count_by_category",
                        "avg_resolution_hours",
                        "resolved_in_category",
                        "oldest_open",
                    ],
                },
                "status": {"type": "string", "description": "optional status filter"},
                "category": {"type": "string", "description": "optional category filter"},
                "limit": {"type": "integer", "description": "row limit, default 5"},
            },
            "required": ["template"],
        },
    )
)

_register(
    ToolSpec(
        name="summarize_thread",
        description="Condense a ticket (by id) or a block of text into a short summary.",
        in_model=SummarizeIn,
        handler=impl.summarize_thread,
        parameters={
            "type": "object",
            "properties": {
                "ticket_id": {"type": "integer"},
                "text": {"type": "string"},
            },
        },
    )
)

_register(
    ToolSpec(
        name="classify_intent",
        description="Classify a user query's intent and complexity tier.",
        in_model=ClassifyIntentIn,
        handler=impl.classify_intent,
        parameters={
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
    )
)

_register(
    ToolSpec(
        name="escalate_to_human",
        description="Hand the conversation to a human agent. Use when the request cannot be "
        "answered from available tools or repeatedly fails validation.",
        in_model=EscalateIn,
        handler=impl.escalate_to_human,
        parameters={
            "type": "object",
            "properties": {
                "reason": {"type": "string"},
                "ticket_id": {"type": "integer"},
            },
            "required": ["reason"],
        },
    )
)


def declarations(names: list[str]) -> list[dict[str, Any]]:
    return [
        {
            "name": TOOLS[n].name,
            "description": TOOLS[n].description,
            "parameters": TOOLS[n].parameters,
        }
        for n in names
    ]


def run_tool(name: str, raw_args: dict[str, Any], ctx: ToolContext) -> tuple[bool, dict[str, Any]]:
    spec = TOOLS.get(name)
    if spec is None:
        return False, {"error": f"unknown tool: {name}"}
    try:
        args = spec.in_model.model_validate(raw_args)
    except ValidationError as e:
        return False, {"error": "invalid arguments", "detail": e.errors(include_url=False)}
    try:
        out = spec.handler(args, ctx)
    except (LookupError, ValueError) as e:
        return False, {"error": str(e)}
    except Exception as e:  # a tool blowing up shouldn't take the whole request down
        return False, {"error": f"tool failed: {type(e).__name__}: {e}"}
    return True, out.model_dump(mode="json")
