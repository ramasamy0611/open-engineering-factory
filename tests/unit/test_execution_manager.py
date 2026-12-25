"""Tests for the execution manager."""

from oef.execution.base import ExecutionResult
from oef.execution.manager import ExecutionManager, ExecutionRecord


class FakeSandbox:
    def __init__(self, *, exit_code=0, output="ok"):
        self.exit_code = exit_code
        self.output = output
        self.calls = []

    def run(self, command, *, timeout=300, workdir=None):
        self.calls.append((command, timeout, workdir))
        return ExecutionResult(
            command=command,
            exit_code=self.exit_code,
            stdout=self.output,
            success=self.exit_code == 0,
        )

    def cleanup(self):
        pass


def test_execution_record_creation():
    result = ExecutionResult(command=("echo",), exit_code=0, success=True)
    record = ExecutionRecord(
        sandbox_type="FakeSandbox",
        command=("echo",),
        result=result,
        metadata={"key": "value"},
    )
    assert record.sandbox_type == "FakeSandbox"
    assert record.command == ("echo",)
    assert record.result is result
    assert record.metadata == {"key": "value"}


def test_manager_register_and_get():
    manager = ExecutionManager()
    sandbox = FakeSandbox()
    manager.register("local", sandbox)
    assert manager.get("local") is sandbox
    assert manager.list() == ["local"]


def test_manager_get_unknown_raises():
    from oef.execution.base import ExecutionError

    manager = ExecutionManager()
    try:
        manager.get("unknown")
    except ExecutionError as exc:
        assert "Unknown sandbox" in str(exc)
    else:
        raise AssertionError("Expected ExecutionError")


def test_manager_run():
    manager = ExecutionManager()
    sandbox = FakeSandbox(exit_code=0, output="hello")
    manager.register("local", sandbox)

    result = manager.run(
        "local",
        ("echo", "hi"),
        timeout=10,
        workdir="/tmp",  # nosec B108
        metadata={"step": "test"},
    )
    assert result.exit_code == 0
    assert result.stdout == "hello"
    assert result.success is True
    assert sandbox.calls[0] == (("echo", "hi"), 10, "/tmp")  # nosec B108

    records = manager.history()
    assert len(records) == 1
    assert records[0].sandbox_type == "FakeSandbox"
    assert records[0].command == ("echo", "hi")
    assert records[0].metadata == {"step": "test"}


def test_manager_run_unknown_sandbox():
    from oef.execution.base import ExecutionError

    manager = ExecutionManager()
    try:
        manager.run("missing", ("echo", "hi"))
    except ExecutionError as exc:
        assert "Unknown sandbox" in str(exc)
    else:
        raise AssertionError("Expected ExecutionError")


def test_manager_clear_history():
    manager = ExecutionManager()
    sandbox = FakeSandbox()
    manager.register("local", sandbox)
    manager.run("local", ("echo", "hi"))
    assert len(manager.history()) == 1
    manager.clear_history()
    assert len(manager.history()) == 0


def test_manager_cleanup_all():
    cleaned = []

    class CleaningSandbox:
        def run(self, command, *, timeout=300, workdir=None):
            return ExecutionResult(command=command, exit_code=0, success=True)

        def cleanup(self):
            cleaned.append(True)

    manager = ExecutionManager()
    manager.register("s1", CleaningSandbox())
    manager.register("s2", CleaningSandbox())
    manager.cleanup_all()
    assert len(cleaned) == 2


def test_manager_list_sorted():
    manager = ExecutionManager()
    manager.register("z", FakeSandbox())
    manager.register("a", FakeSandbox())
    assert manager.list() == ["a", "z"]
