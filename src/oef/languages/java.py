"""Java language adapter."""

from __future__ import annotations

from oef.languages.base import MarkerAdapter

JAVA_ADAPTER = MarkerAdapter(
    name="java",
    language="Java",
    markers=(
        "pom.xml",
        "build.gradle",
        "build.gradle.kts",
        "settings.gradle",
        "settings.gradle.kts",
    ),
)
