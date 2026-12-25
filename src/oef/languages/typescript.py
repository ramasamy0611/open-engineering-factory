"""TypeScript language adapter."""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path

from oef.capabilities import (
    CapabilityResult,
    CommandRunner,
    result_from_outcome,
    run_command,
)

DEPENDENCY_SECTIONS = ("dependencies", "devDependencies", "peerDependencies")


def _declares_typescript(package_json: Path) -> bool:
    try:
        data = json.loads(package_json.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    if not isinstance(data, dict):
        return False
    for section in DEPENDENCY_SECTIONS:
        dependencies = data.get(section)
        if isinstance(dependencies, dict) and "typescript" in dependencies:
            return True
    return False


@dataclass(frozen=True)
class TypeScriptAdapter:
    """Detect TypeScript projects from tsconfig or package.json metadata."""

    name: str = "typescript"
    language: str = "TypeScript"
    markers: tuple[str, ...] = ("tsconfig.json", "package.json")

    def match(self, project_dir: Path) -> tuple[str, ...]:
        """Return markers that identify a TypeScript project."""
        matches: list[str] = []
        if (project_dir / "tsconfig.json").is_file():
            matches.append("tsconfig.json")
        package_json = project_dir / "package.json"
        if package_json.is_file() and _declares_typescript(package_json):
            matches.append("package.json")
        return tuple(matches)

    def run_quality_checks(
        self,
        project_dir: Path,
        *,
        runner: CommandRunner = run_command,
    ) -> list[CapabilityResult]:
        """Run TypeScript typecheck, lint, tests, coverage, and security capabilities."""
        results: list[CapabilityResult] = []
        if shutil.which("npm") is None:
            results.append(
                CapabilityResult("typecheck", "skipped", "npm is not installed")
            )
            return results
        if not (project_dir / "package.json").exists():
            results.append(
                CapabilityResult("typecheck", "skipped", "no package.json found")
            )
            return results
        if shutil.which("npx"):
            results.append(
                _run("typecheck", ("npx", "tsc", "--noEmit"), project_dir, runner)
            )
            results.append(_run("lint", ("npx", "eslint", "."), project_dir, runner))
        else:
            results.append(
                CapabilityResult("typecheck", "skipped", "npx is not available")
            )
            results.append(CapabilityResult("lint", "skipped", "npx is not available"))
        results.append(
            _run(
                "tests", ("npm", "test", "--", "--watchAll=false"), project_dir, runner
            )
        )
        results.append(
            _run(
                "coverage",
                ("npm", "run", "coverage", "--", "--watchAll=false"),
                project_dir,
                runner,
            )
        )
        results.append(_run("audit", ("npm", "audit"), project_dir, runner))
        return results


def _run(
    name: str,
    command: tuple[str, ...],
    project_dir: Path,
    runner: CommandRunner,
) -> CapabilityResult:
    outcome = runner(command, project_dir)
    return result_from_outcome(name, command, outcome)


TYPESCRIPT_ADAPTER = TypeScriptAdapter()


def run_typescript_quality_checks(
    project_dir: Path,
    *,
    runner: CommandRunner = run_command,
) -> list[CapabilityResult]:
    return TYPESCRIPT_ADAPTER.run_quality_checks(project_dir, runner=runner)
