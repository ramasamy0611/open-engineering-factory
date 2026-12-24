"""Tests for agent base types."""

from oef.agents.base import Agent, AgentError, AgentResult


def test_agent_result_creation():
    result = AgentResult(text="done", agent="coder", steps=["step1"], success=True)
    assert result.text == "done"
    assert result.agent == "coder"
    assert result.steps == ["step1"]
    assert result.success is True
    assert result.error is None


def test_agent_result_defaults():
    result = AgentResult(text="done", agent="coder")
    assert result.steps == []
    assert result.success is True
    assert result.error is None


def test_agent_result_failure():
    result = AgentResult(text="", agent="coder", success=False, error="boom")
    assert result.success is False
    assert result.error == "boom"


def test_agent_error_is_exception():
    err = AgentError("fail")
    assert str(err) == "fail"
    assert isinstance(err, Exception)


def test_agent_protocol_runtime_checkable():
    class FakeAgent:
        name = "fake"

        def run(self, task, *, context=None):
            return AgentResult(text=task, agent=self.name)

    agent = FakeAgent()
    assert isinstance(agent, Agent)
    assert agent.run("hello").text == "hello"
