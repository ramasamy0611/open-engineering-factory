"""Local sandbox: subprocess execution with restrictions."""

from __future__ import annotations

import subprocess  # nosec B404
import time

from oef.execution.base import ExecutionResult, Sandbox


class LocalSandbox(Sandbox):
    """Runs commands via subprocess with timeout and directory isolation."""

    def __init__(self, *, workdir: str | None = None) -> None:
        self.workdir = workdir

    def run(
        self,
        command: tuple[str, ...],
        *,
        timeout: int = 300,
        workdir: str | None = None,
    ) -> ExecutionResult:
        """Execute ``command`` via subprocess without a shell."""
        cwd = workdir or self.workdir
        start = time.monotonic()
        try:
            completed = subprocess.run(  # nosec B603
                command,
                cwd=cwd,
                capture_output=True,
                text=True,
                check=False,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            duration = time.monotonic() - start
            return ExecutionResult(
                command=command,
                exit_code=124,
                stdout="",
                stderr=f"timed out after {timeout}s",
                duration_seconds=duration,
                success=False,
                error=f"timed out after {timeout}s",
            )
        except OSError as exc:
            duration = time.monotonic() - start
            return ExecutionResult(
                command=command,
                exit_code=127,
                stdout="",
                stderr=str(exc),
                duration_seconds=duration,
                success=False,
                error=str(exc),
            )
        duration = time.monotonic() - start
        return ExecutionResult(
            command=command,
            exit_code=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
            duration_seconds=duration,
            success=completed.returncode == 0,
        )

    def cleanup(self) -> None:
        """No-op for local sandbox."""
