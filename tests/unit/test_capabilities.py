import subprocess

from oef.capabilities import (
    COMMAND_TIMEOUT_SECONDS,
    SUMMARY_LIMIT,
    CapabilityResult,
    CommandOutcome,
    result_from_outcome,
    run_command,
    summarize_outcome,
)


def test_result_from_outcome_returns_passed_result():
    command = ("tool", "--check")
    outcome = CommandOutcome(0, stdout="All good\n", stderr="")

    result = result_from_outcome("lint", command, outcome)

    assert result == CapabilityResult(
        name="lint",
        status="passed",
        detail="All good",
        command=command,
    )


def test_result_from_outcome_returns_failed_result_with_exit_code():
    outcome = CommandOutcome(1, stdout="", stderr="bad file\n")

    result = result_from_outcome("lint", ("tool",), outcome)

    assert result.status == "failed"
    assert result.detail == "exit code 1: bad file"
    assert result.command == ("tool",)


def test_summarize_outcome_uses_passed_when_success_has_no_output():
    assert summarize_outcome(CommandOutcome(0)) == "passed"


def test_summarize_outcome_uses_exit_code_when_failure_has_no_output():
    assert summarize_outcome(CommandOutcome(2)) == "exit code 2"


def test_summarize_outcome_joins_stdout_and_stderr_and_truncates():
    long_line = "x" * (SUMMARY_LIMIT + 10)
    outcome = CommandOutcome(1, stdout="first\n", stderr=f"last {long_line}\n")

    detail = summarize_outcome(outcome)

    assert detail.startswith("exit code 1: last xxx")
    assert len(detail) == len("exit code 1: ") + SUMMARY_LIMIT


def test_run_command_invokes_subprocess_without_shell(tmp_path, monkeypatch):
    calls = []

    def fake_run(argv, **kwargs):
        calls.append((argv, kwargs))
        return subprocess.CompletedProcess(argv, 0, stdout="ok\n", stderr="")

    monkeypatch.setattr("oef.capabilities.subprocess.run", fake_run)

    outcome = run_command(("tool", "check"), tmp_path)

    assert outcome == CommandOutcome(0, "ok\n", "")
    argv, kwargs = calls[0]
    assert argv == ("tool", "check")
    assert kwargs["cwd"] == tmp_path
    assert kwargs["capture_output"] is True
    assert kwargs["text"] is True
    assert kwargs["check"] is False
    assert kwargs["timeout"] == COMMAND_TIMEOUT_SECONDS
    assert kwargs.get("shell", False) is False


def test_run_command_reports_timeout(tmp_path, monkeypatch):
    def fake_run(*args, **kwargs):
        raise subprocess.TimeoutExpired("tool", timeout=5)

    monkeypatch.setattr("oef.capabilities.subprocess.run", fake_run)

    outcome = run_command(("tool",), tmp_path, timeout=5)

    assert outcome == CommandOutcome(124, "", "timed out after 5s")


def test_run_command_reports_os_error(tmp_path, monkeypatch):
    def fake_run(*args, **kwargs):
        raise OSError("not executable")

    monkeypatch.setattr("oef.capabilities.subprocess.run", fake_run)

    outcome = run_command(("tool",), tmp_path)

    assert outcome == CommandOutcome(127, "", "not executable")
