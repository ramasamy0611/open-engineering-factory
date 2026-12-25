"""Execution audit trail for agent actions."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from oef.guardrails.permissions import ActionTier


@dataclass(frozen=True)
class AuditEntry:
    """A single audit trail entry."""

    action: str
    agent: str
    tier: ActionTier
    result: str
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    metadata: dict[str, Any] = field(default_factory=dict)


class AuditLog:
    """Collects and queries audit trail entries."""

    def __init__(self) -> None:
        self._entries: list[AuditEntry] = []

    def record(
        self,
        action: str,
        agent: str,
        tier: ActionTier,
        result: str,
        *,
        metadata: dict[str, Any] | None = None,
    ) -> AuditEntry:
        """Record an audit entry and return it."""
        entry = AuditEntry(
            action=action,
            agent=agent,
            tier=tier,
            result=result,
            metadata=metadata or {},
        )
        self._entries.append(entry)
        return entry

    def entries(self) -> list[AuditEntry]:
        """Return all audit entries."""
        return list(self._entries)

    def filter_by_agent(self, agent: str) -> list[AuditEntry]:
        """Return entries for a specific agent."""
        return [e for e in self._entries if e.agent == agent]

    def filter_by_action(self, action: str) -> list[AuditEntry]:
        """Return entries for a specific action."""
        return [e for e in self._entries if e.action == action]

    def filter_by_tier(self, tier: ActionTier) -> list[AuditEntry]:
        """Return entries for a specific tier."""
        return [e for e in self._entries if e.tier == tier]

    def count(self) -> int:
        """Return the total number of audit entries."""
        return len(self._entries)

    def clear(self) -> None:
        """Clear all audit entries."""
        self._entries.clear()

    def summary(self) -> dict[str, Any]:
        """Return a summary of audit entries by agent and tier."""
        summary: dict[str, Any] = {}
        for entry in self._entries:
            key = f"{entry.agent}:{entry.tier.value}"
            if key not in summary:
                summary[key] = {"count": 0, "actions": []}
            summary[key]["count"] += 1
            summary[key]["actions"].append(entry.action)
        return summary
