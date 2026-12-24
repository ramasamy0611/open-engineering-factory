"""Ollama local provider."""

from __future__ import annotations

from typing import Any

from oef.providers.base import CompletionResult, Message, Provider, ProviderError
from oef.providers.http import HttpClient


class OllamaProvider(Provider):
    """Ollama local chat provider."""

    name = "ollama"
    base_url = "http://localhost:11434"

    def __init__(
        self,
        *,
        model: str = "llama3.2",
        base_url: str = "http://localhost:11434",
        http: HttpClient | None = None,
    ) -> None:
        self.model = model
        self.base_url = base_url
        self._http = http or HttpClient()

    def complete(
        self,
        messages: list[Message],
        *,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> CompletionResult:
        model = model or self.model
        payload: dict[str, Any] = {
            "model": model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "stream": False,
        }
        options: dict[str, Any] = {}
        if temperature is not None:
            options["temperature"] = temperature
        if max_tokens is not None:
            options["num_predict"] = max_tokens
        if options:
            payload["options"] = options
        status, body = self._http.request(
            "POST",
            f"{self.base_url}/api/chat",
            json=payload,
        )
        if status >= 400:
            raise ProviderError(f"Ollama API error ({status}): {body}")
        try:
            text = body["message"]["content"]
        except (KeyError, TypeError) as exc:
            raise ProviderError(f"Unexpected Ollama response: {body}") from exc
        return CompletionResult(
            text=text,
            model=model,
            provider=self.name,
            usage={},
        )

    def list_models(self) -> list[str]:
        status, body = self._http.request("GET", f"{self.base_url}/api/tags")
        if status >= 400:
            raise ProviderError(f"Ollama API error ({status}): {body}")
        try:
            return [item["name"] for item in body.get("models", [])]
        except (TypeError, KeyError) as exc:
            raise ProviderError(f"Unexpected Ollama tags response: {body}") from exc
