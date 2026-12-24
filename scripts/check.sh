#!/usr/bin/env bash
set -euo pipefail

uv run ruff check .
uv run pytest --cov=oef --cov-report=term-missing
