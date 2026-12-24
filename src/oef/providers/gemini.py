"""Google Gemini provider."""

from __future__ import annotations

from typing import Any

from oef.providers.base import CompletionResult, Message, Provider, ProviderError
from oef.providers.http import HttpClient


class GeminiProvider(Provider):
    """Google Gemini generateContent provider."""

    name = "gemini"
    base_url = "https://generativelanguage.googleapis.com/v1beta"

    def __init__(
        self,
        *,
        api_key: str,
        model: str = "gemini-1.5-flash",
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
        contents = []
        system_instruction = None
        for m in messages:
            if m.role == "system":
                system_instruction = {"parts": [{"text": m.content}]}
            elif m.role == "user":
                contents.append({"role": "user", "parts": [{"text": m.content}]})
            elif m.role == "assistant":
                contents.append({"role": "model", "parts": [{"text": m.content}]})
        payload: dict[str, Any] = {"contents": contents}
        if system_instruction is not None:
            payload["systemInstruction"] = system_instruction
        config: dict[str, Any] = {}
        if temperature is not None:
            config["temperature"] = temperature
        if max_tokens is not None:
            config["maxOutputTokens"] = max_tokens
        if config:
            payload["generationConfig"] = config
        headers = {"Content-Type": "application/json"}
        status, body = self._http.request(
            "POST",
            f"{self.base_url}/models/{model}:generateContent",
            headers=headers,
            json=payload,
        )
        if status >= 400:
            raise ProviderError(f"Gemini API error ({status}): {body}")
        try:
            parts = body["candidates"][0]["content"]["parts"]
            text = "".join(part.get("text", "") for part in parts)
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError(f"Unexpected Gemini response: {body}") from exc
        return CompletionResult(
            text=text,
            model=model,
            provider=self.name,
            usage={},
        )

    def list_models(self) -> list[str]:
        status, body = self._http.request(
            "GET",
            f"{self.base_url}/models",
            params={"key": self.api_key},
        )
        if status >= 400:
            raise ProviderError(f"Gemini API error ({status}): {body}")
        try:
            return [
                item["name"].split("/")[-1]
                for item in body.get("models", [])
            ]
        except (TypeError, KeyError) as exc:
            raise ProviderError(f"Unexpected Gemini models response: {body}") from exc
