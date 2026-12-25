"""TypeScript language adapter."""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path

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
        runner=None,
    ) -> list:
        from oef.capabilities import (
            CapabilityResult,
            run_command,
        )

        if runner is None:
            runner = run_command
        results = []
        if shutil.which("npx"):
            results.append(_run("typecheck", ("npx", "tsc", "--noEmit"), project_dir, runner))
            results.append(_run("lint", ("npx", "eslint", "."), project_dir, runner))
            results.append(_run("tests", ("npm", "test"), project_dir, runner))
        else:
            results.append(CapabilityResult("typecheck", "skipped", "npx is not available"))
        return results


def _run(name, command, project_dir, runner):
    from oef.capabilities import result_from_outcome

    outcome = runner(command, project_dir)
    return result_from_outcome(name, command, outcome)


TYPESCRIPT_ADAPTER = TypeScriptAdapter()


def run_typescript_quality_checks(project_dir, *, runner=None):
    from oef.capabilities import run_command

    if runner is None:
        runner = run_command
    return TYPESCRIPT_ADAPTER.run_quality_checks(project_dir, runner=runner)
