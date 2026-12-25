"""Tests for audit trail."""

from oef.guardrails.audit import AuditEntry, AuditLog
from oef.guardrails.permissions import ActionTier


def test_audit_entry_creation():
    entry = AuditEntry(
        action="read_file", agent="coder", tier=ActionTier.READ, result="success"
    )
    assert entry.action == "read_file"
    assert entry.agent == "coder"
    assert entry.tier == ActionTier.READ
    assert entry.result == "success"
    assert entry.metadata == {}


def test_audit_log_record():
    log = AuditLog()
    entry = log.record(
        "read_file", "coder", ActionTier.READ, "success", metadata={"path": "main.py"}
    )
    assert entry.action == "read_file"
    assert log.count() == 1


def test_audit_log_entries():
    log = AuditLog()
    log.record("read_file", "coder", ActionTier.READ, "success")
    log.record("write_file", "coder", ActionTier.MODIFY, "success")
    entries = log.entries()
    assert len(entries) == 2


def test_audit_log_filter_by_agent():
    log = AuditLog()
    log.record("read_file", "coder", ActionTier.READ, "success")
    log.record("run_tests", "tester", ActionTier.EXECUTE, "success")
    coder_entries = log.filter_by_agent("coder")
    assert len(coder_entries) == 1
    assert coder_entries[0].action == "read_file"


def test_audit_log_filter_by_action():
    log = AuditLog()
    log.record("read_file", "coder", ActionTier.READ, "success")
    log.record("read_file", "tester", ActionTier.READ, "success")
    read_entries = log.filter_by_action("read_file")
    assert len(read_entries) == 2


def test_audit_log_filter_by_tier():
    log = AuditLog()
    log.record("read_file", "coder", ActionTier.READ, "success")
    log.record("deploy", "deployer", ActionTier.DEPLOY, "success")
    read_entries = log.filter_by_tier(ActionTier.READ)
    assert len(read_entries) == 1


def test_audit_log_clear():
    log = AuditLog()
    log.record("read_file", "coder", ActionTier.READ, "success")
    log.clear()
    assert log.count() == 0
    assert log.entries() == []


def test_audit_log_summary():
    log = AuditLog()
    log.record("read_file", "coder", ActionTier.READ, "success")
    log.record("write_file", "coder", ActionTier.MODIFY, "success")
    summary = log.summary()
    assert "coder:read" in summary
    assert "coder:modify" in summary
    assert summary["coder:read"]["count"] == 1
    assert summary["coder:read"]["actions"] == ["read_file"]
