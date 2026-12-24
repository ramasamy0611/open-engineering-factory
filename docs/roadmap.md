# Roadmap

## Milestone 1 — Foundation ✅ Complete (v0.1.0)

- Python CLI foundation (Typer)
- Environment diagnostics (`oef doctor`)
- `version` and `info` commands
- Unit and integration tests
- Ruff code-quality checks
- Build configuration and dependency locking (`uv`)
- Architecture, development, and operations documentation

## Milestone 2 — Engineering Quality Foundation 🚧 Next

Goal: make OEF capable of reliably validating software projects — both itself
and external Python (and other) projects — before introducing AI agents.

| Step | Capability | Status |
| --- | --- | --- |
| 2.1 | Structured logging | ✅ Complete |
| 2.2 | Configuration management | ✅ Complete |
| 2.3 | Better diagnostics and health checks | ✅ Complete |
| 2.4 | Test coverage reporting | ✅ Complete |
| 2.5 | Security scanning integration | Planned |
| 2.6 | CI pipeline using GitHub Actions | Planned |

### Guiding principle

OEF should eventually be able to validate not only itself, but also external
Python and other software projects. Each capability is built incrementally,
tested, and committed independently.

## Later milestones

- Agent implementations (`src/oef/agents/`)
- Workflow/pipeline orchestration (`src/oef/pipelines/`)
- Model/provider integrations (`src/oef/providers/`)
- Project and prompt templates (`src/oef/templates/`)

See [Architecture overview](architecture/overview.md) for the planned flow.
