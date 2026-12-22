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
