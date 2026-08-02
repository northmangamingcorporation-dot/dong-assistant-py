"""Static checks that keep Python modules small enough to maintain."""

from dataclasses import dataclass
from pathlib import Path


MAX_PYTHON_FILE_LINES = 1_000
IGNORED_DIRECTORIES = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".venv",
    "__pycache__",
    "build",
    "dist",
}


@dataclass(frozen=True)
class FileViolation:
    path: Path
    line_count: int


def python_files(root: Path) -> list[Path]:
    """Return Python files below ``root``, excluding generated environments."""
    if root.is_file():
        return [root] if root.suffix == ".py" else []
    return sorted(
        path
        for path in root.rglob("*.py")
        if path.is_file() and not any(part in IGNORED_DIRECTORIES for part in path.parts)
    )


def check_modularity(root: Path, limit: int = MAX_PYTHON_FILE_LINES) -> list[FileViolation]:
    """Find Python files whose physical line count exceeds ``limit``."""
    if limit < 1:
        raise ValueError("line limit must be positive")
    violations = []
    for path in python_files(root):
        with path.open("r", encoding="utf-8") as source:
            line_count = sum(1 for _ in source)
        if line_count > limit:
            violations.append(FileViolation(path=path, line_count=line_count))
    return violations
