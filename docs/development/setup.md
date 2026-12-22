# Development Setup

## Prerequisites

- Python 3.13 or newer (managed by `uv` or installed locally)
- `uv`
- Git

## Install

```bash
uv sync
```

The project is installed in editable mode, making the `oef` command available
through `uv run oef`.

## Verify

```bash
uv run oef doctor
```

All checks should report `PASS`.

## Tests and linting

```bash
uv run pytest
uv run ruff check .
./scripts/check.sh
```

Test layout:

- `tests/unit/` — fast unit tests for modules and CLI commands
- `tests/integration/` — end-to-end CLI smoke tests

## Adding a CLI command

1. Add a `@app.command()` function in `src/oef/cli/main.py`.
2. Put reusable logic in a module under `src/oef/`.
3. Add tests under `tests/unit/`.
