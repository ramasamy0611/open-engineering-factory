"""Anthropic Messages provider."""

from __future__ import annotations

from typing import Any

from oef.providers.base import CompletionResult, Message, Provider, ProviderError
from oef.providers.http import HttpClient


class AnthropicProvider(Provider):
    """Anthropic Messages API provider."""

    name = "anthropic"
    base_url = "https://api.anthropic.com/v1"
    api_version = "2023-06-01"

    def __init__(
        self,
        *,
        api_key: str,
        model: str = "claude-3-haiku-20240307",
        http: HttpClient | None = None,
    ) -> None:
        self.api_key = api_key
        self.model = model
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
        system_messages = [m.content for m in messages if m.role == "system"]
        chat_messages = [
            {"role": m.role, "content": m.content}
            for m in messages
            if m.role != "system"
        ]
        payload: dict[str, Any] = {
            "model": model,
            "max_tokens": max_tokens or 1024,
            "messages": chat_messages,
        }
        if system_messages:
            payload["system"] = "\n".join(system_messages)
        if temperature is not None:
            payload["temperature"] = temperature
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": self.api_version,
            "Content-Type": "application/json",
        }
        status, body = self._http.request(
            "POST",
            f"{self.base_url}/messages",
            headers=headers,
            json=payload,
        )
        if status >= 400:
            raise ProviderError(f"Anthropic API error ({status}): {body}")
        try:
            text = "".join(
                block.get("text", "")
                for block in body.get("content", [])
                if block.get("type") == "text"
            )
        except (TypeError, AttributeError) as exc:
            raise ProviderError(f"Unexpected Anthropic response: {body}") from exc
        usage = body.get("usage") or {}
        return CompletionResult(
            text=text,
            model=model,
            provider=self.name,
            usage={str(k): int(v) for k, v in usage.items()},
        )

    def list_models(self) -> list[str]:
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": self.api_version,
        }
        status, body = self._http.request(
            "GET",
            f"{self.base_url}/models",
            headers=headers,
        )
        if status >= 400:
            raise ProviderError(f"Anthropic API error ({status}): {body}")
        try:
            return [item["id"] for item in body.get("data", [])]
        except (TypeError, KeyError) as exc:
            raise ProviderError(
                f"Unexpected Anthropic models response: {body}"
            ) from exc
