# Handoff / Working Todo

> Living document for resuming work. Update after each reviewed step.
> Last updated: 2026-12-24

## Current state

- Repository: `/Users/ramasamymolaiappan/workspace/open-engineering-factory`
- Branch: `main`
- Last pushed: `57dc608 feat: add security scanning integration (Milestone 2.5)`
- Local Step 2.6 changes committed as:
  `ci: add GitHub Actions quality pipeline (Milestone 2.6)`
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
- [x] 2.6 CI pipeline using GitHub Actions — completed locally, awaiting push review

### Later milestones
- Language adapters: Python first, then Java & TypeScript (planned)
- Agents, pipelines, providers, templates.

### Next up after 2.6 push
- Plan Milestone 3 — language adapter foundation (Python first, Java & TypeScript next)

## Step 2.6 — completed locally

- [x] Added `.github/workflows/ci.yml` (push to `main`, PRs, manual dispatch; `contents: read`; concurrency cancel; 15-minute timeout)
- [x] Pinned `actions/checkout v7.0.1` and `astral-sh/setup-uv v10.4.2` to full commit SHAs
- [x] CI installs uv + Python 3.13, runs `uv sync --locked`, then `./scripts/check.sh`
- [x] Added CI badge and CI notes to README
- [x] Updated development setup, runbook, architecture overview (CI flow diagram), roadmap
- [x] Validation: workflow YAML parses; Ruff clean; Bandit no issues; 35 tests; 94.64% coverage; pip-audit no known vulnerabilities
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
- Debug units → integration:
  `uv run pytest tests/unit/test_config.py::test_load_settings_reads_toml_file -vv`
  `uv run pytest tests/integration/test_cli_smoke.py -vv`

## Decisions / notes

- No `pydantic-settings`: stdlib `tomllib` + Pydantic models keeps deps minimal.
- Config precedence: defaults → `oef.toml` → `OEF_*` env → CLI flags.
- Coverage uses branch coverage and fails below 90%.
- Security scans: Bandit (`src/` only) + pip-audit; targeted nosec only, no global skips.
- Multi-language strategy: adapter-based capabilities, Python first, Java and TypeScript next.
- CI pins Action commit SHAs; Python 3.13 on `ubuntu-latest`; reuses `scripts/check.sh`.
- Next milestone: language adapter foundation (Python first, Java & TypeScript next).
- Production code must not contain IDE-specific files/config.
