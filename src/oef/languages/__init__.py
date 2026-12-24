"""Language detection and language-specific project adapters."""

from __future__ import annotations

from oef.languages.base import DetectedProject, LanguageAdapter, MarkerAdapter
from oef.languages.python import run_python_quality_checks
from oef.languages.registry import ADAPTERS, detect_languages

__all__ = [
    "ADAPTERS",
    "DetectedProject",
    "LanguageAdapter",
    "MarkerAdapter",
    "detect_languages",
    "run_python_quality_checks",
]
