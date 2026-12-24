"""Shared state for multi-agent workflows."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class WorkflowState:
    """Shared context passed between agents in a workflow."""

    task: str
    results: dict[str, str] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    completed: bool = False

    def set_result(self, agent_name: str, result: str) -> None:
        """Store a result from an agent."""
        self.results[agent_name] = result

    def get_result(self, agent_name: str) -> str | None:
        """Retrieve a result from an agent, or None."""
        return self.results.get(agent_name)

    def add_error(self, error: str) -> None:
        """Record an error."""
        self.errors.append(error)

    def has_errors(self) -> bool:
        """Return True if any errors were recorded."""
        return bool(self.errors)

    def mark_completed(self) -> None:
        """Mark the workflow as completed."""
        self.completed = True
