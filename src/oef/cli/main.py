import typer

from oef import __version__
from oef.diagnostics import run_diagnostics

app = typer.Typer(
    name="oef",
    help="Open Engineering Factory - Software Engineering Platform",
    no_args_is_help=True,
)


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
