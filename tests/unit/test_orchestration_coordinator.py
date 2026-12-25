"""Tests for the coordinator."""

from oef.agents.base import AgentResult
from oef.agents.executor import AgentExecutor
from oef.orchestration.coordinator import Coordinator, WorkflowResult
from oef.orchestration.state import WorkflowState
from oef.orchestration.workflow import Workflow


class FakeAgent:
    name = "fake"

    def __init__(self, *, succeed=True, text="done"):
        self.succeed = succeed
        self.text = text

    def run(self, task, *, context=None):
        return AgentResult(text=self.text, agent=self.name, success=self.succeed)


def test_workflow_result_creation():
    state = WorkflowState(task="fix")
    result = WorkflowResult(success=True, state=state, steps_completed=2, steps_total=2)
    assert result.success is True
    assert result.steps_completed == 2
    assert result.steps_total == 2
    assert result.error is None


def test_coordinator_run_success():
    agent = FakeAgent(succeed=True, text="code done")
    agents = {"coder": agent}
    coordinator = Coordinator(agents=agents)
    workflow = Workflow(name="pipeline")
    workflow.add_step("code", "coder", "code {task}")

    result = coordinator.run(workflow, "fix bug")
    assert result.success is True
    assert result.steps_completed == 1
    assert result.steps_total == 1
    assert result.state.get_result("code") == "code done"
    assert result.state.completed is True


def test_coordinator_run_multiple_steps():
    coder = FakeAgent(succeed=True, text="coded")
    tester = FakeAgent(succeed=True, text="tested")
    agents = {"coder": coder, "tester": tester}
    coordinator = Coordinator(agents=agents)
    workflow = Workflow(name="pipeline")
    workflow.add_step("code", "coder", "code {task}")
    workflow.add_step("test", "tester", "test {task}")

    result = coordinator.run(workflow, "fix bug")
    assert result.success is True
    assert result.steps_completed == 2
    assert result.state.get_result("code") == "coded"
    assert result.state.get_result("test") == "tested"


def test_coordinator_run_unknown_agent():
    agents = {}
    coordinator = Coordinator(agents=agents)
    workflow = Workflow(name="pipeline")
    workflow.add_step("code", "missing", "code {task}")

    result = coordinator.run(workflow, "fix bug")
    assert result.success is False
    assert "Unknown agent" in result.error
    assert result.state.has_errors() is True


def test_coordinator_run_step_fails():
    agent = FakeAgent(succeed=False, text="failed")
    agents = {"coder": agent}
    coordinator = Coordinator(agents=agents)
    workflow = Workflow(name="pipeline")
    workflow.add_step("code", "coder", "code {task}")

    result = coordinator.run(workflow, "fix bug")
    assert result.success is False
    assert result.steps_completed == 0
    assert "failed" in result.error.lower() or "Step" in result.error


def test_coordinator_skips_conditional_step():
    agent = FakeAgent(succeed=True, text="deployed")
    agents = {"deployer": agent}
    coordinator = Coordinator(agents=agents)
    workflow = Workflow(name="pipeline")
    workflow.add_step("deploy", "deployer", "deploy {task}", condition=lambda s: False)

    result = coordinator.run(workflow, "fix bug")
    assert result.success is True
    assert result.steps_completed == 0
    assert result.steps_total == 1


def test_coordinator_uses_executor():
    class CountingAgent:
        name = "counter"

        def __init__(self):
            self.calls = 0

        def run(self, task, *, context=None):
            self.calls += 1
            if self.calls < 2:
                return AgentResult(
                    text="fail", agent=self.name, success=False, error="not yet"
                )
            return AgentResult(text="ok", agent=self.name, success=True)

    agent = CountingAgent()
    agents = {"counter": agent}
    executor = AgentExecutor(max_retries=3)
    coordinator = Coordinator(agents=agents, executor=executor)
    workflow = Workflow(name="pipeline")
    workflow.add_step("count", "counter", "count {task}")

    result = coordinator.run(workflow, "task")
    assert result.success is True
    assert agent.calls == 2
