# Open Engineering Factory

[![CI](https://github.com/ramasamy0611/open-engineering-factory/actions/workflows/ci.yml/badge.svg)](https://github.com/ramasamy0611/open-engineering-factory/actions/workflows/ci.yml)

**Open-source AI-powered software engineering platform.**

## What is OEF?

Open Engineering Factory (`oef`) is an open-source, AI-powered software
engineering platform. It packages engineering best practices into a single
CLI so teams can check project health, enforce quality standards, and — on
the roadmap — orchestrate AI agents, reusable workflows, and model providers
without leaving their own environment.

**Vision:** make high-quality software engineering repeatable and accessible
to every team, using open, vendor-neutral tooling that augments engineers
while preserving their standards.

> **Status: v0.1.0** — engineering quality foundation complete (configuration,
> structured logging, diagnostics, coverage, security scanning, CI),
> multi-language project detection (`oef detect`), and Python quality checks
> (`oef check`).

## Who it is for

- Engineering teams adopting AI coding tools that need guardrails.
- Platform teams standardizing quality across many repositories.
- Companies that need transparent, self-hostable automation.

## Benefits for companies

| Benefit | What it means |
| --- | --- |
| Consistent quality gates | One diagnostics and validation layer applied the same way across teams and projects. |
| Faster onboarding | Templates and pipelines encode best practices so new engineers and new repos start productive sooner. |
| Safer AI adoption | Quality, coverage, and security checks come first, before agents are trusted to change code. |
| Vendor flexibility | Provider abstractions keep model choices open instead of locking workflows to one AI vendor. |
| Lower total cost | Open source, minimal runtime dependencies, and incremental adoption starting from one CLI command. |
| Transparency and auditability | Local execution, structured JSON logs, and an open roadmap teams can inspect and extend. |

Today `oef doctor`, `oef detect`, and `oef check` deliver the first of these
benefits; the rest is tracked in the [roadmap](docs/roadmap.md). See
[Vision & value](docs/vision.md) for the longer version.

## Architecture at a glance

```mermaid
flowchart LR
    Dev([Developer]) -->|"oef ..."| CLI["oef CLI"]

    CLI --> Diag["diagnostics ✅"]
    CLI --> Lang["language detection ✅"]
    CLI --> Qual["Python quality checks ✅"]
    CLI --> Tpl["templates 🔲"]
    CLI --> Pipe["pipelines 🔲"]
    CLI --> Agents["agents ✅"]
    CLI --> Prov["providers ✅"]
    CLI --> RAG["rag ✅"]
    CLI --> Orch["orchestration ✅"]
    CLI --> Exec["execution ✅"]
    CLI --> Obs["observability ✅"]
    CLI --> Guard["guardrails ✅"]

    Pipe --> Agents
    Agents --> Tpl
    Agents --> Prov
    Agents --> RAG
    Agents --> Orch
    Agents --> Exec
    Agents --> Obs
    Agents --> Guard
    Prov --> Models[("LLM providers")]

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef planned fill:#f1f5f9,stroke:#64748b,color:#334155,stroke-dasharray: 4 3;
    classDef ext fill:#fef3c7,stroke:#d97706,color:#78350f;
    class Diag,Lang,Qual,Prov,Agents,RAG,Orch,Exec,Obs,Guard done;
    class Tpl,Pipe planned;
    class Models ext;
```

✅ implemented · 🔲 planned — see
[Architecture overview](docs/architecture/overview.md) for the full diagrams.

## Language support

OEF is designed to validate projects across major languages through language
adapters. Project detection (`oef detect`) supports Python, Java, and
TypeScript today. Python quality checks (`oef check` — lint, tests, coverage,
security) are implemented; Java and TypeScript quality capability adapters are
planned next.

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
uv run oef config
uv run oef detect .
uv run oef detect . --json
uv run oef check .
uv run oef check . --json
```

`oef doctor` runs environment diagnostics and reports PASS/WARN for:

- Python version (3.13+)
- Active virtual environment
- Required packages (`pydantic`, `typer`)
- Configuration validity and logging level
- `uv` availability
- Git availability

### Language detection

`oef detect [PATH]` inspects project-root marker files without executing project
code:

- Python: `pyproject.toml`, `requirements*.txt`, `setup.py`, `setup.cfg`, `Pipfile`
- Java: `pom.xml`, `build.gradle`, `build.gradle.kts`, `settings.gradle*`
- TypeScript: `tsconfig.json` or a `package.json` declaring the `typescript` dependency

Use `--json` for structured output suitable for pipelines and AI agents.

### Python quality checks

`oef check [PATH]` runs the Python quality capabilities for the project:

- **lint** — Ruff (`ruff check .`)
- **tests** — pytest (`pytest -q`)
- **coverage** — pytest + pytest-cov using `[tool.coverage.run] source` from `pyproject.toml`
- **bandit** — Bandit over `src/`, using `pyproject.toml` config when present
- **pip-audit** — audits the environment (`pyproject.toml`) or `requirements.txt`

Checks whose tool or configuration is missing report `[SKIP]` with a clear
reason. The command exits `1` if any check fails, `2` if the path is missing or
no Python project is detected, and `0` otherwise. Use `--json` for structured
results.

`oef check` currently supports Python projects; unified checking across Java
and TypeScript adapters is planned in Milestone 3.

## Configuration

OEF reads settings from `oef.toml` (searched upward from the current
directory), `OEF_*` environment variables, and CLI flags:

```toml
[logging]
level = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

```bash
uv run oef config                                    # show effective settings
env OEF_LOGGING__LEVEL=DEBUG uv run oef config       # env override
uv run oef --log-level DEBUG config                  # CLI override
uv run oef --config path/to/oef.toml config
```

Precedence: defaults < `oef.toml` < environment < CLI flags. See
[Configuration](docs/configuration.md) for details.

## Development

```bash
# Run tests
uv run pytest

# Run tests with coverage report (fails below 90%)
uv run pytest --cov=oef --cov-report=term-missing

# Lint and format check
uv run ruff check .

# Security scans (Python)
uv run bandit -c pyproject.toml -r src
uv run pip-audit --skip-editable

# Run all checks
./scripts/check.sh
```

The same checks run automatically in GitHub Actions on pushes to `main` and
pull requests via `.github/workflows/ci.yml`.

See:

- [Vision & value](docs/vision.md)
- [Architecture overview](docs/architecture/overview.md)
- [Configuration](docs/configuration.md)
- [Roadmap](docs/roadmap.md)
- [Development setup](docs/development/setup.md)
- [Operations runbook](docs/operations/runbook.md)
