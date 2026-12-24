"""Core execution types: result, sandbox protocol, and errors."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class ExecutionResult:
    """Result of a sandboxed command execution."""

    command: tuple[str, ...]
    exit_code: int
    stdout: str = ""
    stderr: str = ""
    duration_seconds: float = 0.0
    success: bool = True
    error: str | None = None

    @property
    def output(self) -> str:
        """Combined stdout and stderr."""
        return "\n".join(part for part in (self.stdout, self.stderr) if part).strip()


@runtime_checkable
class Sandbox(Protocol):
    """Interface for isolated command execution."""

    def run(
        self,
        command: tuple[str, ...],
        *,
        timeout: int = 300,
        workdir: str | None = None,
    ) -> ExecutionResult:
        """Execute ``command`` in the sandbox and return the result."""
        ...

    def cleanup(self) -> None:
        """Release sandbox resources."""
        ...


class ExecutionError(Exception):
    """Raised when execution infrastructure fails."""
