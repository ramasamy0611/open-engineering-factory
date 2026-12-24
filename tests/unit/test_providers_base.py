"""Tests for the provider base types."""

from oef.providers.base import CompletionResult, Message, ProviderError


def test_message_creation():
    msg = Message(role="user", content="hello")
    assert msg.role == "user"
    assert msg.content == "hello"


def test_message_is_frozen():
    msg = Message(role="user", content="hello")
    try:
        msg.role = "system"
    except AttributeError:
        pass
    else:
        raise AssertionError("Message should be frozen")


def test_completion_result_creation():
    result = CompletionResult(
        text="hi", model="gpt-4", provider="openai", usage={"tokens": 10}
    )
    assert result.text == "hi"
    assert result.model == "gpt-4"
    assert result.provider == "openai"
    assert result.usage == {"tokens": 10}


def test_completion_result_default_usage():
    result = CompletionResult(text="hi", model="gpt-4", provider="openai")
    assert result.usage == {}


def test_provider_error_is_exception():
    err = ProviderError("boom")
    assert str(err) == "boom"
    assert isinstance(err, Exception)
