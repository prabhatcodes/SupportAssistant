from collections.abc import Iterator, Sequence
from contextlib import contextmanager

from opentelemetry import trace
from opentelemetry.sdk.trace import ReadableSpan, TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, SpanExporter, SpanExportResult

from app.db import db_session
from app.models import TelemetryRow


def _as_int(value: object) -> int:
    return int(value) if isinstance(value, int | float) else 0


class PostgresSpanExporter(SpanExporter):
    def export(self, spans: Sequence[ReadableSpan]) -> SpanExportResult:
        rows = []
        for s in spans:
            attrs = s.attributes or {}
            trace_id = attrs.get("app.trace_id")
            if not trace_id:
                continue
            latency_ms = 0
            if s.end_time and s.start_time:
                latency_ms = int((s.end_time - s.start_time) / 1_000_000)
            rows.append(
                TelemetryRow(
                    trace_id=str(trace_id),
                    agent_name=str(attrs.get("app.agent", s.name)),
                    tool_name=str(attrs["app.tool"]) if "app.tool" in attrs else None,
                    model_used=str(attrs["app.model"]) if "app.model" in attrs else None,
                    routing_reason=(
                        str(attrs["app.routing_reason"])[:300]
                        if "app.routing_reason" in attrs
                        else None
                    ),
                    tokens_in=_as_int(attrs.get("app.tokens_in", 0)),
                    tokens_out=_as_int(attrs.get("app.tokens_out", 0)),
                    latency_ms=latency_ms,
                    retry_count=_as_int(attrs.get("app.retry_count", 0)),
                )
            )
        if not rows:
            return SpanExportResult.SUCCESS
        try:
            with db_session() as db:
                db.add_all(rows)
        except Exception:
            return SpanExportResult.FAILURE
        return SpanExportResult.SUCCESS

    def shutdown(self) -> None:
        pass


_provider = TracerProvider()
_provider.add_span_processor(SimpleSpanProcessor(PostgresSpanExporter()))
tracer = trace.get_tracer("support-assistant", tracer_provider=_provider)


@contextmanager
def agent_span(trace_id: str, agent: str, **attrs: str | int) -> Iterator[trace.Span]:
    with tracer.start_as_current_span(agent) as span:
        span.set_attribute("app.trace_id", trace_id)
        span.set_attribute("app.agent", agent)
        for k, v in attrs.items():
            span.set_attribute(f"app.{k}", v)
        yield span
