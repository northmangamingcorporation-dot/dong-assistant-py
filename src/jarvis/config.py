"""Environment-backed configuration."""

from dataclasses import dataclass
import os
import shlex


def _command(name: str, default: str) -> tuple[str, ...]:
    value = os.getenv(name, default).strip()
    parts = tuple(shlex.split(value))
    if not parts:
        raise ValueError(f"{name} must not be empty")
    return parts


@dataclass(frozen=True)
class Settings:
    provider: str = "codex"
    workspace: str = "."
    timeout_seconds: int = 120
    codex_command: tuple[str, ...] = ("codex",)
    opencode_command: tuple[str, ...] = ("opencode", "run")
    codex_sandbox: str = "read-only"

    @classmethod
    def from_env(cls) -> "Settings":
        provider = os.getenv("JARVIS_PROVIDER", "codex").strip().lower()
        if provider not in {"codex", "opencode"}:
            raise ValueError("JARVIS_PROVIDER must be codex or opencode")
        return cls(
            provider=provider,
            workspace=os.getenv("JARVIS_WORKSPACE", ".").strip() or ".",
            timeout_seconds=int(os.getenv("JARVIS_TIMEOUT_SECONDS", "120")),
            codex_command=_command("JARVIS_CODEX_COMMAND", "codex"),
            opencode_command=_command("JARVIS_OPENCODE_COMMAND", "opencode run"),
            codex_sandbox=os.getenv("JARVIS_CODEX_SANDBOX", "read-only").strip(),
        )

