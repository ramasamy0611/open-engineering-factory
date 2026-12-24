"""OpenAI Chat Completions provider."""

from __future__ import annotations

from typing import Any

from oef.providers.base import CompletionResult, Message, Provider, ProviderError
from oef.providers.http import HttpClient


class OpenAIProvider(Provider):
    """OpenAI Chat Completions provider."""

    name = "openai"
    base_url = "https://api.openai.com/v1"

    def __init__(
        self,
        *,
        api_key: str,
        model: str = "gpt-4o-mini",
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
        payload: dict[str, Any] = {
            "model": model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
        }
        if temperature is not None:
            payload["temperature"] = temperature
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        status, body = self._http.request(
            "POST",
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
        )
        if status >= 400:
            raise ProviderError(f"OpenAI API error ({status}): {body}")
        try:
            text = body["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError(f"Unexpected OpenAI response: {body}") from exc
        usage = body.get("usage") or {}
        return CompletionResult(
            text=text,
            model=model,
            provider=self.name,
            usage={str(k): int(v) for k, v in usage.items()},
        )

    def list_models(self) -> list[str]:
        headers = {"Authorization": f"Bearer {self.api_key}"}
        status, body = self._http.request(
            "GET",
            f"{self.base_url}/models",
            headers=headers,
        )
        if status >= 400:
            raise ProviderError(f"OpenAI API error ({status}): {body}")
        try:
            return [item["id"] for item in body.get("data", [])]
        except (TypeError, KeyError) as exc:
            raise ProviderError(f"Unexpected OpenAI models response: {body}") from exc
