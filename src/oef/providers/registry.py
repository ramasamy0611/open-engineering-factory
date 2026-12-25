"""Registry for AI providers."""

from __future__ import annotations

import builtins

from oef.providers.base import CompletionResult, Message, Provider, ProviderError


class ProviderRegistry:
    """Holds registered providers and resolves them by name."""

    def __init__(self) -> None:
        self._providers: dict[str, Provider] = {}

    def register(self, provider: Provider) -> None:
        """Register a provider under its name."""
        self._providers[provider.name] = provider

    def get(self, name: str) -> Provider:
        """Return the registered provider for ``name``."""
        try:
            return self._providers[name]
        except KeyError as exc:
            raise ProviderError(f"Unknown provider: {name}") from exc

    def list(self) -> builtins.list[str]:
        """Return the names of all registered providers."""
        return sorted(self._providers)

    def complete(
        self,
        provider_name: str,
        messages: builtins.list[Message],
        *,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> CompletionResult:
        """Complete using the named provider."""
        return self.get(provider_name).complete(
            messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
        )
