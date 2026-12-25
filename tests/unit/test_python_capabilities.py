import sys

import pytest

from oef.capabilities import CapabilityResult, CommandOutcome
from oef.languages.python import (
    PYTHON_ADAPTER,
    _coverage_sources,
    run_python_quality_checks,
)


def test_python_adapter_runs_all_capabilities(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[tool.coverage.run]\nsource = ["oef"]\n',
        encoding="utf-8",
    )
    (tmp_path / "src").mkdir()
    calls = []

    def runner(command, cwd):
        calls.append((command, cwd))
        if "--cov=oef" in command:
            return CommandOutcome(
                0,
                "TOTAL 331 7 72 8 96%\n"
                "Required test coverage of 90.0% reached. "
                "Total coverage: 96.28%\n",
            )
        return CommandOutcome(0, "All checks passed!\n")

    results = run_python_quality_checks(tmp_path, runner=runner)

    assert [result.name for result in results] == [
        "lint",
        "tests",
        "coverage",
        "bandit",
        "typecheck",
        "pip-audit",
    ]
    assert [result.status for result in results] == ["passed"] * 6
    assert results[2].detail == (
        "Required test coverage of 90.0% reached. Total coverage: 96.28%"
    )
    assert calls == [
        ((sys.executable, "-m", "ruff", "check", "."), tmp_path),
        ((sys.executable, "-m", "pytest", "-q"), tmp_path),
        (
            (
                sys.executable,
                "-m",
                "pytest",
                "-q",
                "--cov=oef",
                "--cov-report=term-missing",
            ),
            tmp_path,
        ),
        (
            (
                sys.executable,
                "-m",
                "bandit",
                "-q",
                "-c",
                "pyproject.toml",
                "-r",
                "src",
            ),
            tmp_path,
        ),
        ((sys.executable, "-m", "mypy", "src"), tmp_path),
        (
            (sys.executable, "-m", "pip_audit", "--skip-editable"),
            tmp_path,
        ),
    ]


def test_python_adapter_reports_failed_capability(tmp_path):
    (tmp_path / "requirements.txt").write_text("", encoding="utf-8")
    (tmp_path / "src").mkdir()

    def runner(command, cwd):
        if "ruff" in command:
            return CommandOutcome(1, "", "Found 2 errors\n")
        return CommandOutcome(0, "ok")

    results = run_python_quality_checks(tmp_path, runner=runner)
    by_name = {result.name: result for result in results}

    assert by_name["lint"].status == "failed"
    assert by_name["lint"].detail == "exit code 1: Found 2 errors"
    assert by_name["tests"].status == "passed"
    assert by_name["coverage"].status == "skipped"
    assert by_name["coverage"].detail == "no [tool.coverage.run] source configured"
    assert by_name["bandit"].command == (
        sys.executable,
        "-m",
        "bandit",
        "-q",
        "-r",
        "src",
    )
    assert by_name["pip-audit"].command == (
        sys.executable,
        "-m",
        "pip_audit",
        "-r",
        "requirements.txt",
    )


def test_python_adapter_skips_missing_project_inputs(tmp_path):
    def runner(command, cwd):
        return CommandOutcome(0, "ok")

    results = PYTHON_ADAPTER.run_quality_checks(tmp_path, runner=runner)
    by_name = {result.name: result for result in results}

    assert by_name["coverage"] == CapabilityResult(
        "coverage",
        "skipped",
        "no [tool.coverage.run] source configured",
    )
    assert by_name["bandit"] == CapabilityResult(
        "bandit",
        "skipped",
        "no src directory to scan",
    )
    assert by_name["pip-audit"] == CapabilityResult(
        "pip-audit",
        "skipped",
        "no pyproject.toml or requirements.txt to audit",
    )


def test_python_adapter_skips_capabilities_when_tools_are_missing(
    tmp_path,
    monkeypatch,
):
    (tmp_path / "pyproject.toml").write_text(
        '[tool.coverage.run]\nsource = ["oef"]\n',
        encoding="utf-8",
    )
    (tmp_path / "src").mkdir()
    monkeypatch.setattr(
        "oef.languages.python.importlib.util.find_spec",
        lambda name: None,
    )
    calls = []

    def runner(command, cwd):
        calls.append(command)
        return CommandOutcome(0)

    results = run_python_quality_checks(tmp_path, runner=runner)

    assert calls == []
    assert [result.status for result in results] == ["skipped"] * 6
    assert [result.detail for result in results] == [
        "ruff is not installed",
        "pytest is not installed",
        "pytest is not installed",
        "bandit is not installed",
        "mypy is not installed",
        "pip_audit is not installed",
    ]


def test_coverage_falls_back_to_generic_summary_without_coverage_line(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[tool.coverage.run]\nsource = ["oef"]\n',
        encoding="utf-8",
    )

    def runner(command, cwd):
        if "--cov=oef" in command:
            return CommandOutcome(1, "", "FAILED tests/test_x.py\n")
        return CommandOutcome(0)

    results = run_python_quality_checks(tmp_path, runner=runner)
    coverage = next(result for result in results if result.name == "coverage")

    assert coverage.status == "failed"
    assert coverage.detail == "exit code 1: FAILED tests/test_x.py"


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        ('[tool.coverage.run]\nsource = "my_pkg"\n', ("my_pkg",)),
        ('[tool.coverage.run]\nsource = ["a", "b"]\n', ("a", "b")),
        ("[tool.coverage.run]\nsource = [1, 2]\n", ()),
        ("[tool.coverage.run]\n", ()),
        ("[tool]\ncoverage = 1\n", ()),
        ("[tool.coverage]\nrun = 1\n", ()),
        ("tool = 1\n", ()),
        ("not valid toml [", ()),
    ],
)
def test_coverage_sources_variants(tmp_path, content, expected):
    (tmp_path / "pyproject.toml").write_text(content, encoding="utf-8")

    assert _coverage_sources(tmp_path) == expected
