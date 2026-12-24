"""Tests for workflow state."""

from oef.orchestration.state import WorkflowState


def test_workflow_state_creation():
    state = WorkflowState(task="fix bug")
    assert state.task == "fix bug"
    assert state.results == {}
    assert state.errors == []
    assert state.metadata == {}
    assert state.completed is False


def test_workflow_state_set_and_get_result():
    state = WorkflowState(task="fix bug")
    state.set_result("coder", "implemented fix")
    assert state.get_result("coder") == "implemented fix"
    assert state.get_result("tester") is None


def test_workflow_state_add_error():
    state = WorkflowState(task="fix bug")
    state.add_error("something broke")
    assert state.has_errors() is True
    assert state.errors == ["something broke"]


def test_workflow_state_no_errors():
    state = WorkflowState(task="fix bug")
    assert state.has_errors() is False


def test_workflow_state_mark_completed():
    state = WorkflowState(task="fix bug")
    state.mark_completed()
    assert state.completed is True
