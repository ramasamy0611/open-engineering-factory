"""Coordinator: executes workflows by running agents in sequence with retry."""

from __future__ import annotations

from dataclasses import dataclass

from oef.agents.base import Agent
from oef.agents.executor import AgentExecutor
from oef.orchestration.state import WorkflowState
from oef.orchestration.workflow import Workflow


@dataclass(frozen=True)
class WorkflowResult:
    """Result of a completed workflow."""

    success: bool
    state: WorkflowState
    steps_completed: int
    steps_total: int
    error: str | None = None


class Coordinator:
    """Runs a workflow by executing each step's agent in sequence."""

    def __init__(
        self,
        *,
        agents: dict[str, Agent],
        executor: AgentExecutor | None = None,
    ) -> None:
        self.agents = agents
        self.executor = executor or AgentExecutor(max_retries=1)

    def run(self, workflow: Workflow, task: str) -> WorkflowResult:
        """Execute ``workflow`` for ``task`` and return the result."""
        state = WorkflowState(task=task)
        steps_completed = 0

        for step in workflow.steps:
            if not workflow.should_run(step, state):
                continue

            agent = self.agents.get(step.agent_name)
            if agent is None:
                state.add_error(f"Unknown agent: {step.agent_name}")
                return WorkflowResult(
                    success=False,
                    state=state,
                    steps_completed=steps_completed,
                    steps_total=len(workflow.steps),
                    error=f"Unknown agent: {step.agent_name}",
                )

            task_text = step.task_template.format(task=task, state=state)
            exec_result = self.executor.execute(agent, task_text, context=state)

            if exec_result.success:
                state.set_result(step.name, exec_result.output)
                steps_completed += 1
            else:
                state.add_error(
                    f"Step '{step.name}' failed: {exec_result.error or 'unknown'}"
                )
                return WorkflowResult(
                    success=False,
                    state=state,
                    steps_completed=steps_completed,
                    steps_total=len(workflow.steps),
                    error=f"Step '{step.name}' failed",
                )

        state.mark_completed()
        return WorkflowResult(
            success=True,
            state=state,
            steps_completed=steps_completed,
            steps_total=len(workflow.steps),
        )
