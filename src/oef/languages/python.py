"""Python language adapter and quality capabilities."""

from __future__ import annotations

import importlib.util
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

from oef.capabilities import (
    SUMMARY_LIMIT,
    CapabilityResult,
    CommandOutcome,
    CommandRunner,
    result_from_outcome,
    run_command,
)
from oef.languages.base import MarkerAdapter


@dataclass(frozen=True)
class PythonAdapter(MarkerAdapter):
    """Detect Python projects and run their quality capabilities."""

    def run_quality_checks(
        self,
        project_dir: Path,
        *,
        runner: CommandRunner = run_command,
    ) -> list[CapabilityResult]:
        """Run Python lint, test, coverage, and security capabilities."""
        return [
            _run_module("lint", "ruff", ("check", "."), project_dir, runner),
            _run_module("tests", "pytest", ("-q",), project_dir, runner),
            _run_coverage(project_dir, runner),
            _run_bandit(project_dir, runner),
            _run_mypy(project_dir, runner),
            _run_pip_audit(project_dir, runner),
        ]


def _coverage_sources(project_dir: Path) -> tuple[str, ...]:
    """Read ``[tool.coverage.run] source`` from ``pyproject.toml``."""
    pyproject = project_dir / "pyproject.toml"
    if not pyproject.is_file():
        return ()
    try:
        with pyproject.open("rb") as handle:
            data = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError):
        return ()
    tool = data.get("tool", {})
    if not isinstance(tool, dict):
        return ()
    coverage = tool.get("coverage", {})
    if not isinstance(coverage, dict):
        return ()
    run = coverage.get("run", {})
    if not isinstance(run, dict):
        return ()
    source = run.get("source")
    if isinstance(source, str):
        return (source,)
    if isinstance(source, list) and all(isinstance(item, str) for item in source):
        return tuple(source)
    return ()


def _run_module(
    name: str,
    module: str,
    args: tuple[str, ...],
    project_dir: Path,
    runner: CommandRunner,
) -> CapabilityResult:
    if importlib.util.find_spec(module) is None:
        return CapabilityResult(name, "skipped", f"{module} is not installed")
    command = (sys.executable, "-m", module, *args)
    outcome = runner(command, project_dir)
    return result_from_outcome(name, command, outcome)


def _coverage_summary(outcome: CommandOutcome) -> str | None:
    text = "\n".join(part for part in (outcome.stdout, outcome.stderr) if part)
    for line in reversed(text.splitlines()):
        if "Total coverage:" in line:
            return line.strip()[:SUMMARY_LIMIT]
    return None


def _run_coverage(project_dir: Path, runner: CommandRunner) -> CapabilityResult:
    sources = _coverage_sources(project_dir)
    if not sources:
        return CapabilityResult(
            "coverage",
            "skipped",
            "no [tool.coverage.run] source configured",
        )
    args = (
        "-q",
        *(f"--cov={source}" for source in sources),
        "--cov-report=term-missing",
    )
    if importlib.util.find_spec("pytest") is None:
        return CapabilityResult("coverage", "skipped", "pytest is not installed")
    command = (sys.executable, "-m", "pytest", *args)
    outcome = runner(command, project_dir)
    result = result_from_outcome("coverage", command, outcome)
    summary = _coverage_summary(outcome)
    if summary is None:
        return result
    return CapabilityResult(result.name, result.status, summary, result.command)


def _run_bandit(project_dir: Path, runner: CommandRunner) -> CapabilityResult:
    if not (project_dir / "src").is_dir():
        return CapabilityResult("bandit", "skipped", "no src directory to scan")
    args: list[str] = ["-q"]
    if (project_dir / "pyproject.toml").is_file():
        args.extend(["-c", "pyproject.toml"])
    args.extend(["-r", "src"])
    return _run_module("bandit", "bandit", tuple(args), project_dir, runner)


def _run_pip_audit(project_dir: Path, runner: CommandRunner) -> CapabilityResult:
    if (project_dir / "pyproject.toml").is_file():
        args: tuple[str, ...] = ("--skip-editable",)
    elif (project_dir / "requirements.txt").is_file():
        args = ("-r", "requirements.txt")
    else:
        return CapabilityResult(
            "pip-audit",
            "skipped",
            "no pyproject.toml or requirements.txt to audit",
        )
    return _run_module("pip-audit", "pip_audit", args, project_dir, runner)


def _run_mypy(project_dir: Path, runner: CommandRunner) -> CapabilityResult:
    """Run static type checking with mypy on ``src``."""
    if not (project_dir / "src").is_dir():
        return CapabilityResult("typecheck", "skipped", "no src directory to check")
    if importlib.util.find_spec("mypy") is None:
        return CapabilityResult("typecheck", "skipped", "mypy is not installed")
    command = (sys.executable, "-m", "mypy", "src")
    outcome = runner(command, project_dir)
    return result_from_outcome("typecheck", command, outcome)


PYTHON_ADAPTER = PythonAdapter(
    name="python",
    language="Python",
    markers=(
        "pyproject.toml",
        "requirements.txt",
        "requirements-dev.txt",
        "setup.py",
        "setup.cfg",
        "Pipfile",
    ),
)


def run_python_quality_checks(
    project_dir: Path,
    *,
    runner: CommandRunner = run_command,
) -> list[CapabilityResult]:
    """Run Python quality capabilities for ``project_dir``."""
    return PYTHON_ADAPTER.run_quality_checks(project_dir, runner=runner)
