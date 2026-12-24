"""Tests for agent memory."""

from oef.agents.memory import Memory
from oef.providers.base import Message


def test_memory_add_and_get_history():
    memory = Memory()
    memory.add("user", "hello")
    memory.add("assistant", "hi")

    history = memory.get_history()
    assert len(history) == 2
    assert history[0].role == "user"
    assert history[0].content == "hello"
    assert history[1].role == "assistant"
    assert history[1].content == "hi"


def test_memory_add_with_metadata():
    memory = Memory()
    memory.add("user", "hello", source="cli")
    entry = memory.get_history()[0]
    assert entry.metadata == {"source": "cli"}


def test_memory_clear():
    memory = Memory()
    memory.add("user", "hello")
    memory.clear()
    assert len(memory) == 0
    assert memory.get_history() == []


def test_memory_to_messages():
    memory = Memory()
    memory.add("user", "hello")
    memory.add("assistant", "hi")
    messages = memory.to_messages()
    assert len(messages) == 2
    assert all(isinstance(m, Message) for m in messages)
    assert messages[0].role == "user"
    assert messages[1].role == "assistant"


def test_memory_len():
    memory = Memory()
    assert len(memory) == 0
    memory.add("user", "hello")
    assert len(memory) == 1
