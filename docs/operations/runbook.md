# Operations Runbook

## Health check

Run the environment diagnostics:

```bash
uv run oef doctor
```

Each check prints `[PASS]` or `[WARN]` with a detail message.

## Common warnings

| Warning | Resolution |
| --- | --- |
| `Python: ... (requires >= 3.13)` | Use Python 3.13+ (for example via `uv python install 3.13`). |
| `Virtual environment: not running inside...` | Activate `.venv` or run commands through `uv run`. |
| `pydantic: not installed` | Run `uv sync`. |
| `typer: not installed` | Run `uv sync`. |
| `Git: not found on PATH` | Install Git and ensure it is on `PATH`. |

## Release/version updates

Update the version in both `pyproject.toml` and `src/oef/__init__.py`.
