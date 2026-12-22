from typer.testing import CliRunner

from oef.cli.main import app

runner = CliRunner()


def test_cli_smoke_commands():
    for args in (["version"], ["info"], ["doctor"]):
        result = runner.invoke(app, args)
        assert result.exit_code == 0, result.stdout
