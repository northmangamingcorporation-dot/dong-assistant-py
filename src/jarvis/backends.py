"""Provider adapters for coding agents."""

from dataclasses import dataclass
import subprocess

from .config import Settings


class BackendError(RuntimeError):
    """Raised when a provider cannot complete a request."""


@dataclass
class CommandBackend:
    command: tuple[str, ...]
    workspace: str
    timeout_seconds: int

    def ask(self, prompt: str) -> str:
        if not prompt.strip():
            raise ValueError("prompt must not be empty")
        try:
            result = subprocess.run(
                [*self.command, prompt],
                cwd=self.workspace,
                capture_output=True,
                stdin=subprocess.DEVNULL,
                text=True,
                check=False,
                timeout=self.timeout_seconds,
            )
        except FileNotFoundError as exc:
            raise BackendError(f"provider command not found: {self.command[0]}") from exc
        except subprocess.TimeoutExpired as exc:
            raise BackendError(f"provider timed out after {self.timeout_seconds}s") from exc
        if result.returncode:
            detail = result.stderr.strip() or result.stdout.strip() or "unknown provider error"
            raise BackendError(f"provider exited with status {result.returncode}: {detail}")
        return result.stdout.strip()


class CodexBackend(CommandBackend):
    def __init__(self, settings: Settings) -> None:
        super().__init__(
            command=(*settings.codex_command, "exec", "--sandbox", settings.codex_sandbox),
            workspace=settings.workspace,
            timeout_seconds=settings.timeout_seconds,
        )


class OpenCodeBackend(CommandBackend):
    def __init__(self, settings: Settings) -> None:
        super().__init__(
            command=settings.opencode_command,
            workspace=settings.workspace,
            timeout_seconds=settings.timeout_seconds,
        )


def build_backend(settings: Settings) -> CommandBackend:
    return CodexBackend(settings) if settings.provider == "codex" else OpenCodeBackend(settings)
