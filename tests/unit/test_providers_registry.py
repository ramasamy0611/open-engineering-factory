"""Tests for the provider registry."""

from oef.providers.base import CompletionResult, Message, ProviderError
from oef.providers.registry import ProviderRegistry


class FakeProvider:
    name = "fake"

    def __init__(self, should_fail=False):
        self.should_fail = should_fail
        self.calls = []

    def complete(self, messages, *, model=None, temperature=None, max_tokens=None):
        self.calls.append((messages, model, temperature, max_tokens))
        if self.should_fail:
            raise ProviderError("fake failure")
        return CompletionResult(
            text="fake response",
            model=model or "default",
            provider=self.name,
        )

    def list_models(self):
        return ["model-a", "model-b"]


def test_registry_register_and_get():
    registry = ProviderRegistry()
    provider = FakeProvider()
    registry.register(provider)

    assert registry.get("fake") is provider
    assert registry.list() == ["fake"]


def test_registry_get_unknown_raises():
    registry = ProviderRegistry()
    try:
        registry.get("unknown")
    except ProviderError as exc:
        assert "Unknown provider: unknown" in str(exc)
    else:
        raise AssertionError("Expected ProviderError")


def test_registry_list_sorted():
    registry = ProviderRegistry()
    registry.register(FakeProvider())
    p2 = FakeProvider()
    p2.name = "apple"
    registry.register(p2)
    assert registry.list() == ["apple", "fake"]


def test_registry_complete_delegates():
    registry = ProviderRegistry()
    provider = FakeProvider()
    registry.register(provider)

    result = registry.complete(
        "fake",
        [Message(role="user", content="hi")],
        model="m1",
        temperature=0.5,
        max_tokens=100,
    )

    assert result.text == "fake response"
    assert result.model == "m1"
    assert provider.calls[0][1] == "m1"
    assert provider.calls[0][2] == 0.5
    assert provider.calls[0][3] == 100


def test_registry_complete_propagates_error():
    registry = ProviderRegistry()
    provider = FakeProvider(should_fail=True)
    registry.register(provider)

    try:
        registry.complete("fake", [Message(role="user", content="hi")])
    except ProviderError:
        pass
    else:
        raise AssertionError("Expected ProviderError to propagate")
