"""Safe wake-word, confirmation, planning, and execution workflow."""

from dataclasses import dataclass
from enum import Enum
from typing import Callable


class InteractionState(str, Enum):
    SLEEPING = "sleeping"
    LISTENING = "listening"
    CONFIRMING = "confirming"
    AWAITING_GO = "awaiting_go"


@dataclass(frozen=True)
class WorkflowResult:
    messages: tuple[str, ...]
    state: InteractionState
    completed: bool = False


PlanFunction = Callable[[str], str]
ExecuteFunction = Callable[[str], str]


class JarvisWorkflow:
    """State machine that requires confirmation and an explicit ``go``."""

    def __init__(self, plan: PlanFunction, execute: ExecuteFunction) -> None:
        self.plan = plan
        self.execute = execute
        self.state = InteractionState.SLEEPING
        self.request = ""

    def handle(self, utterance: str) -> WorkflowResult:
        text = utterance.strip()
        if not text:
            return WorkflowResult(("I didn't hear anything.",), self.state)
        if self.state is InteractionState.SLEEPING:
            return self._wake(text)
        if self.state is InteractionState.LISTENING:
            return self._capture(text)
        if self.state is InteractionState.CONFIRMING:
            return self._confirm(text)
        return self._approval(text)

    def _wake(self, text: str) -> WorkflowResult:
        words = text.split(maxsplit=1)
        if words[0].rstrip(",.!?").lower() != "dong":
            return WorkflowResult(("Waiting for the wake word 'dong'.",), self.state)
        self.state = InteractionState.LISTENING
        if len(words) == 1:
            return WorkflowResult(("Wake word detected. What would you like me to do?",), self.state)
        return self._capture(words[1])

    def _capture(self, text: str) -> WorkflowResult:
        self.request = text.strip()
        self.state = InteractionState.CONFIRMING
        return WorkflowResult(
            (f"You said: {self.request}", "Is that correct? Reply yes or no."), self.state
        )

    def _confirm(self, text: str) -> WorkflowResult:
        answer = text.lower().strip().rstrip(".!?")
        if answer in {"no", "n", "cancel", "cancelled"}:
            return self._reset("Okay, cancelled. Say 'dong' when ready.")
        if answer not in {"yes", "y", "correct", "confirm", "confirmed"}:
            return WorkflowResult(("Please reply yes to confirm or no to cancel.",), self.state)
        plan = self.plan(self.request).strip()
        self.state = InteractionState.AWAITING_GO
        return WorkflowResult(
            (f"Plan for: {self.request}", plan, "Say 'go' to proceed, or 'cancel' to stop."),
            self.state,
        )

    def _approval(self, text: str) -> WorkflowResult:
        answer = text.lower().strip().rstrip(".!?")
        if answer in {"cancel", "no", "n", "stop"}:
            return self._reset("Okay, I won't make changes. Say 'dong' when ready.")
        if answer != "go":
            return WorkflowResult(("Waiting for the exact approval word 'go', or 'cancel'.",), self.state)
        result = self.execute(self.request).strip()
        return self._reset(f"Completed.\n{result}", completed=True)

    def _reset(self, message: str, completed: bool = False) -> WorkflowResult:
        self.state = InteractionState.SLEEPING
        self.request = ""
        return WorkflowResult((message,), self.state, completed=completed)

