# Handoff / Working Todo

> Living document for resuming work. Update after each reviewed step.
> Last updated: 2026-12-24

## Current state

- Repository: `/Users/ramasamymolaiappan/workspace/open-engineering-factory`
- Branch: `main`
- Last pushed: `edfb768 ci: add GitHub Actions quality pipeline (Milestone 2.6)` (CI run #1 green)
- Local Step 3.1 changes committed as:
  `feat: add multi-language project detection (Milestone 3.1)`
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

### Milestone 2 — Engineering Quality Foundation ✅
- [x] 2.1 Structured logging (`e72d7bf`)
- [x] 2.2 Configuration management (`c0ab69c`)
- [x] 2.3 Better diagnostics and health checks (`d9a2ebf`)
- [x] 2.4 Test coverage reporting (`1eab63d`)
- [x] 2.5 Security scanning integration (`57dc608`)
- [x] 2.6 CI pipeline using GitHub Actions (`edfb768`)

### Milestone 3 — Multi-Language Project Support 🚧
- [x] 3.1 Language detection & adapter foundation — completed locally, awaiting push review
- [ ] 3.2 Python quality capabilities (lint, tests, coverage, security) — NEXT
- [ ] 3.3 Java quality capabilities
- [ ] 3.4 TypeScript quality capabilities
- [ ] 3.5 Unified `oef check` across language adapters

### Later milestones
- Agent, pipeline, provider, and template modules.

## Step 3.1 — completed locally

- [x] Added `src/oef/languages/base.py` (`LanguageAdapter` protocol, `MarkerAdapter`, `DetectedProject`)
- [x] Added Python, Java, and TypeScript detection adapters
  - TypeScript matches `tsconfig.json` or `package.json` declaring `typescript`
- [x] Added registry (`ADAPTERS`, `detect_languages()`) and package exports
- [x] Added `oef detect [PATH] [--json]` CLI command
- [x] Added `tests/unit/test_languages.py` and CLI detection tests
- [x] Updated README, architecture overview, roadmap, vision, setup, runbook, handoff
- [x] Validation: Ruff clean, Bandit no issues, 53 tests, 96.28% coverage, pip-audit no known vulnerabilities
- [x] Committed locally with pre-commit checks passing
- [ ] Pause for user review before `git push`

## Useful commands

- `./scripts/check.sh`
- `uv run pytest`
- `uv run pytest --cov=oef --cov-report=term-missing`
- `uv run bandit -c pyproject.toml -r src`
- `uv run pip-audit --skip-editable`
- `uv run oef doctor`
- `uv run oef config`
- `uv run oef detect .`
- `uv run oef detect . --json`
- Debug units → integration:
  `uv run pytest tests/unit/test_config.py::test_load_settings_reads_toml_file -vv`
  `uv run pytest tests/integration/test_cli_smoke.py -vv`

## Decisions / notes

- No `pydantic-settings`: stdlib `tomllib` + Pydantic models keeps deps minimal.
- Config precedence: defaults → `oef.toml` → `OEF_*` env → CLI flags.
- Coverage uses branch coverage and fails below 90%.
- Security scans: Bandit (`src/` only) + pip-audit; targeted nosec only, no global skips.
- CI pins Action commit SHAs; Python 3.13 on `ubuntu-latest`; reuses `scripts/check.sh`.
- Language detection uses `LanguageAdapter` protocol + default `MarkerAdapter`; registry lives in `src/oef/languages/registry.py`.
- Detection supports Python, Java, TypeScript and never executes project code; `--json` returns structured results.
- Next step 3.2: add Python quality capability adapter (lint, tests, coverage, security).
- Production code must not contain IDE-specific files/config.
