import json
from typing import Any

from google.genai import types

from app import llm
from app.telemetry import agent_span
from app.tools.impl import ToolContext
from app.tools.registry import declarations, run_tool

WORKER_TOOLS = {
    "retrieval": ["search_knowledge_base", "get_document_chunk"],
    "sql": ["sql_lookup_ticket", "sql_aggregate_query"],
    "summarization": ["summarize_thread"],
}

WORKER_PROMPTS = {
    "retrieval": (
        "You are the retrieval worker for a support assistant. Search the knowledge base for "
        "material relevant to the user's question. Pull full chunks when a snippet looks "
        "relevant but is cut off. When you have enough material, reply with a short note "
        "listing what you found and which doc ids/titles are relevant. Do not answer the user "
        "directly."
    ),
    "sql": (
        "You are the ticket-database worker for a support assistant. Look up the tickets and "
        "aggregations needed for the user's question using the available tools. For 'similar "
        "tickets' requests, use resolved_in_category with the ticket's category. When done, "
        "reply with a short factual note of what you found. Do not answer the user directly."
    ),
    "summarization": (
        "You are the summarization worker for a support assistant. Use summarize_thread to "
        "condense the tickets or text indicated by the conversation so far, then reply with "
        "the summaries. Do not answer the user directly."
    ),
}


def run_worker(
    worker: str,
    query: str,
    tier: str,
    evidence: list[dict[str, Any]],
    ctx: ToolContext,
    max_rounds: int = 6,
) -> tuple[list[dict[str, Any]], int]:
    """Run one worker's function-calling loop. Returns (new evidence, schema failure count)."""
    tool_names = WORKER_TOOLS[worker]
    tools = declarations(tool_names)

    user_text = f"User question: {query}"
    if evidence:
        prior = json.dumps(evidence[-6:], default=str)[:4000]
        user_text += f"\n\nFindings from earlier workers: {prior}"

    contents: list[types.Content] = [types.Content(role="user", parts=[types.Part(text=user_text)])]
    collected: list[dict[str, Any]] = []
    schema_failures = 0
    invalid_attempts: dict[str, int] = {}

    for _ in range(max_rounds):
        result = llm.generate(tier, contents, tools=tools, system=WORKER_PROMPTS[worker])
        ctx.usage.add(llm.model_for_tier(tier), result)

        if not result.function_calls:
            if result.text:
                collected.append({"worker": worker, "note": result.text.strip()})
            break

        if result.content is not None:
            contents.append(result.content)

        response_parts = []
        for call in result.function_calls:
            name = call.name or ""
            raw_args = dict(call.args or {})
            if name not in tool_names:
                ok, payload = False, {"error": f"tool {name} not available to this worker"}
            else:
                with agent_span(ctx.trace_id, f"worker.{worker}", tool=name):
                    ok, payload = run_tool(name, raw_args, ctx)

            if not ok and "invalid arguments" in str(payload.get("error", "")):
                invalid_attempts[name] = invalid_attempts.get(name, 0) + 1
                if invalid_attempts[name] >= 2:
                    schema_failures += 1
            if ok:
                collected.append(
                    {"worker": worker, "tool": name, "args": raw_args, "result": payload}
                )

            response_parts.append(types.Part.from_function_response(name=name, response=payload))
        contents.append(types.Content(role="user", parts=response_parts))

        if schema_failures:
            break

    return collected, schema_failures
