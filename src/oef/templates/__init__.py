"""Project and prompt templates for OEF."""

from __future__ import annotations

from oef.templates.project import ProjectTemplate, TemplateRegistry
from oef.templates.prompt import PromptRegistry, PromptTemplate

__all__ = [
    "ProjectTemplate",
    "PromptRegistry",
    "PromptTemplate",
    "TemplateRegistry",
]
