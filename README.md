# Open Engineering Factory

Open-source AI-powered software engineering platform.

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/)
- Git

## Setup

```bash
uv sync
```

This installs runtime and development dependencies and registers the `oef`
command in `.venv/bin/oef`.

## CLI usage

```bash
uv run oef --help
uv run oef version
uv run oef info
uv run oef doctor
```

`oef doctor` runs environment diagnostics and reports PASS/WARN for:

- Python version (3.13+)
- Active virtual environment
- Required packages (`pydantic`, `typer`)
- Git availability

## Development

```bash
# Run tests
uv run pytest

# Lint and format check
uv run ruff check .

# Run all checks
./scripts/check.sh
```

See:

- [Architecture overview](docs/architecture/overview.md)
- [Development setup](docs/development/setup.md)
- [Operations runbook](docs/operations/runbook.md)
