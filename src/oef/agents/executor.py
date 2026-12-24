"""Agent execution: running agents with retry loops."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from oef.agents.base import Agent, AgentResult


@dataclass(frozen=True)
class ExecutionResult:
    """Result of an agent execution with retry tracking."""

    success: bool
    output: str
    attempts: int = 1
    error: str | None = None
    history: list[AgentResult] = field(default_factory=list)


class AgentExecutor:
    """Executes agents with optional retry on failure."""

    def __init__(self, *, max_retries: int = 3) -> None:
        self.max_retries = max_retries

    def execute(
        self,
        agent: Agent,
        task: str,
        *,
        context: Any = None,
    ) -> ExecutionResult:
        """Run ``agent`` on ``task``, retrying up to ``max_retries`` times."""
        history: list[AgentResult] = []
        last_result: AgentResult | None = None

        for attempt in range(1, self.max_retries + 1):
            result = agent.run(task, context=context)
            history.append(result)
            last_result = result

            if result.success:
                return ExecutionResult(
                    success=True,
                    output=result.text,
                    attempts=attempt,
                    history=history,
                )

        return ExecutionResult(
            success=False,
            output=last_result.text if last_result else "",
            attempts=self.max_retries,
            error=last_result.error if last_result else "No result",
            history=history,
        )
