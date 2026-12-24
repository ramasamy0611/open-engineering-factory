# Open Engineering Factory

**Open-source AI-powered software engineering platform.**

OEF helps companies turn engineering work into reliable, repeatable
workflows — one open CLI for project health checks, quality standards, and
(planned) AI agents, pipelines, providers, and templates.

> **Status: v0.1.0** — a working `oef` CLI with environment diagnostics
> (`oef doctor`) and structured logging, laying the foundation for the rest
> of the platform.

## Why OEF for companies

- **Consistent quality gates** — validate environments and projects the same
  way across teams.
- **Faster onboarding** — reusable templates and pipelines encode best
  practices so engineers start productive sooner.
- **No AI vendor lock-in** — pluggable providers keep model choices open.
- **Safer automation** — diagnostics, logging, coverage, and security checks
  come before agents are allowed to change code.
- **Open and extensible** — inspect, self-host, and adapt the platform to your
  own engineering standards.

Today `oef doctor` delivers the first of these benefits; the rest is tracked
in the [roadmap](docs/roadmap.md). See [Vision & value](docs/vision.md) for
the short company pitch.

## Architecture at a glance

```mermaid
flowchart LR
    Dev([Developer]) -->|"oef ..."| CLI["oef CLI"]

    CLI --> Diag["diagnostics ✅"]
    CLI --> Tpl["templates 🔲"]
    CLI --> Pipe["pipelines 🔲"]
    CLI --> Agents["agents 🔲"]
    CLI --> Prov["providers 🔲"]

    Pipe --> Agents
    Agents --> Tpl
    Agents --> Prov
    Prov --> Models[("LLM providers")]

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef planned fill:#f1f5f9,stroke:#64748b,color:#334155,stroke-dasharray: 4 3;
    classDef ext fill:#fef3c7,stroke:#d97706,color:#78350f;
    class Diag done;
    class Tpl,Pipe,Agents,Prov planned;
    class Models ext;
```

✅ implemented · 🔲 planned — see
[Architecture overview](docs/architecture/overview.md) for the full diagrams.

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

- [Vision & value](docs/vision.md)
- [Architecture overview](docs/architecture/overview.md)
- [Roadmap](docs/roadmap.md)
- [Development setup](docs/development/setup.md)
- [Operations runbook](docs/operations/runbook.md)
