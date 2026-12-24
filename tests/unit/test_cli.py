import json

from typer.testing import CliRunner

from oef import __version__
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
