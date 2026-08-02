import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from jarvis.assistant import Jarvis
from jarvis.backends import CommandBackend
from jarvis.config import Settings
from jarvis.modularity import check_modularity
from jarvis.workflow import InteractionState, JarvisWorkflow


class RecordingBackend(CommandBackend):
    def __init__(self):
        self.prompts = []

    def ask(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return "ok"


class JarvisTests(unittest.TestCase):
    def test_routes_prompt_to_backend(self):
        backend = RecordingBackend()
        assistant = Jarvis(Settings(), backend=backend)
        self.assertEqual(assistant.ask("hello"), "ok")
        self.assertEqual(backend.prompts, ["hello"])

    def test_rejects_empty_prompt(self):
        backend = RecordingBackend()
        assistant = Jarvis(Settings(), backend=backend)
        with self.assertRaises(ValueError):
            assistant.ask(" ")

    def test_modularity_check_reports_files_over_limit(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "small.py").write_text("print('ok')\n", encoding="utf-8")
            (root / "large.py").write_text("pass\n" * 1_001, encoding="utf-8")
            violations = check_modularity(root)
            self.assertEqual([(item.path.name, item.line_count) for item in violations], [("large.py", 1_001)])

    def test_modularity_check_ignores_generated_directories(self):
        with TemporaryDirectory() as directory:
            generated = Path(directory) / ".venv"
            generated.mkdir()
            (generated / "large.py").write_text("pass\n" * 1_001, encoding="utf-8")
            self.assertEqual(check_modularity(Path(directory)), [])

    def test_workflow_requires_wake_word_confirmation_and_go(self):
        planned = []
        executed = []
        workflow = JarvisWorkflow(
            plan=lambda request: planned.append(request) or "1. Inspect files\n2. Make the change",
            execute=lambda request: executed.append(request) or "No changes yet",
        )
        self.assertEqual(workflow.handle("hello").state, InteractionState.SLEEPING)
        self.assertEqual(workflow.handle("dong").state, InteractionState.LISTENING)
        self.assertEqual(workflow.handle("add a reminder").state, InteractionState.CONFIRMING)
        self.assertEqual(workflow.handle("yes").state, InteractionState.AWAITING_GO)
        self.assertEqual(planned, ["add a reminder"])
        self.assertEqual(executed, [])
        self.assertFalse(workflow.handle("yes").completed)
        result = workflow.handle("go")
        self.assertTrue(result.completed)
        self.assertEqual(executed, ["add a reminder"])
        self.assertEqual(workflow.state, InteractionState.SLEEPING)

    def test_workflow_can_cancel_before_execution(self):
        executed = []
        workflow = JarvisWorkflow(lambda _: "plan", lambda request: executed.append(request) or "done")
        workflow.handle("dong do something")
        self.assertEqual(workflow.handle("no").state, InteractionState.SLEEPING)
        self.assertEqual(executed, [])


if __name__ == "__main__":
    unittest.main()
