"""Tests for distributed tracing."""

from oef.observability.tracing import Span, Tracer


def test_span_creation():
    span = Span(name="request", trace_id="t1", span_id="s1", parent_span_id=None)
    assert span.name == "request"
    assert span.trace_id == "t1"
    assert span.span_id == "s1"
    assert span.parent_span_id is None
    assert span.attributes == {}
    assert span.duration_ms == 0.0
    assert span.status == "ok"


def test_span_with_attributes():
    span = Span(
        name="request", trace_id="t1", span_id="s1", attributes={"method": "GET"}
    )
    assert span.attributes == {"method": "GET"}


def test_tracer_start_span():
    tracer = Tracer()
    span = tracer.start_span("request", attributes={"method": "GET"})
    assert span.name == "request"
    assert span.attributes == {"method": "GET"}
    assert len(tracer.get_spans()) == 1


def test_tracer_start_span_with_trace_id():
    tracer = Tracer()
    span = tracer.start_span("request", trace_id="trace-1")
    assert span.trace_id == "trace-1"


def test_tracer_start_span_with_parent():
    tracer = Tracer()
    parent = tracer.start_span("parent")
    child = tracer.start_span(
        "child", parent_span_id=parent.span_id, trace_id=parent.trace_id
    )
    assert child.parent_span_id == parent.span_id
    assert child.trace_id == parent.trace_id


def test_tracer_finish_span():
    tracer = Tracer()
    span = tracer.start_span("request")
    finished = tracer.finish_span(
        span, duration_ms=150.0, status="ok", attributes={"code": "200"}
    )
    assert finished.duration_ms == 150.0
    assert finished.status == "ok"
    assert finished.attributes == {"code": "200"}


def test_tracer_get_spans_by_trace_id():
    tracer = Tracer()
    tracer.start_span("a", trace_id="t1")
    tracer.start_span("b", trace_id="t2")
    assert len(tracer.get_spans("t1")) == 1
    assert len(tracer.get_spans("t2")) == 1
    assert len(tracer.get_spans()) == 2


def test_tracer_clear():
    tracer = Tracer()
    tracer.start_span("request")
    assert len(tracer.get_spans()) == 1
    tracer.clear()
    assert len(tracer.get_spans()) == 0
    # Counter resets
    span = tracer.start_span("new")
    assert span.span_id == "span-2"
