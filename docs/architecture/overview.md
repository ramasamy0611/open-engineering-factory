# Architecture Overview

Open Engineering Factory (`oef`) is a Python CLI platform for AI-assisted
software engineering workflows.

## How it works today

`oef` is a thin Typer CLI on top of small, testable modules. The only
implemented module so far is environment diagnostics, exposed through
`oef doctor`.

```mermaid
flowchart TD
    Dev([Developer]) -->|"uv run oef ..."| CLI["oef CLI<br/>(Typer)"]

    CLI --> Version["oef version"]
    CLI --> Info["oef info"]
    CLI --> Doctor["oef doctor"]
    CLI --> Config["oef config"]

    Config --> Settings["config.py<br/>oef.toml · OEF_* env · CLI flags"]
    Doctor --> Diag["diagnostics.py<br/>environment checks"]
    Diag --> Checks{"Checks"}
    Checks --> Py["Python 3.13+"]
    Checks --> Venv["Virtual environment"]
    Checks --> Pkg["pydantic · typer"]
    Checks --> Git["Git on PATH"]

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef core fill:#dbeafe,stroke:#2563eb,color:#1e3a8a;
    class CLI,Version,Info,Doctor,Config,Settings,Diag,Checks,Py,Venv,Pkg,Git done;
```

## Where it's headed (planned)

The roadmap turns `oef` into a modular platform: templates and pipelines
orchestrate agents, which call model/provider integrations, all driven from
one CLI.

```mermaid
flowchart LR
    Dev([Developer]) -->|"oef <command>"| CLI["oef CLI"]

    CLI --> Diag["diagnostics/<br/>✅ environment checks"]
    CLI --> Tpl["templates/<br/>🔲 project & prompt templates"]
    CLI --> Pipe["pipelines/<br/>🔲 workflow orchestration"]
    CLI --> Agents["agents/<br/>🔲 AI engineering agents"]
    CLI --> Prov["providers/<br/>🔲 model & tool integrations"]

    Pipe --> Agents
    Agents --> Tpl
    Agents --> Prov
    Prov --> Models[("LLM / model providers")]

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef planned fill:#f1f5f9,stroke:#64748b,color:#334155,stroke-dasharray: 4 3;
    classDef ext fill:#fef3c7,stroke:#d97706,color:#78350f;
    class Diag done;
    class Tpl,Pipe,Agents,Prov planned;
    class Models ext;
```

Legend: ✅/green = implemented, 🔲/dashed = planned.

## Current components

| Path | Responsibility | Status |
| --- | --- | --- |
| `src/oef/cli/main.py` | Typer CLI entry point (`version`, `info`, `doctor`, `config`) | Implemented |
| `src/oef/config.py` | Typed layered configuration (`oef.toml`, `OEF_*` env, CLI overrides) | Implemented |
| `src/oef/diagnostics.py` | Environment health checks used by `oef doctor` | Implemented |
| `src/oef/logging.py` | Structured JSON logging for the `oef` logger hierarchy | Implemented |
| `src/oef/agents/` | Agent implementations | Planned |
| `src/oef/pipelines/` | Workflow/pipeline orchestration | Planned |
| `src/oef/providers/` | Model/provider integrations | Planned |
| `src/oef/templates/` | Project and prompt templates | Planned |

## Design principles

- Keep CLI commands thin; place logic in importable modules under `src/oef`.
- Return structured results from diagnostics so they are easy to test.
- Centralize the package version in `oef.__version__`.
- Keep runtime dependencies minimal; add packages only when used.
