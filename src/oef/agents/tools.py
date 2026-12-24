"""Tool system for agents: tool definition, registry, and execution."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from oef.agents.base import AgentError


@dataclass(frozen=True)
class ToolResult:
    """Result of a tool invocation."""

    tool: str
    output: str
    success: bool = True
    error: str | None = None


@dataclass(frozen=True)
class Tool:
    """A callable tool that an agent can use."""

    name: str
    description: str
    function: Callable[..., str]
    parameters: dict[str, Any] = field(default_factory=dict)


class ToolRegistry:
    """Holds registered tools and invokes them by name."""

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        """Register a tool under its name."""
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        """Return the registered tool for ``name``."""
        try:
            return self._tools[name]
        except KeyError as exc:
            raise AgentError(f"Unknown tool: {name}") from exc

    def list(self) -> list[str]:
        """Return the names of all registered tools."""
        return sorted(self._tools)

    def call(self, name: str, **kwargs: Any) -> ToolResult:
        """Invoke the named tool with ``kwargs``."""
        try:
            tool = self.get(name)
            output = tool.function(**kwargs)
            return ToolResult(tool=name, output=output, success=True)
        except Exception as exc:  # noqa: BLE001
            return ToolResult(
                tool=name,
                output="",
                success=False,
                error=str(exc),
            )
