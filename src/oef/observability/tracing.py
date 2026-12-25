"""Distributed tracing for production observability."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Span:
    """A single trace span."""

    name: str
    trace_id: str
    span_id: str
    parent_span_id: str | None = None
    attributes: dict[str, str] = field(default_factory=dict)
    duration_ms: float = 0.0
    status: str = "ok"


class Tracer:
    """Creates and manages trace spans."""

    def __init__(self) -> None:
        self._spans: list[Span] = []
        self._counter: int = 0

    def _next_id(self) -> str:
        self._counter += 1
        return f"span-{self._counter}"

    def start_span(
        self,
        name: str,
        *,
        trace_id: str | None = None,
        parent_span_id: str | None = None,
        attributes: dict[str, str] | None = None,
    ) -> Span:
        """Create and record a new span."""
        trace_id = trace_id or self._next_id()
        span = Span(
            name=name,
            trace_id=trace_id,
            span_id=self._next_id(),
            parent_span_id=parent_span_id,
            attributes=attributes or {},
        )
        self._spans.append(span)
        return span

    def finish_span(
        self,
        span: Span,
        *,
        duration_ms: float = 0.0,
        status: str = "ok",
        attributes: dict[str, str] | None = None,
    ) -> Span:
        """Replace a span with a finished version including duration and status."""
        finished = Span(
            name=span.name,
            trace_id=span.trace_id,
            span_id=span.span_id,
            parent_span_id=span.parent_span_id,
            attributes={**span.attributes, **(attributes or {})},
            duration_ms=duration_ms,
            status=status,
        )
        for i, s in enumerate(self._spans):
            if s.span_id == span.span_id:
                self._spans[i] = finished
                break
        return finished

    def get_spans(self, trace_id: str | None = None) -> list[Span]:
        """Return all spans, optionally filtered by trace_id."""
        if trace_id is None:
            return list(self._spans)
        return [s for s in self._spans if s.trace_id == trace_id]

    def clear(self) -> None:
        """Clear all recorded spans."""
        self._spans.clear()
        self._counter = 0
