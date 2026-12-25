"""Tests for agent execution."""

from oef.agents.base import AgentResult
from oef.agents.executor import AgentExecutor, ExecutionResult


class FakeAgent:
    name = "fake"

    def __init__(self, *, succeed_on_attempt=1):
        self.succeed_on_attempt = succeed_on_attempt
        self.call_count = 0

    def run(self, task, *, context=None):
        self.call_count += 1
        if self.call_count >= self.succeed_on_attempt:
            return AgentResult(
                text=f"success on attempt {self.call_count}", agent=self.name
            )
        return AgentResult(
            text="failed", agent=self.name, success=False, error="not yet"
        )


def test_execution_result_creation():
    result = ExecutionResult(success=True, output="done", attempts=1)
    assert result.success is True
    assert result.output == "done"
    assert result.attempts == 1
    assert result.error is None
    assert result.history == []


def test_executor_succeeds_first_attempt():
    agent = FakeAgent(succeed_on_attempt=1)
    executor = AgentExecutor(max_retries=3)
    result = executor.execute(agent, "task")
    assert result.success is True
    assert result.attempts == 1
    assert len(result.history) == 1


def test_executor_retries_and_succeeds():
    agent = FakeAgent(succeed_on_attempt=3)
    executor = AgentExecutor(max_retries=3)
    result = executor.execute(agent, "task")
    assert result.success is True
    assert result.attempts == 3
    assert len(result.history) == 3


def test_executor_fails_after_max_retries():
    agent = FakeAgent(succeed_on_attempt=10)
    executor = AgentExecutor(max_retries=2)
    result = executor.execute(agent, "task")
    assert result.success is False
    assert result.attempts == 2
    assert len(result.history) == 2
    assert result.error is not None


def test_executor_passes_context():
    calls = []

    class ContextAgent:
        name = "ctx"

        def run(self, task, *, context=None):
            calls.append(context)
            return AgentResult(text="ok", agent=self.name)

    executor = AgentExecutor(max_retries=1)
    executor.execute(ContextAgent(), "task", context={"key": "value"})
    assert calls[0] == {"key": "value"}
