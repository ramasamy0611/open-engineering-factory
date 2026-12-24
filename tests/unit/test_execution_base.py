"""Tests for execution base types."""

from oef.execution.base import ExecutionError, ExecutionResult, Sandbox


def test_execution_result_creation():
    result = ExecutionResult(
        command=("echo", "hi"),
        exit_code=0,
        stdout="hi\n",
        stderr="",
        duration_seconds=0.5,
        success=True,
    )
    assert result.command == ("echo", "hi")
    assert result.exit_code == 0
    assert result.stdout == "hi\n"
    assert result.stderr == ""
    assert result.duration_seconds == 0.5
    assert result.success is True
    assert result.error is None


def test_execution_result_output():
    result = ExecutionResult(
        command=("echo", "hi"),
        exit_code=0,
        stdout="hello",
        stderr="warn",
    )
    assert result.output == "hello\nwarn"


def test_execution_result_output_empty():
    result = ExecutionResult(command=("true",), exit_code=0)
    assert result.output == ""


def test_execution_result_failure():
    result = ExecutionResult(
        command=("false",),
        exit_code=1,
        success=False,
        error="failed",
    )
    assert result.success is False
    assert result.error == "failed"


def test_execution_error_is_exception():
    err = ExecutionError("boom")
    assert str(err) == "boom"
    assert isinstance(err, Exception)


def test_sandbox_protocol_runtime_checkable():
    class FakeSandbox:
        def run(self, command, *, timeout=300, workdir=None):
            return ExecutionResult(command=command, exit_code=0, success=True)

        def cleanup(self):
            pass

    sandbox = FakeSandbox()
    assert isinstance(sandbox, Sandbox)
