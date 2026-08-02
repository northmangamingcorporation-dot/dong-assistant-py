"""Command-line entry point."""

import argparse
import shutil
import sys
from pathlib import Path

from .assistant import Jarvis
from .backends import BackendError
from .config import Settings
from .modularity import MAX_PYTHON_FILE_LINES, check_modularity
from .workflow import JarvisWorkflow
from .voice import SystemVoice, VoiceUnavailable


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="jarvis", description="Northman coding assistant")
    subparsers = parser.add_subparsers(dest="command", required=True)
    ask = subparsers.add_parser("ask", help="send a request to the configured coding backend")
    ask.add_argument("prompt", nargs="+", help="request to send")
    subparsers.add_parser("providers", help="show configured provider availability")
    subparsers.add_parser("listen", help="run the text fallback for the dong wake-word workflow")
    subparsers.add_parser("voice", help="run the microphone and speech-output workflow")
    modularity = subparsers.add_parser(
        "check-modularity",
        aliases=["sa"],
        help="fail when a Python file exceeds 1,000 lines",
    )
    modularity.add_argument("root", nargs="?", default=".", help="directory or Python file to scan")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        settings = Settings.from_env()
        if args.command == "providers":
            for name, command in (("codex", settings.codex_command[0]), ("opencode", settings.opencode_command[0])):
                state = "available" if shutil.which(command) else "not found"
                print(f"{name}: {state}")
            return 0
        if args.command in {"check-modularity", "sa"}:
            violations = check_modularity(Path(args.root))
            if violations:
                for violation in violations:
                    print(f"{violation.path}: {violation.line_count} lines (limit {MAX_PYTHON_FILE_LINES})")
                return 1
            print(f"Modularity check passed: no Python file exceeds {MAX_PYTHON_FILE_LINES} lines.")
            return 0
        if args.command == "listen":
            assistant = Jarvis(settings)
            workflow = JarvisWorkflow(
                plan=lambda request: assistant.ask(
                    f"Create a concise, read-only implementation plan for this request. Do not edit files.\n\n{request}"
                ),
                execute=assistant.ask,
            )
            print("Text listening mode active. Say 'dong' to begin; press Ctrl-D to exit.")
            for line in sys.stdin:
                for message in workflow.handle(line).messages:
                    print(message)
            return 0
        if args.command == "voice":
            voice = SystemVoice()
            assistant = Jarvis(settings)
            workflow = JarvisWorkflow(
                plan=lambda request: assistant.ask(
                    f"Create a concise, read-only implementation plan for this request. Do not edit files.\n\n{request}"
                ),
                execute=assistant.ask,
            )
            voice.speak("Dong is ready. Say dong when you need help.")
            while True:
                result = workflow.handle(voice.listen())
                for message in result.messages:
                    voice.speak(message)
            return 0
        print(Jarvis(settings).ask(" ".join(args.prompt)))
        return 0
    except (BackendError, ValueError, VoiceUnavailable, KeyboardInterrupt) as exc:
        if isinstance(exc, KeyboardInterrupt):
            print("\njarvis: voice mode stopped")
            return 0
        print(f"jarvis: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
