"""Tests for workflow definition."""

from oef.orchestration.state import WorkflowState
from oef.orchestration.workflow import Workflow, WorkflowStep


def test_workflow_step_creation():
    step = WorkflowStep(name="code", agent_name="coder", task_template="code {task}")
    assert step.name == "code"
    assert step.agent_name == "coder"
    assert step.task_template == "code {task}"
    assert step.condition is None
    assert step.max_retries == 1


def test_workflow_add_step():
    workflow = Workflow(name="pipeline")
    step = workflow.add_step("code", "coder", "code {task}")
    assert step.name == "code"
    assert len(workflow.steps) == 1


def test_workflow_add_multiple_steps():
    workflow = Workflow(name="pipeline")
    workflow.add_step("code", "coder", "code {task}")
    workflow.add_step("test", "tester", "test {task}")
    assert len(workflow.steps) == 2


def test_workflow_should_run_no_condition():
    workflow = Workflow(name="pipeline")
    step = workflow.add_step("code", "coder", "code {task}")
    state = WorkflowState(task="fix")
    assert workflow.should_run(step, state) is True


def test_workflow_should_run_with_condition_true():
    workflow = Workflow(name="pipeline")
    step = workflow.add_step("test", "tester", "test {task}", condition=lambda s: True)
    state = WorkflowState(task="fix")
    assert workflow.should_run(step, state) is True


def test_workflow_should_run_with_condition_false():
    workflow = Workflow(name="pipeline")
    step = workflow.add_step(
        "deploy", "deployer", "deploy {task}", condition=lambda s: False
    )
    state = WorkflowState(task="fix")
    assert workflow.should_run(step, state) is False
