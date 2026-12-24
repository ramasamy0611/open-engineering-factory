"""Tests for the local sandbox."""

import subprocess

from oef.execution.local import LocalSandbox


def test_local_sandbox_run_success(monkeypatch):
    def fake_run(argv, **kwargs):
        return subprocess.CompletedProcess(argv, 0, stdout="ok\n", stderr="")

    monkeypatch.setattr("oef.execution.local.subprocess.run", fake_run)

    sandbox = LocalSandbox(workdir="/tmp")  # nosec B108
    result = sandbox.run(("echo", "hi"), timeout=10, workdir="/tmp")  # nosec B108
    assert result.exit_code == 0
    assert result.stdout == "ok\n"
    assert result.success is True
    assert result.command == ("echo", "hi")


def test_local_sandbox_run_failure(monkeypatch):
    def fake_run(argv, **kwargs):
        return subprocess.CompletedProcess(argv, 1, stdout="", stderr="error\n")

    monkeypatch.setattr("oef.execution.local.subprocess.run", fake_run)

    sandbox = LocalSandbox()
    result = sandbox.run(("false",))
    assert result.exit_code == 1
    assert result.stderr == "error\n"
    assert result.success is False


def test_local_sandbox_timeout(monkeypatch):
    def fake_run(*args, **kwargs):
        raise subprocess.TimeoutExpired("cmd", timeout=5)

    monkeypatch.setattr("oef.execution.local.subprocess.run", fake_run)

    sandbox = LocalSandbox()
    result = sandbox.run(("sleep", "10"), timeout=5)
    assert result.exit_code == 124
    assert result.success is False
    assert "timed out" in result.error


def test_local_sandbox_os_error(monkeypatch):
    def fake_run(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr("oef.execution.local.subprocess.run", fake_run)

    sandbox = LocalSandbox()
    result = sandbox.run(("nonexistent",))
    assert result.exit_code == 127
    assert result.success is False
    assert "not found" in result.error


def test_local_sandbox_cleanup():
    sandbox = LocalSandbox()
    sandbox.cleanup()  # should not raise
