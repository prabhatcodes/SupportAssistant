import random
import time
from dataclasses import dataclass, field
from typing import Any

from google import genai
from google.genai import errors, types

from app.config import settings

_client: genai.Client | None = None


def client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.gemini_api_key)
    return _client


def model_for_tier(tier: str) -> str:
    return settings.pro_model if tier == "pro" else settings.flash_model


@dataclass
class LlmResult:
    text: str
    function_calls: list[types.FunctionCall]
    tokens_in: int
    tokens_out: int
    content: types.Content | None = None


@dataclass
class UsageTally:
    tokens_in: int = 0
    tokens_out: int = 0
    calls_by_model: dict[str, int] = field(default_factory=dict)

    def add(self, model: str, result: "LlmResult") -> None:
        self.tokens_in += result.tokens_in
        self.tokens_out += result.tokens_out
        self.calls_by_model[model] = self.calls_by_model.get(model, 0) + 1


RETRYABLE = {429, 500, 503}


def generate(
    tier: str,
    contents: list[types.Content] | str,
    tools: list[dict[str, Any]] | None = None,
    system: str | None = None,
    temperature: float = 0.2,
) -> LlmResult:
    model = model_for_tier(tier)
    declared = [types.FunctionDeclaration(**t) for t in tools] if tools else None
    config = types.GenerateContentConfig(
        temperature=temperature,
        system_instruction=system,
        tools=[types.Tool(function_declarations=declared)] if declared else None,
    )

    for attempt in range(4):
        try:
            resp = client().models.generate_content(model=model, contents=contents, config=config)
            return _to_result(resp)
        except errors.APIError as e:
            if e.code not in RETRYABLE or attempt == 3:
                raise
            # free-tier 429s are the norm, not the exception; back off generously
            delay = min(2**attempt * 2 + random.uniform(0, 1), 30)
            time.sleep(delay)
    raise RuntimeError("retries exhausted")


def _to_result(resp: types.GenerateContentResponse) -> LlmResult:
    calls: list[types.FunctionCall] = []
    text_parts: list[str] = []
    content = None
    if resp.candidates:
        content = resp.candidates[0].content
        for part in (content.parts if content else None) or []:
            if part.function_call:
                calls.append(part.function_call)
            elif part.text:
                text_parts.append(part.text)

    usage = resp.usage_metadata
    return LlmResult(
        text="".join(text_parts),
        function_calls=calls,
        tokens_in=(usage.prompt_token_count or 0) if usage else 0,
        tokens_out=(usage.candidates_token_count or 0) if usage else 0,
        content=content,
    )
