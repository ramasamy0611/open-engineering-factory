# Vision & Value

## What OEF is

Open Engineering Factory (`oef`) is an open-source, AI-powered software
engineering platform. It packages engineering best practices into a single
CLI so teams can check project health, enforce quality standards, and — on
the roadmap — orchestrate AI agents, reusable workflows, and model providers
without leaving their own environment.

## Vision

Make high-quality software engineering repeatable and accessible to every
team, using open, vendor-neutral tooling that augments engineers while
preserving their standards.

## Who it is for

- Engineering teams adopting AI coding tools that need guardrails.
- Platform teams standardizing quality across many repositories.
- Companies that need transparent, self-hostable automation.

## Benefits for companies

| Benefit | What it means |
| --- | --- |
| Consistent quality gates | One diagnostics and validation layer applied the same way across teams and projects. |
| Faster onboarding | Templates and pipelines encode best practices so new engineers and new repos start productive sooner. |
| Safer AI adoption | Quality, coverage, and security checks are built first, before agents are trusted to change code. |
| Vendor flexibility | Provider abstractions keep model choices open instead of locking workflows to one AI vendor. |
| Lower total cost | Open source, minimal runtime dependencies, and incremental adoption starting from one CLI command. |
| Transparency and auditability | Local execution, structured JSON logs, and an open roadmap teams can inspect and extend. |

## Where we are today

`oef` v0.1.0 provides the CLI foundation (`version`, `info`, `doctor`,
`detect`, `check`, `config`), structured JSON logging, and the completed
Milestone 2 engineering quality foundation (configuration, diagnostics,
coverage, security scanning, and CI). AIM Milestone 3 adds AI provider
abstraction: OpenAI, Anthropic, Gemini, and Ollama providers with a shared
`Provider` protocol and `ProviderRegistry`. AIM Milestone 4 adds an agent
framework: agent base class, tool system, memory, planning, and execution
loops with retry. AIM Milestone 5 adds RAG and codebase intelligence:
document chunking, in-memory vector store with cosine similarity, and a
retrieval pipeline. AIM Milestone 6 adds multi-agent orchestration:
workflows, shared state, coordination, and execution loops with retry.
AIM Milestone 7 adds execution infrastructure: local and Docker sandboxes
for isolated command execution with timeout and resource management.
AIM Milestone 8 adds production readiness: observability (metrics, tracing),
Docker container image, and CD pipeline for AWS deployment.
Guardrails add permission tiers (READ/MODIFY/EXECUTE/DEPLOY), human-in-the-loop
approval gates, and execution audit trail.
Templates and pipelines add project scaffolding, prompt templates, and
composable multi-step workflow orchestration.
Milestone 3 (repo) adds multi-language project support through adapters:
`oef detect` recognizes Python, Java, and TypeScript projects, and `oef check`
runs Python quality capabilities, with Java and TypeScript quality adapters
rolling out next.

See the [roadmap](roadmap.md) for the step-by-step sequence and the
[architecture overview](architecture/overview.md) for how the pieces fit
together.


## Next milestone — SDLC report (planned)

`oef report [PATH]`: workflow of aspect agents producing detailed + consolidated SDLC reports.
