"""Tests for the Ollama provider."""

from oef.providers.base import Message, ProviderError
from oef.providers.ollama import OllamaProvider


class FakeHttp:
    def __init__(self, responses=None):
        self.responses = responses or {}
        self.calls = []

    def request(
        self, method, url, *, headers=None, json=None, params=None, timeout=None
    ):
        self.calls.append((method, url, headers, json, params, timeout))
        return self.responses.get(url, (200, {}))


def test_ollama_complete():
    http = FakeHttp(
        {
            "http://localhost:11434/api/chat": (
                200,
                {"message": {"content": "ollama response"}},
            )
        }
    )
    provider = OllamaProvider(model="llama3.2", http=http)
    result = provider.complete(
        [Message(role="user", content="hi")],
        temperature=0.6,
        max_tokens=80,
    )

    assert result.text == "ollama response"
    assert result.model == "llama3.2"
    assert result.provider == "ollama"
    assert result.usage == {}

    method, url, _headers, json, _params, _timeout = http.calls[0]
    assert method == "POST"
    assert url == "http://localhost:11434/api/chat"
    assert json["model"] == "llama3.2"
    assert json["stream"] is False
    assert json["messages"] == [{"role": "user", "content": "hi"}]
    assert json["options"]["temperature"] == 0.6
    assert json["options"]["num_predict"] == 80


def test_ollama_complete_custom_base_url():
    http = FakeHttp(
        {
            "http://custom:11435/api/chat": (
                200,
                {"message": {"content": "ok"}},
            )
        }
    )
    provider = OllamaProvider(
        model="llama3.2", base_url="http://custom:11435", http=http
    )
    provider.complete([Message(role="user", content="hi")])
    assert http.calls[0][1] == "http://custom:11435/api/chat"


def test_ollama_complete_error_raises():
    http = FakeHttp({"http://localhost:11434/api/chat": (500, {"error": "server"})})
    provider = OllamaProvider(model="llama3.2", http=http)
    try:
        provider.complete([Message(role="user", content="hi")])
    except ProviderError as exc:
        assert "Ollama API error" in str(exc)
    else:
        raise AssertionError("Expected exception")


def test_ollama_list_models():
    http = FakeHttp(
        {
            "http://localhost:11434/api/tags": (
                200,
                {"models": [{"name": "llama3.2"}, {"name": "codellama"}]},
            )
        }
    )
    provider = OllamaProvider(model="llama3.2", http=http)
    assert provider.list_models() == ["llama3.2", "codellama"]
