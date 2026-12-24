"""Python language adapter."""

from __future__ import annotations

from oef.languages.base import MarkerAdapter

PYTHON_ADAPTER = MarkerAdapter(
    name="python",
    language="Python",
    markers=(
        "pyproject.toml",
        "requirements.txt",
        "requirements-dev.txt",
        "setup.py",
        "setup.cfg",
        "Pipfile",
    ),
)
