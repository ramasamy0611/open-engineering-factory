"""Core types for language-specific project adapters."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


class LanguageAdapter(Protocol):
    """Interface implemented by language-specific project adapters."""

    name: str
    language: str
    markers: tuple[str, ...]

    def match(self, project_dir: Path) -> tuple[str, ...]:
        """Return marker files present in ``project_dir`` for this adapter."""
        ...


@dataclass(frozen=True)
class MarkerAdapter:
    """Default adapter that matches a language by marker files at the root."""

    name: str
    language: str
    markers: tuple[str, ...]

    def match(self, project_dir: Path) -> tuple[str, ...]:
        """Return the configured markers that exist as files in the root."""
        return tuple(
            marker for marker in self.markers if (project_dir / marker).is_file()
        )


@dataclass(frozen=True)
class DetectedProject:
    """A language matched in a project directory."""

    adapter: str
    language: str
    root: Path
    markers: tuple[str, ...]
