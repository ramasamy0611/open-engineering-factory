"""Prompt templates: reusable engineering prompts for agents."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from oef.templates.project import TemplateError


@dataclass(frozen=True)
class PromptTemplate:
    """A reusable prompt template for engineering tasks."""

    name: str
    description: str
    template: str
    variables: list[str] = field(default_factory=list)

    def render(self, **kwargs: Any) -> str:
        """Render the template with the given variables."""
        missing = [v for v in self.variables if v not in kwargs]
        if missing:
            raise TemplateError(f"Missing variables: {', '.join(missing)}")
        return self.template.format(**kwargs)


class PromptRegistry:
    """Holds registered prompt templates and resolves them by name."""

    def __init__(self) -> None:
        self._prompts: dict[str, PromptTemplate] = {}

    def register(self, prompt: PromptTemplate) -> None:
        """Register a prompt template under its name."""
        self._prompts[prompt.name] = prompt

    def get(self, name: str) -> PromptTemplate:
        """Return the registered prompt for ``name``."""
        try:
            return self._prompts[name]
        except KeyError as exc:
            raise TemplateError(f"Unknown prompt: {name}") from exc

    def list(self) -> list[str]:
        """Return the names of all registered prompts."""
        return sorted(self._prompts)
