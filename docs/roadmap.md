# Roadmap

## Milestone 1 — Foundation ✅ Complete (v0.1.0)

- Python CLI foundation (Typer)
- Environment diagnostics (`oef doctor`)
- `version` and `info` commands
- Unit and integration tests
- Ruff code-quality checks
- Build configuration and dependency locking (`uv`)
- Architecture, development, and operations documentation

## Milestone 2 — Engineering Quality Foundation ✅ Complete

Goal: make OEF capable of reliably validating software projects — both itself
and external Python (and other) projects — before introducing AI agents.

| Step | Capability | Status |
| --- | --- | --- |
| 2.1 | Structured logging | ✅ Complete |
| 2.2 | Configuration management | ✅ Complete |
| 2.3 | Better diagnostics and health checks | ✅ Complete |
| 2.4 | Test coverage reporting | ✅ Complete |
| 2.5 | Security scanning integration | ✅ Complete |
| 2.6 | CI pipeline using GitHub Actions | ✅ Complete |

## Milestone 3 — Multi-Language Project Support 🚧 In Progress

Goal: validate applications across major languages through a shared adapter
interface, starting with Python, Java, and TypeScript.

| Step | Capability | Status |
| --- | --- | --- |
| 3.1 | Language detection & adapter foundation (Python, Java, TypeScript) | ✅ Complete |
| 3.2 | Python quality capabilities (lint, tests, coverage, security) | ✅ Complete |
| 3.3 | Java quality capabilities | Planned |
| 3.4 | TypeScript quality capabilities | Planned |
| 3.5 | Unified `oef check` across language adapters | Planned |

## Guiding principle

OEF should eventually be able to validate not only itself, but also external
Python and other software projects. Each capability is built incrementally,
tested, and committed independently.

## Language support roadmap

OEF targets applications written in any major language. A language adapter
implements the same capabilities (diagnostics, lint, tests, coverage, security
scanning, build) for one ecosystem, so pipelines and AI agents stay
language-agnostic.

1. **Python** — first implementation (detection + quality capabilities via `oef check`) ✅
2. **Java** — detection implemented; quality capabilities planned
3. **TypeScript** — detection implemented; quality capabilities planned
4. Additional major ecosystems via the same adapter interface

## Later milestones

- All planned modules implemented ✅
- Templates and pipelines ✅ Complete (`e62461d`)

## AIM development roadmap

| Milestone | Development focus | Status |
|---|---|---|
| 1 | CLI foundation | ✅ Complete |
| 2 | Engineering quality foundation | ✅ Complete |
| 3 | AI provider abstraction | ✅ Complete (`c5daa5c`) |
| 4 | Agent framework | ✅ Complete (`055754d`) |
| 5 | RAG and codebase intelligence | ✅ Complete (`468e30f`) |
| 6 | Multi-agent orchestration | ✅ Complete (`aeb9311`) |
| 7 | Execution infrastructure | ✅ Complete (`fa0a73d`) |
| 8 | Production readiness | ✅ Complete (`838a6c3`) |

See [Architecture overview](architecture/overview.md) for the planned flow.


## Next milestone — SDLC report (planned)

Goal: `oef report [PATH]` runs a workflow of aspect agents (design, code quality, security, tests, deploy readiness, support) over a project and emits per-aspect detailed reports plus one consolidated summary against SDLC standards.

- Workflow orchestration via `src/oef/orchestration/` + `src/oef/pipelines/`.
- Each aspect agent uses existing providers/tools/guardrails.
- Output: Markdown/JSON report with pass/fail per SDLC area.
