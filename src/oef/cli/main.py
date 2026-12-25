import json
from pathlib import Path
from typing import Annotated

import typer

from oef import __version__
from oef.config import CONFIG_FILENAME, ConfigError, Settings, load_settings
from oef.diagnostics import run_diagnostics
from oef.languages import (
    detect_languages,
    run_java_quality_checks,
    run_python_quality_checks,
    run_typescript_quality_checks,
)
from oef.logging import configure_logging
from oef.report import ReportRunner

app = typer.Typer(
    name="oef",
    help="Open Engineering Factory - Software Engineering Platform",
    no_args_is_help=True,
)

_CHECK_LABELS = {
    "passed": "PASS",
    "failed": "FAIL",
    "skipped": "SKIP",
}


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
def version() -> None:
    """Display OEF version."""
    typer.echo(f"Open Engineering Factory v{__version__}")


@app.command()
def info() -> None:
    """Display platform information."""
    typer.echo("Platform: Open Engineering Factory")
    typer.echo(f"Version: {__version__}")
    typer.echo("Runtime: Python")


@app.command()
def detect(
    path: Annotated[
        Path | None,
        typer.Argument(
            help="Project directory to inspect (defaults to current directory)."
        ),
    ] = None,
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Emit detected languages as JSON."),
    ] = False,
) -> None:
    """Detect supported languages in a project directory."""
    root = (path or Path.cwd()).resolve()
    try:
        detected = detect_languages(root)
    except NotADirectoryError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=2) from exc

    if json_output:
        payload = [
            {
                "adapter": project.adapter,
                "language": project.language,
                "root": str(project.root),
                "markers": list(project.markers),
            }
            for project in detected
        ]
        typer.echo(json.dumps(payload, indent=2))
        return

    if not detected:
        typer.echo(f"No supported language detected in {root}")
        return

    typer.echo(f"Detected languages in {root}:")
    for project in detected:
        markers = ", ".join(project.markers)
        typer.echo(f"- {project.language} ({project.adapter}): {markers}")


@app.command()
def check(
    path: Annotated[
        Path | None,
        typer.Argument(
            help="Project directory to check (defaults to current directory)."
        ),
    ] = None,
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Emit check results as JSON."),
    ] = False,
) -> None:
    """Run Python project quality checks."""
    root = (path or Path.cwd()).resolve()
    try:
        detected = detect_languages(root)
    except NotADirectoryError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=2) from exc

    if not detected:
        typer.echo(f"No supported project detected in {root}", err=True)
        raise typer.Exit(code=2)

    all_results = []
    for project in detected:
        if project.adapter == "python":
            all_results.extend(run_python_quality_checks(project.root))
        elif project.adapter == "java":
            all_results.extend(run_java_quality_checks(project.root))
        elif project.adapter == "typescript":
            all_results.extend(run_typescript_quality_checks(project.root))

    results = all_results

    if json_output:
        payload = [
            {
                "name": result.name,
                "status": result.status,
                "detail": result.detail,
                "command": list(result.command),
            }
            for result in results
        ]
        typer.echo(json.dumps(payload, indent=2))
    else:
        typer.echo(f"Quality checks for {root}:")
        for result in results:
            label = _CHECK_LABELS[result.status]
            typer.echo(f"[{label}] {result.name}: {result.detail}")
        passed = sum(1 for result in results if result.status == "passed")
        failed = sum(1 for result in results if result.status == "failed")
        skipped = sum(1 for result in results if result.status == "skipped")
        typer.echo(f"Summary: {passed} passed, {failed} failed, {skipped} skipped")

    if any(result.status == "failed" for result in results):
        raise typer.Exit(code=1)


@app.command()
def config(ctx: typer.Context) -> None:
    """Show the effective configuration."""
    settings: Settings = ctx.obj
    typer.echo(json.dumps(settings.model_dump(), indent=2))


@app.command()
def doctor() -> None:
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


@app.command()
def report(
    path: Annotated[Path, typer.Argument(help="Project path to report on.")] = Path(
        "."
    ),
    json_output: Annotated[
        bool, typer.Option("--json", help="Emit JSON instead of Markdown.")
    ] = False,
    detailed: Annotated[
        bool, typer.Option("--detailed", help="Include raw command output.")
    ] = False,
) -> None:
    """Generate an SDLC report for a project."""
    runner = ReportRunner()
    try:
        rep = runner.run(path)
    except Exception as exc:  # noqa: BLE001
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=2)
    if json_output:
        typer.echo(runner.to_json(rep))
    else:
        typer.echo(rep.to_markdown())
        if detailed:
            for a in rep.aspects:
                for cmd in a.details.get("commands", []):
                    typer.echo(
                        f"\n### {a.name} / {cmd['name']} (exit {cmd['returncode']})"
                    )
                    if cmd.get("stdout"):
                        typer.echo(cmd["stdout"])
                    if cmd.get("stderr"):
                        typer.echo(cmd["stderr"])
    if rep.overall_status == "fail":
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
