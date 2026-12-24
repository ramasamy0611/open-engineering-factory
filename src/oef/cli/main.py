import json
from pathlib import Path
from typing import Annotated

import typer

from oef import __version__
from oef.config import CONFIG_FILENAME, ConfigError, Settings, load_settings
from oef.diagnostics import run_diagnostics
from oef.logging import configure_logging

app = typer.Typer(
    name="oef",
    help="Open Engineering Factory - Software Engineering Platform",
    no_args_is_help=True,
)


def _load_cli_settings(config: Path | None, log_level: str | None) -> Settings:
    overrides = {"logging": {"level": log_level}} if log_level else None
    try:
        return load_settings(config, overrides=overrides)
    except ConfigError as exc:
        typer.echo(f"Configuration error: {exc}", err=True)
        raise typer.Exit(code=2) from exc


@app.callback()
def main(
    ctx: typer.Context,
    config: Annotated[
        Path | None,
        typer.Option("--config", help=f"Path to an {CONFIG_FILENAME} file."),
    ] = None,
    log_level: Annotated[
        str | None,
        typer.Option(
            "--log-level",
            help="Override logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).",
        ),
    ] = None,
) -> None:
    """Open Engineering Factory CLI."""
    settings = _load_cli_settings(config, log_level)
    configure_logging(settings.logging.level)
    ctx.obj = settings


@app.command()
def version():
    """Display OEF version."""
    typer.echo(f"Open Engineering Factory v{__version__}")


@app.command()
def info():
    """Display platform information."""
    typer.echo("Platform: Open Engineering Factory")
    typer.echo(f"Version: {__version__}")
    typer.echo("Runtime: Python")


@app.command()
def config(ctx: typer.Context) -> None:
    """Show the effective configuration."""
    settings: Settings = ctx.obj
    typer.echo(json.dumps(settings.model_dump(), indent=2))


@app.command()
def doctor():
    """Check development environment health."""
    results = run_diagnostics()

    typer.echo("\nOEF Environment Diagnostics")
    typer.echo("=" * 40)

    for name, status, detail in results:
        symbol = "PASS" if status else "WARN"
        typer.echo(f"[{symbol}] {name}: {detail}")

    passed = sum(1 for _, status, _ in results if status)

    typer.echo("=" * 40)
    typer.echo(f"Passed: {passed}/{len(results)}")


if __name__ == "__main__":
    app()
