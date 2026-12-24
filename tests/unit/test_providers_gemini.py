"""Tests for the Gemini provider."""

from oef.providers.base import Message, ProviderError
from oef.providers.gemini import GeminiProvider

TEST_KEY = "test"


class FakeHttp:
    def __init__(self, responses=None):
        self.responses = responses or {}
        self.calls = []

    def request(self, method, url, *, headers=None, json=None, params=None, timeout=None):
        self.calls.append((method, url, headers, json, params, timeout))
        return self.responses.get(url, (200, {}))


def test_gemini_complete():
    http = FakeHttp(
        {
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent": (
                200,
                {
                    "candidates": [
                        {"content": {"parts": [{"text": "gemini response"}]}}
                    ]
                },
            )
        }
    )
    provider = GeminiProvider(api_key=TEST_KEY, model="gemini-1.5-flash", http=http)
    result = provider.complete(
        [Message(role="user", content="hi")],
        temperature=0.8,
        max_tokens=200,
    )

    assert result.text == "gemini response"
    assert result.model == "gemini-1.5-flash"
    assert result.provider == "gemini"

    method, url, headers, json, _params, _timeout = http.calls[0]
    assert method == "POST"
    assert url == "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"
    assert headers == {"Content-Type": "application/json"}
    assert json["contents"] == [{"role": "user", "parts": [{"text": "hi"}]}]
    assert json["generationConfig"]["temperature"] == 0.8
    assert json["generationConfig"]["maxOutputTokens"] == 200


def test_gemini_complete_system_instruction():
    http = FakeHttp(
        {
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent": (
                200,
                {"candidates": [{"content": {"parts": [{"text": "ok"}]}}]},
            )
        }
    )
    provider = GeminiProvider(api_key=TEST_KEY, http=http)
    provider.complete(
        [
            Message(role="system", content="be concise"),
            Message(role="user", content="hi"),
        ]
    )
    payload = http.calls[0][3]
    assert payload["systemInstruction"] == {"parts": [{"text": "be concise"}]}
    assert payload["contents"] == [{"role": "user", "parts": [{"text": "hi"}]}]

def test_gemini_complete_error_raises():
    http = FakeHttp(
        {
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent": (
                400,
                {"error": {"message": "bad"}},
            )
        }
    )
    provider = GeminiProvider(api_key="bad", http=http)
    try:
        provider.complete([Message(role="user", content="hi")])
    except ProviderError as exc:
        assert "Gemini API error" in str(exc)
    else:
        raise AssertionError("Expected exception")


def test_gemini_list_models():
    http = FakeHttp(
        {
            "https://generativelanguage.googleapis.com/v1beta/models": (
                200,
                {
                    "models": [
                        {"name": "models/gemini-1.5-flash"},
                        {"name": "models/gemini-1.5-pro"},
                    ]
                },
            )
        }
    )
    provider = GeminiProvider(api_key=TEST_KEY, http=http)
    assert provider.list_models() == ["gemini-1.5-flash", "gemini-1.5-pro"]
