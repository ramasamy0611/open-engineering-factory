"""Language detection and language-specific project adapters."""

from __future__ import annotations

from oef.languages.base import DetectedProject, LanguageAdapter, MarkerAdapter
from oef.languages.java import run_java_quality_checks
from oef.languages.python import run_python_quality_checks
from oef.languages.registry import ADAPTERS, detect_languages
from oef.languages.typescript import run_typescript_quality_checks

__all__ = [
    "ADAPTERS",
    "DetectedProject",
    "LanguageAdapter",
    "MarkerAdapter",
    "detect_languages",
    "run_java_quality_checks",
    "run_python_quality_checks",
    "run_typescript_quality_checks",
]
