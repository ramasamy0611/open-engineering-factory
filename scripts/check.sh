#!/usr/bin/env bash
set -euo pipefail

uv run ruff check .
uv run bandit -c pyproject.toml -r src
uv run pytest --cov=oef --cov-report=term-missing
uv run pip-audit --skip-editable
