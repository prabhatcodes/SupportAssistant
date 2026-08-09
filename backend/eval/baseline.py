"""Single-agent baseline: one flash-tier agent, all tools, no routing or validation."""

from google.genai import types

from app import llm
from app.tools.impl import ToolContext
from app.tools.registry import TOOLS, declarations, run_tool

SYSTEM = (
    "You are a support assistant for Beacon, an analytics product. Answer the user's "
    "question using the available tools. Cite ticket ids and article titles you used."
)


def baseline_answer(query: str, max_rounds: int = 6) -> str:
    ctx = ToolContext(trace_id="baseline")
    tools = declarations(list(TOOLS))
    contents: list[types.Content] = [types.Content(role="user", parts=[types.Part(text=query)])]

    for _ in range(max_rounds):
        result = llm.generate("flash", contents, tools=tools, system=SYSTEM)
        if not result.function_calls:
            return result.text.strip()
        if result.content is not None:
            contents.append(result.content)
        parts = []
        for call in result.function_calls:
            _, payload = run_tool(call.name or "", dict(call.args or {}), ctx)
            parts.append(types.Part.from_function_response(name=call.name or "", response=payload))
        contents.append(types.Content(role="user", parts=parts))

    return ""
