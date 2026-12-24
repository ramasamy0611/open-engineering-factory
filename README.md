# Open Engineering Factory

Open-source AI-powered software engineering platform.

> Currently at **v0.1.0** — a working `oef` CLI with environment diagnostics,
> laying the foundation for agents, pipelines, providers, and templates.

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

- [Architecture overview](docs/architecture/overview.md)
- [Roadmap](docs/roadmap.md)
- [Development setup](docs/development/setup.md)
- [Operations runbook](docs/operations/runbook.md)
