"""Permission tiers and checking for agent actions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ActionTier(str, Enum):
    """Risk tier for an agent action."""

    READ = "read"
    MODIFY = "modify"
    EXECUTE = "execute"
    DEPLOY = "deploy"


@dataclass(frozen=True)
class Permission:
    """Maps an action to its required tier."""

    action: str
    tier: ActionTier


class PermissionChecker:
    """Checks whether an action is permitted based on configured rules."""

    def __init__(
        self,
        *,
        allowed_tiers: set[ActionTier] | None = None,
        denied_actions: set[str] | None = None,
    ) -> None:
        self.allowed_tiers = allowed_tiers or {ActionTier.READ}
        self.denied_actions = denied_actions or set()

    def is_allowed(self, action: str, tier: ActionTier) -> bool:
        """Return True if ``action`` at ``tier`` is permitted."""
        if action in self.denied_actions:
            return False
        return tier in self.allowed_tiers

    def check(self, action: str, tier: ActionTier) -> None:
        """Raise PermissionError if ``action`` is not permitted."""
        if not self.is_allowed(action, tier):
            raise PermissionError(
                f"Action '{action}' at tier '{tier.value}' is not permitted"
            )

    def allow_tier(self, tier: ActionTier) -> None:
        """Add a tier to the allowed set."""
        self.allowed_tiers.add(tier)

    def deny_tier(self, tier: ActionTier) -> None:
        """Remove a tier from the allowed set."""
        self.allowed_tiers.discard(tier)

    def deny_action(self, action: str) -> None:
        """Add an action to the denied set."""
        self.denied_actions.add(action)

    def allow_action(self, action: str) -> None:
        """Remove an action from the denied set."""
        self.denied_actions.discard(action)
