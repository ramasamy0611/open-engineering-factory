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
| `Configuration: ...` | Fix `oef.toml` or `OEF_*` environment variables, then inspect with `uv run oef config`. |
| `uv: not found on PATH` | Install `uv` (https://docs.astral.sh/uv/) and ensure it is on `PATH`. |
| `Git: not found on PATH` | Install Git and ensure it is on `PATH`. |

## Language detection

`uv run oef detect [PATH]` inspects project-root marker files and does not
execute project code. `--json` emits structured results.

| Symptom | Resolution |
| --- | --- |
| No supported language detected | Point at the project root and ensure markers such as `pyproject.toml`, `pom.xml`, `tsconfig.json`, or `package.json` (with a `typescript` dependency) exist. |
| TypeScript not detected with `package.json` | Add `tsconfig.json` or declare `typescript` under dependencies, devDependencies, or peerDependencies. |
| Multiple languages reported | Expected for polyglot repositories; each matching adapter lists its marker files. |
| Exit code 2 with "Project directory not found" | Pass an existing directory path. |

## Python quality checks

Run the Python quality capabilities for a project:

```bash
uv run oef check .
uv run oef check . --json
```

`oef check` runs lint (Ruff), tests (pytest), coverage (pytest-cov using
`[tool.coverage.run] source`), bandit (Bandit on `src/`), and pip-audit
(`pyproject.toml` environment or `requirements.txt`). Missing tools or
configuration are reported as `[SKIP]`. Exit code is `1` for any failed check
and `2` for a missing directory or non-Python project.

| Symptom | Resolution |
| --- | --- |
| `[FAIL] lint` | Fix Ruff findings; run `uv run ruff check .`. |
| `[FAIL] tests` | Fix failing tests; run `uv run pytest -q`. |
| `[FAIL] coverage` | Add tests or adjust coverage scope; the gate uses `[tool.coverage.report] fail_under`. |
| `[FAIL] bandit` | Fix or justify the finding; targeted `# nosec BXXX` only. |
| `[FAIL] pip-audit` | Upgrade the affected package (`uv lock --upgrade-package <name>`), then `uv sync`. |
| `[SKIP] coverage` | Add `[tool.coverage.run] source = ["package"]` to `pyproject.toml`. |
| `[SKIP] bandit` | Add a `src/` directory or run from the project root that contains it. |
| `[SKIP] pip-audit` | Provide `pyproject.toml` or `requirements.txt`. |
| `[SKIP] ... is not installed` | Run `uv sync` (tools are dev dependencies). |
| Exit code 2 with "No Python project detected" | Point `oef check` at a Python project root containing a marker such as `pyproject.toml`. |

## Security scans

`./scripts/check.sh` runs two Python security scans:

- **Bandit** (`uv run bandit -c pyproject.toml -r src`) — static analysis of `src/`
- **pip-audit** (`uv run pip-audit --skip-editable`) — known vulnerabilities in
  installed dependencies

`oef check` also runs Bandit and pip-audit as capabilities. Security scanning
currently covers Python (Bandit + pip-audit); Java and TypeScript security tools
will be added with their adapter capabilities.

| Symptom | Resolution |
| --- | --- |
| Bandit reports BXXX | Fix the finding. If the risk is accepted, suppress only that check with a targeted `# nosec BXXX` comment and explain why — never disable the rule globally. |
| pip-audit reports a vulnerability | Upgrade the affected package: `uv lock --upgrade-package <name>`, then `uv sync`, and re-run `./scripts/check.sh`. |
| pip-audit cannot fetch vulnerability data | Check network/proxy access to PyPI and re-run. Offline, run the other checks individually. |
| Bandit config error | Run from the repository root and confirm `-c pyproject.toml` is passed. |

## CI pipeline

The `CI` workflow (`.github/workflows/ci.yml`) runs on pushes to `main` and
pull requests. It installs uv and Python 3.13, runs `uv sync --locked`, then
runs `./scripts/check.sh`.

| Symptom | Resolution |
| --- | --- |
| Quality gate step fails | Reproduce locally with `./scripts/check.sh` and fix the first failing step. |
| `uv sync --locked` fails | Lockfile is out of date: run `uv lock`, commit `uv.lock`, and push. |
| Python or uv setup fails | Inspect the `Set up uv` / `Install Python 3.13` step logs and check runner network access. |
| Need to re-run CI | Push a new commit, use **Re-run jobs** in GitHub Actions, or trigger `workflow_dispatch` manually. |

## Release/version updates

Update the version in both `pyproject.toml` and `src/oef/__init__.py`.
