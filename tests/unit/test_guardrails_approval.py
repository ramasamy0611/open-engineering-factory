"""Tests for approval gates."""

from oef.guardrails.approval import ApprovalGate, ApprovalRequest, ApprovalStatus
from oef.guardrails.permissions import ActionTier


def test_approval_status_values():
    assert ApprovalStatus.PENDING.value == "pending"
    assert ApprovalStatus.APPROVED.value == "approved"
    assert ApprovalStatus.REJECTED.value == "rejected"
    assert ApprovalStatus.AUTO_APPROVED.value == "auto_approved"


def test_approval_request_creation():
    req = ApprovalRequest(action="deploy", tier=ActionTier.DEPLOY, requester="agent")
    assert req.action == "deploy"
    assert req.tier == ActionTier.DEPLOY
    assert req.requester == "agent"
    assert req.status == ApprovalStatus.PENDING
    assert req.is_approved is False


def test_approval_request_approve():
    req = ApprovalRequest(action="deploy", tier=ActionTier.DEPLOY, requester="agent")
    req.approve()
    assert req.status == ApprovalStatus.APPROVED
    assert req.is_approved is True


def test_approval_request_reject():
    req = ApprovalRequest(action="deploy", tier=ActionTier.DEPLOY, requester="agent")
    req.reject()
    assert req.status == ApprovalStatus.REJECTED
    assert req.is_approved is False


def test_approval_gate_auto_approve():
    gate = ApprovalGate(auto_approve_tiers={ActionTier.READ})
    req = gate.request("read_file", ActionTier.READ, "agent")
    assert req.status == ApprovalStatus.AUTO_APPROVED
    assert req.is_approved is True


def test_approval_gate_requires_approval():
    gate = ApprovalGate(auto_approve_tiers={ActionTier.READ})
    assert gate.requires_approval(ActionTier.READ) is False
    assert gate.requires_approval(ActionTier.MODIFY) is True
    assert gate.requires_approval(ActionTier.DEPLOY) is True


def test_approval_gate_pending_request():
    gate = ApprovalGate(auto_approve_tiers={ActionTier.READ})
    req = gate.request("deploy", ActionTier.DEPLOY, "agent")
    assert req.status == ApprovalStatus.PENDING
    assert len(gate.pending_requests()) == 1


def test_approval_gate_approve_request():
    gate = ApprovalGate(auto_approve_tiers={ActionTier.READ})
    req = gate.request("deploy", ActionTier.DEPLOY, "agent")
    gate.approve(req)
    assert req.is_approved is True
    assert len(gate.pending_requests()) == 0


def test_approval_gate_reject_request():
    gate = ApprovalGate(auto_approve_tiers={ActionTier.READ})
    req = gate.request("deploy", ActionTier.DEPLOY, "agent")
    gate.reject(req)
    assert req.status == ApprovalStatus.REJECTED
    assert len(gate.pending_requests()) == 0


def test_approval_gate_all_requests():
    gate = ApprovalGate(auto_approve_tiers={ActionTier.READ})
    gate.request("read", ActionTier.READ, "agent")
    gate.request("deploy", ActionTier.DEPLOY, "agent")
    assert len(gate.all_requests()) == 2
