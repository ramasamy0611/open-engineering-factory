"""Common interface and data types for LLM providers."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class Message:
    """A single message in a conversation."""

    role: str
    content: str


@dataclass(frozen=True)
class CompletionResult:
    """Result of a provider completion call."""

    text: str
    model: str
    provider: str
    usage: dict[str, int] = field(default_factory=dict)


@runtime_checkable
class Provider(Protocol):
    """Interface implemented by LLM providers."""

    name: str

    def complete(
        self,
        messages: list[Message],
        *,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> CompletionResult:
        """Generate a completion for the given messages."""
        ...

    def list_models(self) -> list[str]:
        """Return the models available from this provider."""
        ...


class ProviderError(Exception):
    """Raised when a provider operation fails."""
