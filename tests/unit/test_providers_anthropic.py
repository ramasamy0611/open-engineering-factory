"""Tests for the Anthropic provider."""

from oef.providers.anthropic import AnthropicProvider
from oef.providers.base import Message, ProviderError

TEST_KEY = "test"


class FakeHttp:
    def __init__(self, responses=None):
        self.responses = responses or {}
        self.calls = []

    def request(
        self, method, url, *, headers=None, json=None, params=None, timeout=None
    ):
        self.calls.append((method, url, headers, json, params, timeout))
        return self.responses.get(url, (200, {}))


def test_anthropic_complete():
    http = FakeHttp(
        {
            "https://api.anthropic.com/v1/messages": (
                200,
                {
                    "content": [{"type": "text", "text": "claude response"}],
                    "usage": {"input_tokens": 10, "output_tokens": 20},
                },
            )
        }
    )
    provider = AnthropicProvider(api_key=TEST_KEY, model="claude-3-haiku", http=http)
    result = provider.complete(
        [Message(role="user", content="hi")],
        temperature=0.5,
        max_tokens=100,
    )

    assert result.text == "claude response"
    assert result.model == "claude-3-haiku"
    assert result.provider == "anthropic"
    assert result.usage == {"input_tokens": 10, "output_tokens": 20}

    method, url, headers, json, _params, _timeout = http.calls[0]
    assert method == "POST"
    assert url == "https://api.anthropic.com/v1/messages"
    assert headers["x-api-key"] == "test"
    assert headers["anthropic-version"] == "2023-06-01"
    assert json["model"] == "claude-3-haiku"
    assert json["max_tokens"] == 100
    assert json["temperature"] == 0.5
    assert json["messages"] == [{"role": "user", "content": "hi"}]


def test_anthropic_complete_system_message():
    http = FakeHttp(
        {
            "https://api.anthropic.com/v1/messages": (
                200,
                {"content": [{"type": "text", "text": "ok"}]},
            )
        }
    )
    provider = AnthropicProvider(api_key=TEST_KEY, http=http)
    provider.complete(
        [
            Message(role="system", content="be helpful"),
            Message(role="user", content="hi"),
        ]
    )
    payload = http.calls[0][3]
    assert payload["system"] == "be helpful"
    assert payload["messages"] == [{"role": "user", "content": "hi"}]


def test_anthropic_complete_error_raises():
    http = FakeHttp({"https://api.anthropic.com/v1/messages": (400, {"error": "bad"})})
    provider = AnthropicProvider(api_key="bad", http=http)
    try:
        provider.complete([Message(role="user", content="hi")])
    except ProviderError as exc:
        assert "Anthropic API error" in str(exc)
    else:
        raise AssertionError("Expected exception")


def test_anthropic_list_models():
    http = FakeHttp(
        {
            "https://api.anthropic.com/v1/models": (
                200,
                {"data": [{"id": "claude-3-haiku"}, {"id": "claude-3-opus"}]},
            )
        }
    )
    provider = AnthropicProvider(api_key=TEST_KEY, http=http)
    assert provider.list_models() == ["claude-3-haiku", "claude-3-opus"]
