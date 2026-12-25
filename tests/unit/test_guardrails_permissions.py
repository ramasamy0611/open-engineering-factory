"""Tests for permission tiers and checking."""

from oef.guardrails.permissions import ActionTier, PermissionChecker


def test_action_tier_values():
    assert ActionTier.READ.value == "read"
    assert ActionTier.MODIFY.value == "modify"
    assert ActionTier.EXECUTE.value == "execute"
    assert ActionTier.DEPLOY.value == "deploy"


def test_permission_checker_default():
    checker = PermissionChecker()
    assert checker.is_allowed("read_file", ActionTier.READ) is True
    assert checker.is_allowed("write_file", ActionTier.MODIFY) is False
    assert checker.is_allowed("run_cmd", ActionTier.EXECUTE) is False
    assert checker.is_allowed("deploy", ActionTier.DEPLOY) is False


def test_permission_checker_allow_tier():
    checker = PermissionChecker()
    checker.allow_tier(ActionTier.MODIFY)
    assert checker.is_allowed("write_file", ActionTier.MODIFY) is True


def test_permission_checker_deny_tier():
    checker = PermissionChecker(allowed_tiers={ActionTier.READ, ActionTier.MODIFY})
    checker.deny_tier(ActionTier.MODIFY)
    assert checker.is_allowed("write_file", ActionTier.MODIFY) is False


def test_permission_checker_deny_action():
    checker = PermissionChecker(allowed_tiers={ActionTier.READ, ActionTier.MODIFY})
    checker.deny_action("delete_file")
    assert checker.is_allowed("delete_file", ActionTier.MODIFY) is False
    assert checker.is_allowed("write_file", ActionTier.MODIFY) is True


def test_permission_checker_allow_action():
    checker = PermissionChecker(allowed_tiers={ActionTier.READ, ActionTier.MODIFY})
    checker.deny_action("delete_file")
    checker.allow_action("delete_file")
    assert checker.is_allowed("delete_file", ActionTier.MODIFY) is True


def test_permission_checker_check_raises():
    checker = PermissionChecker()
    try:
        checker.check("write_file", ActionTier.MODIFY)
    except PermissionError as exc:
        assert "not permitted" in str(exc)
    else:
        raise AssertionError("Expected PermissionError")


def test_permission_checker_check_passes():
    checker = PermissionChecker(allowed_tiers={ActionTier.READ, ActionTier.MODIFY})
    checker.check("write_file", ActionTier.MODIFY)  # should not raise
