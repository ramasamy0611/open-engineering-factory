"""Tests for the tool system."""

from oef.agents.base import AgentError
from oef.agents.tools import Tool, ToolRegistry, ToolResult


def test_tool_result_creation():
    result = ToolResult(tool="read", output="content", success=True)
    assert result.tool == "read"
    assert result.output == "content"
    assert result.success is True
    assert result.error is None


def test_tool_result_failure():
    result = ToolResult(tool="read", output="", success=False, error="not found")
    assert result.success is False
    assert result.error == "not found"


def test_tool_creation():
    tool = Tool(name="read", description="Read a file", function=lambda path: "content")
    assert tool.name == "read"
    assert tool.description == "Read a file"
    assert tool.parameters == {}


def test_tool_registry_register_and_get():
    registry = ToolRegistry()
    tool = Tool(name="read", description="Read", function=lambda: "ok")
    registry.register(tool)

    assert registry.get("read") is tool
    assert registry.list() == ["read"]


def test_tool_registry_get_unknown_raises():
    registry = ToolRegistry()
    try:
        registry.get("unknown")
    except AgentError as exc:
        assert "Unknown tool: unknown" in str(exc)
    else:
        raise AssertionError("Expected AgentError")


def test_tool_registry_list_sorted():
    registry = ToolRegistry()
    registry.register(Tool(name="z", description="Z", function=lambda: "z"))
    registry.register(Tool(name="a", description="A", function=lambda: "a"))
    assert registry.list() == ["a", "z"]


def test_tool_registry_call_success():
    registry = ToolRegistry()
    registry.register(
        Tool(name="add", description="Add", function=lambda a, b: str(a + b))
    )
    result = registry.call("add", a=2, b=3)
    assert result.tool == "add"
    assert result.output == "5"
    assert result.success is True


def test_tool_registry_call_unknown_tool():
    registry = ToolRegistry()
    result = registry.call("missing")
    assert result.success is False
    assert "Unknown tool: missing" in result.error


def test_tool_registry_call_tool_raises():
    def boom():
        raise ValueError("crash")

    registry = ToolRegistry()
    registry.register(Tool(name="boom", description="Boom", function=boom))
    result = registry.call("boom")
    assert result.success is False
    assert "crash" in result.error
