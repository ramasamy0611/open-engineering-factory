"""Execution manager: tracks and coordinates sandbox runs."""

from __future__ import annotations

import builtins
from dataclasses import dataclass, field
from typing import Any

from oef.execution.base import ExecutionError, ExecutionResult, Sandbox


@dataclass
class ExecutionRecord:
    """A record of a single execution."""

    sandbox_type: str
    command: tuple[str, ...]
    result: ExecutionResult
    metadata: dict[str, Any] = field(default_factory=dict)


class ExecutionManager:
    """Manages sandbox instances and tracks execution history."""

    def __init__(self) -> None:
        self._sandboxes: dict[str, Sandbox] = {}
        self._history: list[ExecutionRecord] = []

    def register(self, name: str, sandbox: Sandbox) -> None:
        """Register a sandbox under ``name``."""
        self._sandboxes[name] = sandbox

    def get(self, name: str) -> Sandbox:
        """Return the registered sandbox for ``name``."""
        try:
            return self._sandboxes[name]
        except KeyError as exc:
            raise ExecutionError(f"Unknown sandbox: {name}") from exc

    def list(self) -> builtins.list[str]:
        """Return the names of all registered sandboxes."""
        return sorted(self._sandboxes)

    def run(
        self,
        name: str,
        command: tuple[str, ...],
        *,
        timeout: int = 300,
        workdir: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> ExecutionResult:
        """Run ``command`` in the named sandbox and record the result."""
        sandbox = self.get(name)
        result = sandbox.run(command, timeout=timeout, workdir=workdir)
        record = ExecutionRecord(
            sandbox_type=type(sandbox).__name__,
            command=command,
            result=result,
            metadata=metadata or {},
        )
        self._history.append(record)
        return result

    def history(self) -> builtins.list[ExecutionRecord]:
        """Return all execution records."""
        return list(self._history)

    def clear_history(self) -> None:
        """Clear execution history."""
        self._history.clear()

    def cleanup_all(self) -> None:
        """Clean up all registered sandboxes."""
        for sandbox in self._sandboxes.values():
            sandbox.cleanup()
