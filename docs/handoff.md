# Handoff / Working Todo

> Living document for resuming work. Update after each reviewed step.
> Last updated: 2026-12-24

## Current state

- Repository: `/Users/ramasamymolaiappan/workspace/open-engineering-factory`
- Branch: `main`
- Last pushed: `d9a2ebf feat: improve diagnostics and health checks (Milestone 2.3)`
- Local Step 2.4 changes committed as:
  `test: add coverage reporting (Milestone 2.4)`
  (awaiting user review before push)
- IDE metadata: `.idea/` ignored via `.gitignore`; `.vscode/` removed.

## Workflow rules

- One file at a time: show path + content/diff + why, wait for review before writing.
- Pause after local commit + validation so the user can review before pushing.
- Pre-commit hook runs unit tests, ruff, and security checks.
- Debugging: PyCharm interpreter `.venv/bin/python`, pytest runner.

## Roadmap status

### Milestone 1 — Foundation ✅
- CLI, diagnostics, version/info, tests, ruff, packaging, docs.

### Milestone 2 — Engineering Quality Foundation
- [x] 2.1 Structured logging (`e72d7bf`)
- [x] 2.2 Configuration management (`c0ab69c`)
- [x] 2.3 Better diagnostics and health checks (`d9a2ebf`)
- [x] 2.4 Test coverage reporting — completed locally, awaiting push review
- [ ] 2.5 Security scanning integration — NEXT
- [ ] 2.6 CI pipeline using GitHub Actions

### Later milestones
- Agents, pipelines, providers, templates.

## Step 2.4 — completed locally

- [x] Added `pytest-cov 7.1.0` (with `coverage 7.18.0`) dev dependency
- [x] Configured branch coverage for `oef` with 90% minimum gate in `pyproject.toml`
- [x] Updated `scripts/check.sh` to report coverage
- [x] Ignored coverage artifacts in `.gitignore`
- [x] Updated README and development setup docs
- [x] Validation: 35 tests passed, 94.64% branch coverage
- [x] Committed locally with pre-commit checks passing
- [ ] Pause for user review before `git push`

## Useful commands

- `./scripts/check.sh`
- `uv run pytest`
- `uv run pytest --cov=oef --cov-report=term-missing`
- `uv run oef doctor`
- `uv run oef config`
- Debug units → integration:
  `uv run pytest tests/unit/test_config.py::test_load_settings_reads_toml_file -vv`
  `uv run pytest tests/integration/test_cli_smoke.py -vv`

## Decisions / notes

- No `pydantic-settings`: stdlib `tomllib` + Pydantic models keeps deps minimal.
- Config precedence: defaults → `oef.toml` → `OEF_*` env → CLI flags.
- Coverage uses branch coverage and fails below 90%.
- Production code must not contain IDE-specific files/config.
