"""Tests for metrics collection."""

from oef.observability.metrics import Metric, MetricsCollector


def test_metric_creation():
    metric = Metric(name="requests", value=1.0, labels={"env": "prod"}, timestamp=100.0)
    assert metric.name == "requests"
    assert metric.value == 1.0
    assert metric.labels == {"env": "prod"}
    assert metric.timestamp == 100.0


def test_metric_default_labels_and_timestamp():
    metric = Metric(name="requests", value=1.0)
    assert metric.labels == {}
    assert metric.timestamp == 0.0


def test_metrics_collector_record():
    collector = MetricsCollector()
    metric = collector.record("requests", 5.0, labels={"env": "prod"}, timestamp=10.0)
    assert metric.name == "requests"
    assert metric.value == 5.0
    assert collector.count() == 1


def test_metrics_collector_get_metrics():
    collector = MetricsCollector()
    collector.record("requests", 1.0)
    collector.record("errors", 2.0)
    collector.record("requests", 3.0)

    all_metrics = collector.get_metrics()
    assert len(all_metrics) == 3

    requests = collector.get_metrics("requests")
    assert len(requests) == 2
    assert requests[0].value == 1.0
    assert requests[1].value == 3.0


def test_metrics_collector_count():
    collector = MetricsCollector()
    collector.record("requests", 1.0)
    collector.record("requests", 2.0)
    collector.record("errors", 1.0)
    assert collector.count() == 3
    assert collector.count("requests") == 2
    assert collector.count("errors") == 1
    assert collector.count("missing") == 0


def test_metrics_collector_clear():
    collector = MetricsCollector()
    collector.record("requests", 1.0)
    collector.clear()
    assert collector.count() == 0
    assert collector.get_metrics() == []


def test_metrics_collector_summary():
    collector = MetricsCollector()
    collector.record("latency", 10.0)
    collector.record("latency", 20.0)
    collector.record("latency", 30.0)

    summary = collector.summary()
    assert "latency" in summary
    entry = summary["latency"]
    assert entry["count"] == 3
    assert entry["total"] == 60.0
    assert entry["min"] == 10.0
    assert entry["max"] == 30.0
    assert entry["avg"] == 20.0


def test_metrics_collector_summary_empty():
    collector = MetricsCollector()
    assert collector.summary() == {}
