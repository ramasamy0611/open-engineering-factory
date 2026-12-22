# Architecture Overview

Open Engineering Factory (`oef`) is a Python CLI platform for AI-assisted
software engineering workflows.

## Current components

| Path | Responsibility |
| --- | --- |
| `src/oef/cli/main.py` | Typer CLI entry point (`version`, `info`, `doctor`) |
| `src/oef/diagnostics.py` | Environment health checks used by `oef doctor` |
| `src/oef/agents/` | Agent implementations (planned) |
| `src/oef/pipelines/` | Workflow/pipeline orchestration (planned) |
| `src/oef/providers/` | Model/provider integrations (planned) |
| `src/oef/templates/` | Project and prompt templates (planned) |

## Design principles

- Keep CLI commands thin; place logic in importable modules under `src/oef`.
- Return structured results from diagnostics so they are easy to test.
- Centralize the package version in `oef.__version__`.
- Keep runtime dependencies minimal; add packages only when used.
