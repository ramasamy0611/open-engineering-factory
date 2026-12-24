"""Tests for the Docker sandbox."""

import subprocess

from oef.execution.docker import DockerSandbox


def test_docker_sandbox_build_command():
    sandbox = DockerSandbox(
        image="python:3.13",
        workdir="/app",
        volumes=[("/host", "/container")],
        network="none",
    )
    cmd = sandbox._build_docker_command(("python", "-c", "print('hi')"), workdir="/app")
    assert cmd[0] == "docker"
    assert "run" in cmd
    assert "--rm" in cmd
    assert "--network" in cmd
    assert "none" in cmd
    assert "-v" in cmd
    assert "/host:/container" in cmd
    assert "-w" in cmd
    assert "/app" in cmd
    assert "python:3.13" in cmd
    assert "python" in cmd
    assert "-c" in cmd


def test_docker_sandbox_run_success(monkeypatch):
    def fake_run(argv, **kwargs):
        return subprocess.CompletedProcess(argv, 0, stdout="ok\n", stderr="")

    monkeypatch.setattr("oef.execution.docker.subprocess.run", fake_run)

    sandbox = DockerSandbox(image="python:3.13")
    result = sandbox.run(("echo", "hi"))
    assert result.exit_code == 0
    assert result.stdout == "ok\n"
    assert result.success is True


def test_docker_sandbox_run_failure(monkeypatch):
    def fake_run(argv, **kwargs):
        return subprocess.CompletedProcess(argv, 1, stdout="", stderr="error\n")

    monkeypatch.setattr("oef.execution.docker.subprocess.run", fake_run)

    sandbox = DockerSandbox(image="python:3.13")
    result = sandbox.run(("false",))
    assert result.exit_code == 1
    assert result.success is False


def test_docker_sandbox_timeout(monkeypatch):
    def fake_run(*args, **kwargs):
        raise subprocess.TimeoutExpired("cmd", timeout=5)

    monkeypatch.setattr("oef.execution.docker.subprocess.run", fake_run)

    sandbox = DockerSandbox(image="python:3.13")
    result = sandbox.run(("sleep", "10"), timeout=5)
    assert result.exit_code == 124
    assert result.success is False
    assert "timed out" in result.error


def test_docker_sandbox_docker_not_found(monkeypatch):
    def fake_run(*args, **kwargs):
        raise FileNotFoundError("docker")

    monkeypatch.setattr("oef.execution.docker.subprocess.run", fake_run)

    sandbox = DockerSandbox(image="python:3.13")
    result = sandbox.run(("echo", "hi"))
    assert result.exit_code == 127
    assert result.success is False
    assert "docker not found" in result.stderr


def test_docker_sandbox_cleanup():
    sandbox = DockerSandbox(image="python:3.13")
    sandbox.cleanup()  # should not raise
