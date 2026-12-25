"""SDLC report generation."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from oef.capabilities import run_command
from oef.languages.java import run_java_quality_checks
from oef.languages.python import run_python_quality_checks
from oef.languages.registry import detect_languages
from oef.languages.typescript import run_typescript_quality_checks
from oef.providers.openai import OpenAIProvider


class ReportError(Exception):
    """Raised when report generation fails."""


@dataclass
class AspectResult:
    """Result of a single SDLC aspect agent."""

    name: str
    status: str  # pass | warn | fail
    score: int  # 0-100
    findings: list[str] = field(default_factory=list)
    details: dict[str, Any] = field(default_factory=dict)


class AspectAgent(Protocol):
    """Protocol for an SDLC aspect agent."""

    name: str

    def run(self, path: Path) -> AspectResult: ...


def _status_from_bool(ok: bool, warn: bool = False) -> str:
    if ok:
        return "pass"
    if warn:
        return "warn"
    return "fail"


class DesignAgent:
    name = "design"

    def run(self, path: Path) -> AspectResult:
        findings: list[str] = []
        detected = detect_languages(path)
        langs = [d.language for d in detected]
        has_readme = (path / "README.md").exists()
        has_docs = (path / "docs").exists()
        score = 100
        if not has_readme:
            findings.append("Missing README.md")
            score -= 30
        if not has_docs:
            findings.append("Missing docs/ directory")
            score -= 20
        if not langs:
            findings.append("No supported language detected")
            score -= 40
        else:
            findings.append(f"Detected languages: {', '.join(langs)}")
        status = "pass" if score >= 70 else ("warn" if score >= 40 else "fail")
        return AspectResult(
            name=self.name,
            status=status,
            score=max(0, score),
            findings=findings,
            details={"languages": langs, "readme": has_readme, "docs": has_docs},
        )


class CodeQualityAgent:
    name = "code_quality"

    def run(self, path: Path) -> AspectResult:
        findings: list[str] = []
        score = 100
        details: dict[str, Any] = {}
        detected = detect_languages(path)
        quality_results = []
        for project in detected:
            if project.adapter == "python":
                quality_results.extend(run_python_quality_checks(project.root))
            elif project.adapter == "java":
                quality_results.extend(run_java_quality_checks(project.root))
            elif project.adapter == "typescript":
                quality_results.extend(run_typescript_quality_checks(project.root))
        if not quality_results:
            findings.append("No supported language detected for quality checks")
            score -= 40
        else:
            failed = [r for r in quality_results if r.status == "failed"]
            skipped = [r for r in quality_results if r.status == "skipped"]
            for result in quality_results:
                label = result.status.upper()
                findings.append(f"[{label}] {result.name}: {result.detail}")
            if failed:
                score -= 30 * len(failed)
            if skipped:
                score -= 10 * len(skipped)
            details["commands"] = [
                {
                    "name": r.name,
                    "returncode": 0
                    if r.status == "passed"
                    else (1 if r.status == "failed" else -1),
                    "stdout": r.detail,
                    "stderr": "",
                }
                for r in quality_results
            ]
        status = "pass" if score >= 70 else ("warn" if score >= 40 else "fail")
        return AspectResult(
            name=self.name,
            status=status,
            score=max(0, score),
            findings=findings,
            details=details,
        )


class SecurityAgent:
    name = "security"

    def run(self, path: Path) -> AspectResult:
        findings: list[str] = []
        score = 100
        details: dict[str, Any] = {}
        bandit = (
            run_command(("bandit", "-r", str(path / "src")), cwd=path)
            if (path / "src").exists()
            else None
        )
        if bandit is not None and bandit.returncode != 0:
            findings.append("Bandit security findings")
            score -= 25
        else:
            findings.append("Bandit: clean or not applicable")
        audit = run_command(("pip-audit", "--skip-editable"), cwd=path)
        if audit.returncode != 0:
            findings.append("pip-audit vulnerabilities found")
            score -= 25
        else:
            findings.append("pip-audit: clean")
        cmds = []
        if bandit is not None:
            cmds.append(
                {
                    "name": "bandit",
                    "returncode": bandit.returncode,
                    "stdout": bandit.stdout,
                    "stderr": bandit.stderr,
                }
            )
        cmds.append(
            {
                "name": "pip-audit",
                "returncode": audit.returncode,
                "stdout": audit.stdout,
                "stderr": audit.stderr,
            }
        )
        details["commands"] = cmds
        status = "pass" if score >= 70 else ("warn" if score >= 40 else "fail")
        return AspectResult(
            name=self.name,
            status=status,
            score=max(0, score),
            findings=findings,
            details=details,
        )


class TestsAgent:
    name = "tests"

    def run(self, path: Path) -> AspectResult:
        findings: list[str] = []
        score = 100
        has_tests = (path / "tests").exists()
        if not has_tests:
            findings.append("No tests/ directory")
            score -= 50
        else:
            findings.append("tests/ directory present")
        status = "pass" if score >= 70 else ("warn" if score >= 40 else "fail")
        return AspectResult(
            name=self.name, status=status, score=max(0, score), findings=findings
        )


class DeployReadinessAgent:
    name = "deploy_readiness"

    def run(self, path: Path) -> AspectResult:
        findings: list[str] = []
        score = 100
        if not (path / "Dockerfile").exists():
            findings.append("No Dockerfile")
            score -= 20
        else:
            findings.append("Dockerfile present")
        if not (path / ".github" / "workflows").exists():
            findings.append("No CI workflows")
            score -= 20
        else:
            findings.append("CI workflows present")
        if (
            not (path / "pyproject.toml").exists()
            and not (path / "package.json").exists()
        ):
            findings.append("No lock/manifest for reproducible builds")
            score -= 20
        status = "pass" if score >= 70 else ("warn" if score >= 40 else "fail")
        return AspectResult(
            name=self.name, status=status, score=max(0, score), findings=findings
        )


class SupportAgent:
    name = "support"

    def run(self, path: Path) -> AspectResult:
        findings: list[str] = []
        score = 100
        if not (path / "LICENSE").exists() and not (path / "LICENSE.md").exists():
            findings.append("No LICENSE file")
            score -= 15
        else:
            findings.append("LICENSE present")
        if not (path / "CONTRIBUTING.md").exists():
            findings.append("No CONTRIBUTING.md")
            score -= 10
        status = "pass" if score >= 70 else ("warn" if score >= 40 else "fail")
        return AspectResult(
            name=self.name, status=status, score=max(0, score), findings=findings
        )


ASPECT_AGENTS: list[AspectAgent] = [
    DesignAgent(),
    CodeQualityAgent(),
    SecurityAgent(),
    TestsAgent(),
    DeployReadinessAgent(),
    SupportAgent(),
]


@dataclass
class SDLCReport:
    """Consolidated SDLC report."""

    path: str
    aspects: list[AspectResult] = field(default_factory=list)

    @property
    def overall_status(self) -> str:
        statuses = [a.status for a in self.aspects]
        if "fail" in statuses:
            return "fail"
        if "warn" in statuses:
            return "warn"
        return "pass"

    @property
    def overall_score(self) -> int:
        if not self.aspects:
            return 0
        return sum(a.score for a in self.aspects) // len(self.aspects)

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "overall_status": self.overall_status,
            "overall_score": self.overall_score,
            "aspects": [
                {
                    "name": a.name,
                    "status": a.status,
                    "score": a.score,
                    "findings": a.findings,
                    "details": a.details,
                }
                for a in self.aspects
            ],
        }

    def ai_summary(self) -> str:
        """Generate an AI narrative summary if a provider key is available."""
        import os

        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            return "AI summary unavailable (no OPENAI_API_KEY)."
        try:
            from oef.providers.base import Message

            provider = OpenAIProvider(api_key=key)
            prompt = "Summarize this SDLC report in 3 sentences: " + str(self.to_dict())
            res = provider.complete([Message(role="user", content=prompt)])
            return res.text if hasattr(res, "text") else str(res)
        except Exception as exc:  # noqa: BLE001
            return f"AI summary failed: {exc}"

    def to_markdown(self) -> str:
        lines = [f"# SDLC Report: {self.path}", ""]
        lines.append(
            f"**Overall:** {self.overall_status.upper()} (score {self.overall_score}/100)"
        )
        lines.append("")
        for a in self.aspects:
            lines.append(f"## {a.name.replace('_', ' ').title()}")
            lines.append(f"Status: {a.status.upper()} | Score: {a.score}/100")
            for f in a.findings:
                lines.append(f"- {f}")
            lines.append("")
        return "\n".join(lines)


class ReportRunner:
    """Runs aspect agents and produces an SDLC report."""

    def __init__(self, agents: list[AspectAgent] | None = None) -> None:
        self.agents = agents if agents is not None else ASPECT_AGENTS

    def run(self, path: Path) -> SDLCReport:
        path = Path(path).resolve()
        if not path.is_dir():
            raise ReportError(f"Project directory not found: {path}")
        report = SDLCReport(path=str(path))
        for agent in self.agents:
            report.aspects.append(agent.run(path))
        return report

    def to_json(self, report: SDLCReport) -> str:
        return json.dumps(report.to_dict(), indent=2)
