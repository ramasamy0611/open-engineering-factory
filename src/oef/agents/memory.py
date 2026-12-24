"""Agent memory: conversation history and context retention."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from oef.providers.base import Message


@dataclass(frozen=True)
class MemoryEntry:
    """A single entry in agent memory."""

    role: str
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)


class Memory:
    """Retains conversation history and context for an agent."""

    def __init__(self) -> None:
        self._entries: list[MemoryEntry] = []

    def add(
        self,
        role: str,
        content: str,
        **metadata: Any,
    ) -> None:
        """Add an entry to memory."""
        self._entries.append(MemoryEntry(role=role, content=content, metadata=metadata))

    def get_history(self) -> list[MemoryEntry]:
        """Return all memory entries."""
        return list(self._entries)

    def clear(self) -> None:
        """Clear all memory entries."""
        self._entries.clear()

    def to_messages(self) -> list[Message]:
        """Convert memory entries to provider messages."""
        return [Message(role=e.role, content=e.content) for e in self._entries]

    def __len__(self) -> int:
        return len(self._entries)
