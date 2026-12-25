"""Human-in-the-loop approval gates for agent actions."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any

from oef.guardrails.permissions import ActionTier


class ApprovalStatus(str, Enum):
    """Status of an approval request."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    AUTO_APPROVED = "auto_approved"


@dataclass
class ApprovalRequest:
    """A request for human approval of an agent action."""

    action: str
    tier: ActionTier
    requester: str
    description: str = ""
    status: ApprovalStatus = ApprovalStatus.PENDING
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    metadata: dict[str, Any] = field(default_factory=dict)

    def approve(self) -> None:
        """Mark the request as approved."""
        self.status = ApprovalStatus.APPROVED

    def reject(self) -> None:
        """Mark the request as rejected."""
        self.status = ApprovalStatus.REJECTED

    @property
    def is_approved(self) -> bool:
        """Return True if the request is approved or auto-approved."""
        return self.status in (ApprovalStatus.APPROVED, ApprovalStatus.AUTO_APPROVED)


class ApprovalGate:
    """Decides whether an action requires approval and manages requests."""

    def __init__(
        self,
        *,
        auto_approve_tiers: set[ActionTier] | None = None,
    ) -> None:
        self.auto_approve_tiers = auto_approve_tiers or {ActionTier.READ}
        self._requests: list[ApprovalRequest] = []

    def requires_approval(self, tier: ActionTier) -> bool:
        """Return True if ``tier`` requires human approval."""
        return tier not in self.auto_approve_tiers

    def request(
        self,
        action: str,
        tier: ActionTier,
        requester: str,
        *,
        description: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> ApprovalRequest:
        """Create an approval request, auto-approving if the tier allows it."""
        req = ApprovalRequest(
            action=action,
            tier=tier,
            requester=requester,
            description=description,
            metadata=metadata or {},
        )
        if not self.requires_approval(tier):
            req.status = ApprovalStatus.AUTO_APPROVED
        self._requests.append(req)
        return req

    def pending_requests(self) -> list[ApprovalRequest]:
        """Return all pending approval requests."""
        return [r for r in self._requests if r.status == ApprovalStatus.PENDING]

    def all_requests(self) -> list[ApprovalRequest]:
        """Return all approval requests."""
        return list(self._requests)

    def approve(self, request: ApprovalRequest) -> None:
        """Approve a pending request."""
        request.approve()

    def reject(self, request: ApprovalRequest) -> None:
        """Reject a pending request."""
        request.reject()
