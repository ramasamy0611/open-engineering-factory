# Architecture Overview

Open Engineering Factory (`oef`) is a Python CLI platform for AI-assisted
software engineering workflows.

## How it works today

`oef` is a thin Typer CLI on top of small, testable modules. Implemented
modules cover layered configuration, structured JSON logging,
environment/configuration diagnostics, and multi-language project detection
(`oef config`, `oef doctor`, `oef detect`).

```mermaid
flowchart TD
    Dev([Developer]) -->|"uv run oef ..."| CLI["oef CLI<br/>(Typer)"]

    CLI --> Version["oef version"]
    CLI --> Info["oef info"]
    CLI --> Doctor["oef doctor"]
    CLI --> Config["oef config"]
    CLI --> Detect["oef detect"]

    Config --> Settings["config.py<br/>oef.toml · OEF_* env · CLI flags"]
    Doctor --> Diag["diagnostics.py<br/>environment checks"]
    Detect --> Languages["languages/<br/>adapter registry · Python · Java · TypeScript"]
    Diag --> Checks{"Checks"}
    Checks --> Py["Python 3.13+"]
    Checks --> Venv["Virtual environment"]
    Checks --> Pkg["pydantic · typer"]
    Checks --> Cfg["Configuration (oef.toml / env)"]
    Checks --> Uv["uv on PATH"]
    Checks --> Git["Git on PATH"]

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef core fill:#dbeafe,stroke:#2563eb,color:#1e3a8a;
    class CLI,Version,Info,Doctor,Config,Detect,Settings,Languages,Diag,Checks,Py,Venv,Pkg,Cfg,Uv,Git done;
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

## Developer flow: `oef detect`

What happens step by step from a developer running `uv run oef detect [PATH]`:

```mermaid
flowchart TD
    Dev([Developer]) -->|"oef detect [PATH] [--json]"| CLI["Typer CLI: detect()"]
    CLI --> Root["1. Resolve target directory<br/>(default: current directory)"]
    Root --> Registry["2. detect_languages(root)<br/>registry.py"]
    Registry --> Adapters["3. For each adapter:<br/>Python · Java · TypeScript"]
    Adapters --> Match{"Root marker files match?"}
    Match -->|yes| Result["4. DetectedProject:<br/>adapter · language · root · markers"]
    Match -->|no| Skip["Adapter skipped"]
    Result --> Output["5. Text lines or --json array"]
    Skip --> Output
    Root -->|not a directory| Error["Error to stderr + exit 2"]

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef err fill:#fee2e2,stroke:#dc2626,color:#7f1d1d;
    class Dev,CLI,Root,Registry,Adapters,Match,Result,Skip,Output done;
    class Error err;
```

## Developer flow: local quality gate

What happens step by step from a developer running `./scripts/check.sh`:

```mermaid
flowchart TD
    Dev([Developer]) -->|"./scripts/check.sh"| Script["scripts/check.sh<br/>set -euo pipefail"]
    Script --> Ruff["1. ruff check .<br/>lint and style"]
    Ruff --> Bandit["2. bandit -r src<br/>Python static security scan"]
    Bandit --> Tests["3. pytest --cov=oef<br/>tests + 90% branch coverage gate"]
    Tests --> Audit["4. pip-audit --skip-editable<br/>dependency vulnerability scan"]
    Audit --> Done["All pass → exit 0"]

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d;
    class Dev,Script,Ruff,Bandit,Tests,Audit,Done done;
