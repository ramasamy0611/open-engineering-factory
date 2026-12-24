"""Agent planning: task decomposition into steps."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class PlanStep:
    """A single step in a plan."""

    index: int
    description: str
    status: str = "pending"
    result: str | None = None


@dataclass
class Plan:
    """A plan decomposing a goal into steps."""

    goal: str
    steps: list[PlanStep] = field(default_factory=list)

    def add_step(self, description: str) -> PlanStep:
        """Add a step to the plan and return it."""
        step = PlanStep(index=len(self.steps), description=description)
        self.steps.append(step)
        return step

    def mark_completed(self, index: int, result: str) -> None:
        """Mark a step as completed with its result."""
        step = self.steps[index]
        self.steps[index] = PlanStep(
            index=step.index,
            description=step.description,
            status="completed",
            result=result,
        )

    def mark_failed(self, index: int, result: str) -> None:
        """Mark a step as failed with its result."""
        step = self.steps[index]
        self.steps[index] = PlanStep(
            index=step.index,
            description=step.description,
            status="failed",
            result=result,
        )

    @property
    def is_complete(self) -> bool:
        """Return True if all steps are completed."""
        return bool(self.steps) and all(s.status == "completed" for s in self.steps)

    @property
    def has_failures(self) -> bool:
        """Return True if any step failed."""
        return any(s.status == "failed" for s in self.steps)


class TaskPlanner:
    """Decomposes a goal into a plan of steps."""

    def create_plan(self, goal: str, steps: list[str] | None = None) -> Plan:
        """Create a plan for ``goal`` with optional explicit steps."""
        plan = Plan(goal=goal)
        if steps:
            for description in steps:
                plan.add_step(description)
        return plan
