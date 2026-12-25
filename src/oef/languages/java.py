"""Java language adapter and quality capabilities."""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from oef.capabilities import (
    CapabilityResult,
    CommandRunner,
    result_from_outcome,
    run_command,
)


@dataclass(frozen=True)
class JavaAdapter:
    """Detect Java projects and run their quality capabilities."""

    name: str = "java"
    language: str = "Java"
    markers: tuple[str, ...] = (
        "pom.xml",
        "build.gradle",
        "build.gradle.kts",
        "settings.gradle",
        "settings.gradle.kts",
    )

    def match(self, project_dir: Path) -> tuple[str, ...]:
        from oef.languages.base import MarkerAdapter

        return MarkerAdapter(
            name=self.name, language=self.language, markers=self.markers
        ).match(project_dir)

    def run_quality_checks(
        self,
        project_dir: Path,
        *,
        runner: CommandRunner = run_command,
    ) -> list[CapabilityResult]:
        """Run Java build and test capabilities when tooling is available."""
        results: list[CapabilityResult] = []
        if (project_dir / "pom.xml").is_file() and shutil.which("mvn"):
            results.append(_run("build", ("mvn", "-q", "compile"), project_dir, runner))
            results.append(_run("tests", ("mvn", "-q", "test"), project_dir, runner))
        elif shutil.which("gradle") or (project_dir / "gradlew").is_file():
            gradle = "./gradlew" if (project_dir / "gradlew").is_file() else "gradle"
            results.append(_run("build", (gradle, "compileJava"), project_dir, runner))
            results.append(_run("tests", (gradle, "test"), project_dir, runner))
        else:
            results.append(
                CapabilityResult("build", "skipped", "no Java build tool available")
            )
        return results


def _run(
    name: str, command: tuple[str, ...], project_dir: Path, runner: CommandRunner
) -> CapabilityResult:
    outcome = runner(command, project_dir)
    return result_from_outcome(name, command, outcome)


JAVA_ADAPTER = JavaAdapter()


def run_java_quality_checks(
    project_dir: Path,
    *,
    runner: CommandRunner = run_command,
) -> list[CapabilityResult]:
    return JAVA_ADAPTER.run_quality_checks(project_dir, runner=runner)
