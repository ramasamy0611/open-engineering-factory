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
uv run oef detect .
uv run oef check .
```

All diagnostics should report `PASS`, detection should report Python (python)
for this repository, and quality checks should all pass.

## Tests, linting, and security

```bash
uv run pytest
uv run pytest --cov=oef --cov-report=term-missing
uv run ruff check .
uv run bandit -c pyproject.toml -r src
uv run pip-audit --skip-editable
./scripts/check.sh
```

Coverage uses branch coverage for the `oef` package and fails if total coverage
drops below 90% (configured under `[tool.coverage.*]` in `pyproject.toml`).

`uv run oef check .` runs lint, tests, coverage, Bandit, and pip-audit as
normalized capabilities with text or `--json` output. `./scripts/check.sh`
remains the CI quality gate.

Security scanning uses Bandit on Python source under `src/` (configured under
`[tool.bandit]` in `pyproject.toml`) and pip-audit for installed dependencies.
pip-audit needs network access to fetch vulnerability data. Both scans run in
`./scripts/check.sh`. If Bandit reports an accepted risk, suppress only that
specific check with a targeted `# nosec BXXX` comment and explain why — do not
disable rules globally.

CI runs the same script in GitHub Actions on pushes to `main` and pull requests
(`.github/workflows/ci.yml`, Python 3.13 on `ubuntu-latest`). Run
`./scripts/check.sh` locally before pushing to match CI.

Test layout:

- `tests/unit/` — fast unit tests for modules and CLI commands
- `tests/integration/` — end-to-end CLI smoke tests

## Adding a CLI command

1. Add a `@app.command()` function in `src/oef/cli/main.py`.
2. Put reusable logic in a module under `src/oef/`.
3. Add tests under `tests/unit/`.
