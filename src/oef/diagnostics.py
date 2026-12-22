"""Environment diagnostics for the OEF CLI."""

from __future__ import annotations

import importlib.metadata
import shutil
import subprocess
import sys

CheckResult = tuple[str, bool, str]

MIN_PYTHON = (3, 13)
REQUIRED_PACKAGES = ("pydantic", "typer")


def _check_python() -> CheckResult:
    current = sys.version_info[:3]
    ok = current >= MIN_PYTHON
    version = ".".join(str(part) for part in current)
    required = ".".join(str(part) for part in MIN_PYTHON)
    detail = f"{version} (requires >= {required})"
    return "Python", ok, detail


def _check_virtualenv() -> CheckResult:
    in_venv = sys.prefix != sys.base_prefix
    detail = sys.prefix if in_venv else "not running inside a virtual environment"
    return "Virtual environment", in_venv, detail


def _check_package(name: str) -> CheckResult:
    try:
        version = importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return name, False, "not installed"
    return name, True, f"version {version}"


def _check_git() -> CheckResult:
    executable = shutil.which("git")
    if executable is None:
        return "Git", False, "not found on PATH"

    try:
        result = subprocess.run(
            [executable, "--version"],
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return "Git", False, f"failed to execute {executable}"

    version = result.stdout.strip() or executable
    return "Git", True, version


def run_diagnostics() -> list[CheckResult]:
    """Run environment health checks and return ``(name, ok, detail)`` results."""
    results: list[CheckResult] = [
        _check_python(),
        _check_virtualenv(),
    ]
    results.extend(_check_package(package) for package in REQUIRED_PACKAGES)
    results.append(_check_git())
    return results
