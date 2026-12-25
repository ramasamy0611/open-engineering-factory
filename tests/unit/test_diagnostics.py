import importlib.metadata
import sys
import types

from oef import diagnostics
from oef.config import ConfigError, Settings


def test_run_diagnostics_includes_core_checks():
    results = diagnostics.run_diagnostics()
    names = [name for name, _, _ in results]

    assert names == [
        "Python",
        "Virtual environment",
        "pydantic",
        "typer",
        "Configuration",
        "uv",
        "Git",
    ]
    assert all(isinstance(ok, bool) for _, ok, _ in results)
    assert all(isinstance(detail, str) and detail for _, _, detail in results)


def test_python_check_passes_for_supported_version():
    name, ok, detail = diagnostics._check_python()

    assert name == "Python"
    assert ok is (sys.version_info[:3] >= diagnostics.MIN_PYTHON)
    assert detail.startswith(".".join(str(p) for p in sys.version_info[:3]))


def test_package_check_reports_not_installed(monkeypatch):
    def fake_version(package: str) -> str:
        raise importlib.metadata.PackageNotFoundError(package)

    monkeypatch.setattr(importlib.metadata, "version", fake_version)

    assert diagnostics._check_package("pydantic") == (
        "pydantic",
        False,
        "not installed",
    )


def test_config_check_reports_valid_settings(monkeypatch):
    monkeypatch.setattr(diagnostics, "load_settings", lambda: Settings())

    assert diagnostics._check_config() == (
        "Configuration",
        True,
        "logging level INFO",
    )


def test_config_check_reports_invalid_settings(monkeypatch):
    def fail():
        raise ConfigError("Invalid configuration:\nbad level")

    monkeypatch.setattr(diagnostics, "load_settings", fail)

    assert diagnostics._check_config() == (
        "Configuration",
        False,
        "Invalid configuration:",
    )


def test_uv_check_handles_missing_executable(monkeypatch):
    monkeypatch.setattr(diagnostics.shutil, "which", lambda _: None)

    assert diagnostics._check_uv() == ("uv", False, "not found on PATH")


def test_uv_check_reports_version(monkeypatch):
    monkeypatch.setattr(diagnostics.shutil, "which", lambda _: "/usr/local/bin/uv")
    monkeypatch.setattr(
        diagnostics.subprocess,
        "run",
        lambda *args, **kwargs: types.SimpleNamespace(stdout="uv 0.13.13\n"),
    )

    assert diagnostics._check_uv() == ("uv", True, "uv 0.13.13")


def test_git_check_handles_missing_executable(monkeypatch):
    monkeypatch.setattr(diagnostics.shutil, "which", lambda _: None)

    assert diagnostics._check_git() == ("Git", False, "not found on PATH")


def test_git_check_reports_version(monkeypatch):
    monkeypatch.setattr(diagnostics.shutil, "which", lambda _: "/usr/bin/git")
    monkeypatch.setattr(
        diagnostics.subprocess,
        "run",
        lambda *args, **kwargs: types.SimpleNamespace(stdout="git version 2.50.0\n"),
    )

    assert diagnostics._check_git() == ("Git", True, "git version 2.50.0")


def test_command_check_handles_execution_failure(monkeypatch):
    def fail_run(*args, **kwargs):
        raise OSError("permission denied")

    monkeypatch.setattr(diagnostics.shutil, "which", lambda _: "/usr/bin/git")
    monkeypatch.setattr(diagnostics.subprocess, "run", fail_run)

    assert diagnostics._check_git() == (
        "Git",
        False,
        "failed to execute /usr/bin/git",
    )
