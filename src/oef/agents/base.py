"""Core agent types and protocol."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable


@dataclass(frozen=True)
class AgentResult:
    """Result of an agent run."""

    text: str
    agent: str
    steps: list[str] = field(default_factory=list)
    success: bool = True
    error: str | None = None


@runtime_checkable
class Agent(Protocol):
    """Interface implemented by AI agents."""

    name: str

    def run(
        self,
        task: str,
        *,
        context: Any = None,
    ) -> AgentResult:
        """Execute the agent on ``task`` and return a result."""
        ...


class AgentError(Exception):
    """Raised when an agent operation fails."""
