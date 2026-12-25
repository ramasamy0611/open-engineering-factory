"""Metrics collection for production observability."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Metric:
    """A single metric data point."""

    name: str
    value: float
    labels: dict[str, str] = field(default_factory=dict)
    timestamp: float = 0.0


class MetricsCollector:
    """Collects and stores metrics for production monitoring."""

    def __init__(self) -> None:
        self._metrics: list[Metric] = []

    def record(
        self,
        name: str,
        value: float,
        *,
        labels: dict[str, str] | None = None,
        timestamp: float = 0.0,
    ) -> Metric:
        """Record a metric data point and return it."""
        metric = Metric(
            name=name,
            value=value,
            labels=labels or {},
            timestamp=timestamp,
        )
        self._metrics.append(metric)
        return metric

    def get_metrics(self, name: str | None = None) -> list[Metric]:
        """Return all metrics, optionally filtered by name."""
        if name is None:
            return list(self._metrics)
        return [m for m in self._metrics if m.name == name]

    def count(self, name: str | None = None) -> int:
        """Return the number of recorded metrics, optionally filtered by name."""
        if name is None:
            return len(self._metrics)
        return sum(1 for m in self._metrics if m.name == name)

    def clear(self) -> None:
        """Clear all recorded metrics."""
        self._metrics.clear()

    def summary(self) -> dict[str, Any]:
        """Return a summary of all metrics by name."""
        summary: dict[str, Any] = {}
        for metric in self._metrics:
            if metric.name not in summary:
                summary[metric.name] = {
                    "count": 0,
                    "total": 0.0,
                    "min": metric.value,
                    "max": metric.value,
                }
            entry = summary[metric.name]
            entry["count"] += 1
            entry["total"] += metric.value
            entry["min"] = min(entry["min"], metric.value)
            entry["max"] = max(entry["max"], metric.value)
        for entry in summary.values():
            entry["avg"] = (
                entry["total"] / entry["count"] if entry["count"] > 0 else 0.0
            )
        return summary
