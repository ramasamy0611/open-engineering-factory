"""Project templates: scaffold new projects with best practices."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


class TemplateError(Exception):
    """Raised when a template operation fails."""


@dataclass(frozen=True)
class ProjectTemplate:
    """A template for scaffolding a new project."""

    name: str
    description: str
    language: str
    files: dict[str, str] = field(default_factory=dict)
    metadata: dict[str, str] = field(default_factory=dict)


class TemplateRegistry:
    """Holds registered project templates and resolves them by name."""

    def __init__(self) -> None:
        self._templates: dict[str, ProjectTemplate] = {}

    def register(self, template: ProjectTemplate) -> None:
        """Register a template under its name."""
        self._templates[template.name] = template

    def get(self, name: str) -> ProjectTemplate:
        """Return the registered template for ``name``."""
        try:
            return self._templates[name]
        except KeyError as exc:
            raise TemplateError(f"Unknown template: {name}") from exc

    def list(self) -> list[str]:
        """Return the names of all registered templates."""
        return sorted(self._templates)

    def render(
        self, name: str, *, variables: dict[str, Any] | None = None
    ) -> dict[str, str]:
        """Render a template's files with variable substitution."""
        template = self.get(name)
        variables = variables or {}
        rendered: dict[str, str] = {}
        for path, content in template.files.items():
            rendered[path] = content.format(**variables)
        return rendered