```

`set -e` stops the script at the first failing step, so a broken lint,
security finding, failed test, low coverage, or vulnerable dependency blocks
the quality gate with a non-zero exit code.

## CI pipeline (GitHub Actions)

`.github/workflows/ci.yml` runs on pushes to `main` and on pull requests. It
reuses `./scripts/check.sh` so local and CI quality gates stay identical.

```mermaid
flowchart TD
    Trigger([Push to main / pull request]) --> WF["GitHub Actions: CI workflow"]
    WF --> Runner["ubuntu-latest · timeout 15 min · contents: read"]
    Runner --> Checkout["1. checkout repository (pinned SHA)"]
    Checkout --> Uv["2. setup-uv (pinned SHA) + cache<br/>Python 3.13"]
    Uv --> Sync["3. uv sync --locked"]
    Sync --> Gate["4. ./scripts/check.sh<br/>Ruff → Bandit → tests/coverage → pip-audit"]
    Gate --> Pass["All pass → green check"]
    Gate --> Fail["Any failure → red check, blocks merge"]

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef fail fill:#fee2e2,stroke:#dc2626,color:#7f1d1d;
    class Trigger,WF,Runner,Checkout,Uv,Sync,Gate,Pass done;
    class Fail fail;
```

## Language adapters

OEF validates applications written in any major language through language
adapters. The adapter contract, registry, and project detection are implemented
for Python, Java, and TypeScript (`oef detect`). Capability execution — lint,
tests, coverage, security, build — is the next layer, starting with Python.

```mermaid
flowchart TD
    Dev([Developer]) -->|"oef detect"| Detect["Project detection (implemented)<br/>pyproject.toml · pom.xml/build.gradle · tsconfig.json/package.json"]
    Detect --> Py["Python adapter (first)<br/>✅ detection · next: Ruff · pytest + coverage · Bandit · pip-audit"]
    Detect --> Java["Java adapter<br/>✅ detection · next: Checkstyle/PMD · JUnit + JaCoCo · SpotBugs · dependency audit"]
    Detect --> TS["TypeScript adapter<br/>✅ detection · next: ESLint · Vitest/Jest + coverage · npm/pnpm audit"]
    Py -.-> Cap["Common capability interface (planned)<br/>diagnostics · lint · tests · coverage · security · build"]
    Java -.-> Cap
    TS -.-> Cap
    Cap --> Pipelines["Pipelines / AI agents (planned)"]

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef planned fill:#f1f5f9,stroke:#64748b,color:#334155,stroke-dasharray: 4 3;
    class Dev,Detect,Py,Java,TS done;
    class Cap,Pipelines planned;
```

| Capability | Python | Java (capabilities planned) | TypeScript (capabilities planned) |
| --- | --- | --- | --- |
| Project detection | `pyproject.toml`, `requirements*.txt`, `setup.py`, `setup.cfg`, `Pipfile` | `pom.xml`, `build.gradle(.kts)`, `settings.gradle(.kts)` | `tsconfig.json` or `package.json` (`typescript` dependency) |
| Environment diagnostics | `oef doctor` (current Python checks) | JDK, Maven/Gradle checks | Node, package manager checks |
| Lint | Ruff | Checkstyle/PMD | ESLint |
| Tests + coverage | pytest + pytest-cov (90% branch gate) | JUnit + JaCoCo | Vitest/Jest + coverage |
| Security scan | Bandit + pip-audit (implemented) | SpotBugs/PMD + OWASP Dependency-Check or Trivy | ESLint security rules + npm/pnpm audit |
| Build | hatchling + uv | Maven/Gradle | `tsc` / bundler |

Adapters should invoke external tools only when available and report a clear
diagnostic when a language toolchain is missing, instead of crashing the whole
run.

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
| `.github/workflows/ci.yml` | CI quality gate on GitHub Actions (calls `scripts/check.sh`) | Implemented |
| `src/oef/languages/` | Language adapters (Python first, Java/TypeScript planned) | Planned |
| `src/oef/agents/` | Agent implementations | Planned |
| `src/oef/pipelines/` | Workflow/pipeline orchestration | Planned |
| `src/oef/providers/` | Model/provider integrations | Planned |
| `src/oef/templates/` | Project and prompt templates | Planned |

## Design principles

- Keep CLI commands thin; place logic in importable modules under `src/oef`.
- Return structured results from diagnostics so they are easy to test.
- Centralize the package version in `oef.__version__`.
- Keep runtime dependencies minimal; add packages only when used.
- Keep quality capabilities language-agnostic behind adapter interfaces, with
  Python first and Java/TypeScript next.
