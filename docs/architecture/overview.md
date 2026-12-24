# Architecture Overview

Open Engineering Factory (`oef`) is a Python CLI platform for AI-assisted
software engineering workflows.

## How it works today

`oef` is a thin Typer CLI on top of small, testable modules. Implemented
modules cover layered configuration, structured JSON logging, and
environment/configuration diagnostics (`oef config`, `oef doctor`).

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
    Checks --> Cfg["Configuration (oef.toml / env)"]
    Checks --> Uv["uv on PATH"]
    Checks --> Git["Git on PATH"]

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef core fill:#dbeafe,stroke:#2563eb,color:#1e3a8a;
    class CLI,Version,Info,Doctor,Config,Settings,Diag,Checks,Py,Venv,Pkg,Cfg,Uv,Git done;
```

## Developer flow: `oef doctor`

What happens step by step from a developer running `uv run oef doctor`:

```mermaid
flowchart TD
    Dev([Developer]) -->|"uv run oef doctor"| Term["Terminal / Typer CLI"]
    Term --> Callback["1. Global callback main()<br/>parse --config / --log-level"]
    Callback --> Load["2. load_settings()<br/>defaults → oef.toml → OEF_* env → CLI flags"]
    Load -->|invalid| Err["Configuration error<br/>exit code 2"]
    Load -->|valid| Log["3. configure_logging(level)<br/>ctx.obj = settings"]
    Log --> Doctor["4. doctor() → run_diagnostics()"]
    Doctor --> Checks["5. Each check returns CheckResult:<br/>Python · venv · pydantic/typer<br/>Configuration · uv · Git"]
    Checks --> Out["6. Print [PASS]/[WARN] + Passed: 7/7"]

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d;
    class Dev,Term,Callback,Load,Log,Doctor,Checks,Out done;
    classDef err fill:#fee2e2,stroke:#dc2626,color:#7f1d1d;
    class Err err;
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
| `src/oef/diagnostics.py` | Environment and configuration health checks used by `oef doctor` | Implemented |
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
