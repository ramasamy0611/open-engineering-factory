"""Shared quality capability types and safe command execution."""

from __future__ import annotations

import subprocess  # nosec B404
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

CapabilityStatus = Literal["passed", "failed", "skipped"]
COMMAND_TIMEOUT_SECONDS = 300
SUMMARY_LIMIT = 200


@dataclass(frozen=True)
class CommandOutcome:
    """Captured result of running a single external command."""

    returncode: int
    stdout: str = ""
    stderr: str = ""


@dataclass(frozen=True)
class CapabilityResult:
    """Normalized outcome of one quality capability."""

    name: str
    status: CapabilityStatus
    detail: str
    command: tuple[str, ...] = ()


CommandRunner = Callable[[tuple[str, ...], Path], CommandOutcome]


def run_command(
    argv: tuple[str, ...],
    cwd: Path,
    *,
    timeout: int = COMMAND_TIMEOUT_SECONDS,
) -> CommandOutcome:
    """Run a fixed argument list without a shell and capture output."""
    try:
        completed = subprocess.run(  # nosec B603
            argv,
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return CommandOutcome(124, "", f"timed out after {timeout}s")
    except OSError as exc:
        return CommandOutcome(127, "", str(exc))
    return CommandOutcome(completed.returncode, completed.stdout, completed.stderr)


def summarize_outcome(outcome: CommandOutcome) -> str:
    """Build a short human-readable summary from command output."""
    text = "\n".join(part for part in (outcome.stdout, outcome.stderr) if part).strip()
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    last_line = lines[-1][:SUMMARY_LIMIT] if lines else ""
    if outcome.returncode == 0:
        return last_line or "passed"
    prefix = f"exit code {outcome.returncode}"
    return f"{prefix}: {last_line}" if last_line else prefix


def result_from_outcome(
    name: str,
    command: tuple[str, ...],
    outcome: CommandOutcome,
) -> CapabilityResult:
    """Convert a command outcome into a capability result."""
    status: CapabilityStatus = "passed" if outcome.returncode == 0 else "failed"
    return CapabilityResult(
        name=name,
        status=status,
        detail=summarize_outcome(outcome),
        command=tuple(command),
    )
