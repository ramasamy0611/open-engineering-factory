import json

from typer.testing import CliRunner

from oef import __version__
from oef.capabilities import CapabilityResult
from oef.cli.main import app

runner = CliRunner()


def test_version():
    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0
    assert result.stdout.strip() == f"Open Engineering Factory v{__version__}"


def test_info():
    result = runner.invoke(app, ["info"])

    assert result.exit_code == 0
    assert "Platform: Open Engineering Factory" in result.stdout
    assert f"Version: {__version__}" in result.stdout
    assert "Runtime: Python" in result.stdout


def test_doctor():
    result = runner.invoke(app, ["doctor"])

    assert result.exit_code == 0
    assert "OEF Environment Diagnostics" in result.stdout
    assert "[PASS] Python:" in result.stdout
    assert "[PASS] pydantic:" in result.stdout
    assert "Passed:" in result.stdout


def test_no_args_shows_help():
    result = runner.invoke(app, [])

    assert "Open Engineering Factory" in result.stdout
    assert "doctor" in result.stdout


def test_detect_python_project(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")

    result = runner.invoke(app, ["detect", str(tmp_path)])

    assert result.exit_code == 0
    assert f"Detected languages in {tmp_path.resolve()}" in result.stdout
    assert "- Python (python): pyproject.toml" in result.stdout


def test_detect_multiple_languages_with_json(tmp_path):
    (tmp_path / "pom.xml").write_text("", encoding="utf-8")
    package = {"devDependencies": {"typescript": "^5.9.0"}}
    (tmp_path / "package.json").write_text(json.dumps(package), encoding="utf-8")

    result = runner.invoke(app, ["detect", str(tmp_path), "--json"])

    assert result.exit_code == 0
    assert json.loads(result.stdout) == [
        {
            "adapter": "java",
            "language": "Java",
            "root": str(tmp_path.resolve()),
            "markers": ["pom.xml"],
        },
        {
            "adapter": "typescript",
            "language": "TypeScript",
            "root": str(tmp_path.resolve()),
            "markers": ["package.json"],
        },
    ]


def test_detect_no_match_returns_empty_json(tmp_path):
    result = runner.invoke(app, ["detect", str(tmp_path), "--json"])

    assert result.exit_code == 0
    assert json.loads(result.stdout) == []


def test_detect_no_match_prints_message(tmp_path):
    result = runner.invoke(app, ["detect", str(tmp_path)])

    assert result.exit_code == 0
    expected = f"No supported language detected in {tmp_path.resolve()}"
    assert expected in result.stdout


def test_detect_missing_directory_exits_with_error(tmp_path):
    missing = tmp_path / "missing"

    result = runner.invoke(app, ["detect", str(missing)])

    assert result.exit_code == 2
    assert "Project directory not found" in result.output


def test_check_prints_results_and_fails_on_failed_capability(
    tmp_path,
    monkeypatch,
):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    calls = []

    def fake_checks(root):
        calls.append(root)
        return [
            CapabilityResult("lint", "passed", "All checks passed!", ("ruff",)),
            CapabilityResult(
                "tests",
                "failed",
                "exit code 1: 1 failed",
                ("pytest",),
            ),
            CapabilityResult("coverage", "skipped", "no source"),
        ]

    monkeypatch.setattr("oef.cli.main.run_python_quality_checks", fake_checks)

    result = runner.invoke(app, ["check", str(tmp_path)])

    assert result.exit_code == 1
    assert calls == [tmp_path.resolve()]
    assert f"Quality checks for {tmp_path.resolve()} (Python):" in result.stdout
    assert "[PASS] lint: All checks passed!" in result.stdout
    assert "[FAIL] tests: exit code 1: 1 failed" in result.stdout
    assert "[SKIP] coverage: no source" in result.stdout
    assert "Summary: 1 passed, 1 failed, 1 skipped" in result.stdout


def test_check_json_output_passes(tmp_path, monkeypatch):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    monkeypatch.setattr(
        "oef.cli.main.run_python_quality_checks",
        lambda root: [
            CapabilityResult(
                "lint",
                "passed",
                "All checks passed!",
                ("ruff", "check"),
            )
        ],
    )

    result = runner.invoke(app, ["check", str(tmp_path), "--json"])

    assert result.exit_code == 0
    assert json.loads(result.stdout) == [
        {
            "name": "lint",
            "status": "passed",
            "detail": "All checks passed!",
            "command": ["ruff", "check"],
        }
    ]


def test_check_requires_python_project(tmp_path):
    result = runner.invoke(app, ["check", str(tmp_path)])

    assert result.exit_code == 2
    expected = f"No Python project detected in {tmp_path.resolve()}"
    assert expected in result.output


def test_check_missing_directory_exits_with_error(tmp_path):
    missing = tmp_path / "missing"

    result = runner.invoke(app, ["check", str(missing)])

    assert result.exit_code == 2
    assert "Project directory not found" in result.output
