"""Docker sandbox: isolated container execution."""

from __future__ import annotations

import subprocess  # nosec B404
import time

from oef.execution.base import ExecutionResult, Sandbox


class DockerSandbox(Sandbox):
    """Runs commands inside a Docker container for full isolation."""

    def __init__(
        self,
        *,
        image: str = "python:3.13-slim",
        workdir: str = "/workspace",
        volumes: list[tuple[str, str]] | None = None,
        network: str = "none",
    ) -> None:
        self.image = image
        self.workdir = workdir
        self.volumes = volumes or []
        self.network = network

    def _build_docker_command(
        self,
        command: tuple[str, ...],
        workdir: str | None = None,
    ) -> list[str]:
        """Build the docker run command."""
        cmd = ["docker", "run", "--rm"]
        if self.network:
            cmd.extend(["--network", self.network])
        for host_path, container_path in self.volumes:
            cmd.extend(["-v", f"{host_path}:{container_path}"])
        cmd.extend(["-w", workdir or self.workdir])
        cmd.append(self.image)
        cmd.extend(command)
        return cmd

    def run(
        self,
        command: tuple[str, ...],
        *,
        timeout: int = 300,
        workdir: str | None = None,
    ) -> ExecutionResult:
        """Execute ``command`` inside a Docker container."""
        docker_cmd = self._build_docker_command(command, workdir)
        start = time.monotonic()
        try:
            completed = subprocess.run(  # nosec B603
                docker_cmd,
                capture_output=True,
                text=True,
                check=False,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            duration = time.monotonic() - start
            return ExecutionResult(
                command=command,
                exit_code=124,
                stdout="",
                stderr=f"timed out after {timeout}s",
                duration_seconds=duration,
                success=False,
                error=f"timed out after {timeout}s",
            )
        except FileNotFoundError as exc:
            duration = time.monotonic() - start
            return ExecutionResult(
                command=command,
                exit_code=127,
                stdout="",
                stderr="docker not found on PATH",
                duration_seconds=duration,
                success=False,
                error=str(exc),
            )
        duration = time.monotonic() - start
        return ExecutionResult(
            command=command,
            exit_code=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
            duration_seconds=duration,
            success=completed.returncode == 0,
        )

    def cleanup(self) -> None:
        """No-op; containers use --rm for auto-cleanup."""
