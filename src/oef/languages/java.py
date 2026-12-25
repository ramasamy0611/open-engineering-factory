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
        """Run Java build, test, lint, coverage, and security capabilities."""
        results: list[CapabilityResult] = []
        if not (project_dir / "pom.xml").is_file():
            if not (shutil.which("gradle") or (project_dir / "gradlew").is_file()):
                results.append(
                    CapabilityResult("build", "skipped", "no Java build tool available")
                )
                return results
            gradle = "./gradlew" if (project_dir / "gradlew").is_file() else "gradle"
            results.append(_run("build", (gradle, "compileJava"), project_dir, runner))
            results.append(_run("tests", (gradle, "test"), project_dir, runner))
            return results
        if shutil.which("mvn") is None:
            results.append(CapabilityResult("build", "skipped", "mvn is not installed"))
            return results
        results.append(_run("build", ("mvn", "-q", "compile"), project_dir, runner))
        results.append(_run("tests", ("mvn", "-q", "test"), project_dir, runner))
        results.append(
            _run("lint", ("mvn", "-q", "checkstyle:check"), project_dir, runner)
        )
        results.append(
            _run("coverage", ("mvn", "-q", "jacoco:report"), project_dir, runner)
        )
        results.append(
            _run("security", ("mvn", "-q", "spotbugs:check"), project_dir, runner)
        )
        results.append(
            _run("audit", ("mvn", "-q", "dependency:analyze"), project_dir, runner)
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
