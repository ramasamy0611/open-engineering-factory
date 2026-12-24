"""Workflow definition: steps, conditions, and retry configuration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class WorkflowStep:
    """A single step in a workflow."""

    name: str
    agent_name: str
    task_template: str
    condition: Callable[[Any], bool] | None = None
    max_retries: int = 1


@dataclass
class Workflow:
    """A sequence of agent steps with optional retry and conditions."""

    name: str
    steps: list[WorkflowStep] = field(default_factory=list)

    def add_step(
        self,
        name: str,
        agent_name: str,
        task_template: str,
        *,
        condition: Callable[[Any], bool] | None = None,
        max_retries: int = 1,
    ) -> WorkflowStep:
        """Add a step and return it."""
        step = WorkflowStep(
            name=name,
            agent_name=agent_name,
            task_template=task_template,
            condition=condition,
            max_retries=max_retries,
        )
        self.steps.append(step)
        return step

    def should_run(self, step: WorkflowStep, state: Any) -> bool:
        """Return True if the step's condition passes (or has no condition)."""
        if step.condition is None:
            return True
        return step.condition(state)
