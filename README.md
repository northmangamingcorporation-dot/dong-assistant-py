# Northman Jarvis

Northman Jarvis is a small Python assistant for sending approved requests to a local Codex or OpenCode coding agent. It supports text interaction today and an optional microphone/speech-output adapter.

## Requirements

- Python 3.10 or newer
- A locally installed and authenticated `codex` or `opencode` command
- A Git working tree when using Codex tasks
- Microphone mode additionally requires audio support on the host

## Installation

```bash
cd /home/northman/NorthmanServerFolder/NorthmanDev/jarvis
python3 -m venv .venv
.venv/bin/python -m pip install -e .
```

For optional microphone support:

```bash
.venv/bin/python -m pip install -e '.[voice]'
```

## Configuration

Copy the example environment file and adjust it for the repository Jarvis should operate on:

```bash
cp .env.example .env
export JARVIS_PROVIDER=codex
export JARVIS_WORKSPACE=/path/to/a/git/repository
```

The application reads environment variables directly; it does not automatically load `.env` files.

| Variable | Default | Purpose |
| --- | --- | --- |
| `JARVIS_PROVIDER` | `codex` | Select `codex` or `opencode`. |
| `JARVIS_WORKSPACE` | `.` | Working directory passed to the provider. |
| `JARVIS_TIMEOUT_SECONDS` | `120` | Maximum provider runtime. |
| `JARVIS_CODEX_COMMAND` | `codex` | Codex command prefix. |
| `JARVIS_OPENCODE_COMMAND` | `opencode run` | OpenCode command prefix. |
| `JARVIS_CODEX_SANDBOX` | `read-only` | Codex sandbox mode. Review this before allowing edits. |

Check provider availability:

```bash
.venv/bin/jarvis providers
```

## Usage

Direct request:

```bash
.venv/bin/jarvis ask "summarize the repository structure"
```

Safe text workflow:

```bash
.venv/bin/jarvis listen
```

The workflow is deliberately gated:

```text
dong
→ Jarvis captures the request
→ Jarvis repeats it and asks for confirmation
→ “yes” produces a read-only plan
→ exact “go” is required
→ the approved request is sent to Codex/OpenCode
```

Say `no` or `cancel` at any confirmation stage to return to sleep. The exact word `go` is required; `yes` does not execute a planned request.

Microphone workflow:

```bash
.venv/bin/jarvis voice
```

Voice mode uses SpeechRecognition for input and pyttsx3 for output. SpeechRecognition's default Google recognizer may require network access, and PyAudio may require operating-system audio packages. Text mode remains available when audio setup is unavailable.

## Architecture

```text
src/jarvis/
├── assistant.py   provider-facing assistant wrapper
├── backends.py    Codex/OpenCode command adapters
├── cli.py         command-line entry point
├── config.py      environment-backed settings
├── modularity.py  1,000-line Python-file guard
├── voice.py       optional microphone and speech output
└── workflow.py    wake-word and approval state machine
```

The workflow is independent of the microphone and provider adapters, which keeps the approval behavior testable and makes future voice providers replaceable.

## Development checks

```bash
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m compileall src
.venv/bin/jarvis check-modularity .
```

The modularity check fails when a Python file exceeds 1,000 physical lines. It skips `.git`, `.venv`, caches, `build`, and `dist` directories. Split code by responsibility before reaching the limit.

## Safety notes

- Keep Codex in its default read-only sandbox until edit behavior is intentionally approved.
- Set `JARVIS_WORKSPACE` to the intended Git repository instead of relying on the current directory.
- Do not place API keys in `.env` files that are committed to source control.
- The approval gate is local to Jarvis; provider authentication and provider-side permissions still apply.
