"""Registry and detection entry point for language adapters."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from oef.languages.base import DetectedProject, LanguageAdapter
from oef.languages.java import JAVA_ADAPTER
from oef.languages.python import PYTHON_ADAPTER
from oef.languages.typescript import TYPESCRIPT_ADAPTER

ADAPTERS: tuple[LanguageAdapter, ...] = (
    PYTHON_ADAPTER,
    JAVA_ADAPTER,
    TYPESCRIPT_ADAPTER,
)  # type: ignore[assignment]


def detect_languages(
    project_dir: Path | None = None,
    *,
    adapters: Sequence[LanguageAdapter] = ADAPTERS,
) -> list[DetectedProject]:
    """Detect supported languages in ``project_dir``."""
    root = (project_dir or Path.cwd()).resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"Project directory not found: {root}")

    detected: list[DetectedProject] = []
    for adapter in adapters:
        markers = adapter.match(root)
        if markers:
            detected.append(
                DetectedProject(
                    adapter=adapter.name,
                    language=adapter.language,
                    root=root,
                    markers=markers,
                )
            )
    return detected


def adapter_for(name: str) -> LanguageAdapter | None:
    for adapter in ADAPTERS:
        if adapter.name == name:
            return adapter
    return None
