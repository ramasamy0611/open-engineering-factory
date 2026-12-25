"""Pipeline orchestration: composable multi-step workflows with dependencies."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


class PipelineError(Exception):
    """Raised when a pipeline operation fails."""


@dataclass(frozen=True)
class PipelineStep:
    """A single step in a pipeline."""

    name: str
    action: Callable[..., Any]
    inputs: list[str] = field(default_factory=list)
    description: str = ""


@dataclass
class Pipeline:
    """A DAG of steps with dependency resolution."""

    name: str
    steps: list[PipelineStep] = field(default_factory=list)

    def add_step(
        self,
        name: str,
        action: Callable[..., Any],
        *,
        inputs: list[str] | None = None,
        description: str = "",
    ) -> PipelineStep:
        """Add a step and return it."""
        step = PipelineStep(
            name=name,
            action=action,
            inputs=inputs or [],
            description=description,
        )
        self.steps.append(step)
        return step

    def get_step(self, name: str) -> PipelineStep:
        """Return the step with the given name."""
        for step in self.steps:
            if step.name == name:
                return step
        raise PipelineError(f"Unknown step: {name}")

    def execution_order(self, *, external_inputs: set[str] | None = None) -> list[str]:
        """Return step names in topological order based on inputs."""
        external = external_inputs or set()
        step_map = {s.name: s for s in self.steps}
        visited: set[str] = set()
        result: list[str] = []
        visiting: set[str] = set()

        def visit(name: str) -> None:
            if name in visited:
                return
            if name in visiting:
                raise PipelineError(f"Circular dependency detected at: {name}")
            visiting.add(name)
            step = step_map[name]
            for dep in step.inputs:
                if dep not in step_map and dep not in external:
                    raise PipelineError(f"Unknown dependency: {dep}")
                if dep in step_map:
                    visit(dep)
            visiting.discard(name)
            visited.add(name)
            result.append(name)

        for step in self.steps:
            visit(step.name)
        return result


@dataclass
class PipelineResult:
    """Result of a pipeline execution."""

    success: bool
    outputs: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    steps_completed: int = 0
    steps_total: int = 0


class PipelineRunner:
    """Executes a pipeline, resolving dependencies and running steps in order."""

    def __init__(self) -> None:
        self._results: dict[str, Any] = {}

    def run(
        self, pipeline: Pipeline, *, initial_inputs: dict[str, Any] | None = None
    ) -> PipelineResult:
        """Execute the pipeline and return the result."""
        self._results = dict(initial_inputs or {})
        errors: list[str] = []
        steps_completed = 0

        try:
            order = pipeline.execution_order(
                external_inputs=set((initial_inputs or {}).keys())
            )
        except PipelineError as exc:
            return PipelineResult(
                success=False,
                errors=[str(exc)],
                steps_total=len(pipeline.steps),
            )

        for step_name in order:
            step = pipeline.get_step(step_name)
            try:
                kwargs = {
                    inp: self._results[inp]
                    for inp in step.inputs
                    if inp in self._results
                }
                output = step.action(**kwargs)
                self._results[step_name] = output
                steps_completed += 1
            except Exception as exc:  # noqa: BLE001
                errors.append(f"Step '{step_name}' failed: {exc}")
                return PipelineResult(
                    success=False,
                    outputs=dict(self._results),
                    errors=errors,
                    steps_completed=steps_completed,
                    steps_total=len(pipeline.steps),
                )

        return PipelineResult(
            success=True,
            outputs=dict(self._results),
            errors=errors,
            steps_completed=steps_completed,
            steps_total=len(pipeline.steps),
        )
