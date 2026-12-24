"""Environment diagnostics for the OEF CLI."""

from __future__ import annotations

import importlib.metadata
import shutil
import subprocess  # nosec B404
import sys
from typing import NamedTuple

from oef.config import ConfigError, load_settings


class CheckResult(NamedTuple):
    """Outcome of a single diagnostic check."""

    name: str
    ok: bool
    detail: str


MIN_PYTHON = (3, 13)
REQUIRED_PACKAGES = ("pydantic", "typer")


def _check_python() -> CheckResult:
    current = sys.version_info[:3]
    ok = current >= MIN_PYTHON
    version = ".".join(str(part) for part in current)
    required = ".".join(str(part) for part in MIN_PYTHON)
    detail = f"{version} (requires >= {required})"
    return CheckResult("Python", ok, detail)


def _check_virtualenv() -> CheckResult:
    in_venv = sys.prefix != sys.base_prefix
    detail = sys.prefix if in_venv else "not running inside a virtual environment"
    return CheckResult("Virtual environment", in_venv, detail)


def _check_package(name: str) -> CheckResult:
    try:
        version = importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return CheckResult(name, False, "not installed")
    return CheckResult(name, True, f"version {version}")


def _check_config() -> CheckResult:
    try:
        settings = load_settings()
    except ConfigError as exc:
        detail = str(exc).splitlines()[0] or "invalid configuration"
        return CheckResult("Configuration", False, detail)
    return CheckResult(
        "Configuration",
        True,
        f"logging level {settings.logging.level}",
    )


def _check_command(name: str, command: str) -> CheckResult:
    """Run a fixed `--version` command for an executable found on PATH."""
    executable = shutil.which(command)
    if executable is None:
        return CheckResult(name, False, "not found on PATH")

    try:
        # Fixed args, resolved executable path, shell=False (default).
        result = subprocess.run(  # nosec B603
            [executable, "--version"],
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return CheckResult(name, False, f"failed to execute {executable}")

    output = result.stdout.strip()
    version = output.splitlines()[0] if output else executable
    return CheckResult(name, True, version)


def _check_uv() -> CheckResult:
    return _check_command("uv", "uv")


def _check_git() -> CheckResult:
    return _check_command("Git", "git")


def run_diagnostics() -> list[CheckResult]:
    """Run environment health checks and return structured results."""
    results: list[CheckResult] = [
        _check_python(),
        _check_virtualenv(),
    ]
    results.extend(_check_package(package) for package in REQUIRED_PACKAGES)
    results.append(_check_config())
    results.append(_check_uv())
    results.append(_check_git())
    return results
