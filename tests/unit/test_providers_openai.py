"""Tests for the OpenAI provider."""

from oef.providers.base import Message, ProviderError
from oef.providers.openai import OpenAIProvider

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


def test_openai_complete():
    http = FakeHttp(
        {
            "https://api.openai.com/v1/chat/completions": (
                200,
                {
                    "choices": [{"message": {"content": "hello world"}}],
                    "usage": {"prompt_tokens": 5, "completion_tokens": 3},
                },
            )
        }
    )
    provider = OpenAIProvider(api_key=TEST_KEY, model="gpt-4o", http=http)
    result = provider.complete(
        [Message(role="user", content="hi")],
        temperature=0.7,
        max_tokens=50,
    )

    assert result.text == "hello world"
    assert result.model == "gpt-4o"
    assert result.provider == "openai"
    assert result.usage == {"prompt_tokens": 5, "completion_tokens": 3}

    method, url, headers, json, _params, _timeout = http.calls[0]
    assert method == "POST"
    assert url == "https://api.openai.com/v1/chat/completions"
    assert headers["Authorization"] == "Bearer test"
    assert json["model"] == "gpt-4o"
    assert json["messages"] == [{"role": "user", "content": "hi"}]
    assert json["temperature"] == 0.7
    assert json["max_tokens"] == 50


def test_openai_complete_uses_default_model():
    http = FakeHttp(
        {
            "https://api.openai.com/v1/chat/completions": (
                200,
                {"choices": [{"message": {"content": "hi"}}]},
            )
        }
    )
    provider = OpenAIProvider(api_key=TEST_KEY, http=http)
    provider.complete([Message(role="user", content="hi")])
    assert http.calls[0][3]["model"] == "gpt-4o-mini"


def test_openai_complete_error_raises():
    http = FakeHttp(
        {"https://api.openai.com/v1/chat/completions": (401, {"error": "bad key"})}
    )
    provider = OpenAIProvider(api_key="bad", http=http)
    try:
        provider.complete([Message(role="user", content="hi")])
    except ProviderError as exc:
        assert "OpenAI API error" in str(exc)
    else:
        raise AssertionError("Expected exception")


def test_openai_list_models():
    http = FakeHttp(
        {
            "https://api.openai.com/v1/models": (
                200,
                {"data": [{"id": "gpt-4o"}, {"id": "gpt-3.5-turbo"}]},
            )
        }
    )
    provider = OpenAIProvider(api_key=TEST_KEY, http=http)
    assert provider.list_models() == ["gpt-4o", "gpt-3.5-turbo"]
