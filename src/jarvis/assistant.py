"""Assistant orchestration."""

from .backends import CommandBackend, build_backend
from .config import Settings


class Jarvis:
    def __init__(self, settings: Settings | None = None, backend: CommandBackend | None = None) -> None:
        self.settings = settings or Settings.from_env()
        self.backend = backend or build_backend(self.settings)

    def ask(self, prompt: str) -> str:
        if not prompt.strip():
            raise ValueError("prompt must not be empty")
        return self.backend.ask(prompt)
