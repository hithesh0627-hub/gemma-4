"""
tools/file_reader.py — Safe file reader with encoding detection and truncation.
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from src.utils.logger import AgentLogger

log = AgentLogger("file_reader")

MAX_BYTES = 200_000   # 200 KB per file


class FileReader:
    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()

    def read(self, rel_path: str, max_lines: Optional[int] = None) -> str:
        path = self.root / rel_path
        if not path.exists():
            log.warning(f"File not found: {rel_path}")
            return f"# ERROR: File not found: {rel_path}"
        try:
            raw = path.read_bytes()
            if len(raw) > MAX_BYTES:
                raw = raw[:MAX_BYTES]
                truncated = True
            else:
                truncated = False
            text = raw.decode("utf-8", errors="replace")
            if max_lines:
                lines = text.splitlines()
                text = "\n".join(lines[:max_lines])
                if len(lines) > max_lines:
                    text += f"\n... [{len(lines) - max_lines} more lines truncated]"
            elif truncated:
                text += "\n... [file truncated at 200 KB]"
            return text
        except OSError as e:
            return f"# ERROR reading {rel_path}: {e}"

    def read_lines(self, rel_path: str, start: int, end: int) -> str:
        """Read a specific line range (1-indexed)."""
        content = self.read(rel_path)
        lines = content.splitlines()
        return "\n".join(lines[max(0, start - 1):end])

    def exists(self, rel_path: str) -> bool:
        return (self.root / rel_path).exists()


class FileEditor:
    """Apply targeted edits to source files with backup support."""

    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self._backups: dict[str, str] = {}

    def write(self, rel_path: str, content: str):
        path = self.root / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        # Back up original
        if path.exists() and rel_path not in self._backups:
            self._backups[rel_path] = path.read_text(errors="replace")
        path.write_text(content, encoding="utf-8")
        log.tool_call("write_file", {"path": rel_path}, "OK", 0)

    def replace(self, rel_path: str, before: str, after: str) -> bool:
        """Replace the first occurrence of `before` with `after`."""
        path = self.root / rel_path
        if not path.exists():
            return False
        content = path.read_text(errors="replace")
        if before not in content:
            log.warning(f"Pattern not found in {rel_path}: {before[:40]!r}")
            return False
        if rel_path not in self._backups:
            self._backups[rel_path] = content
        path.write_text(content.replace(before, after, 1), encoding="utf-8")
        return True

    def revert(self, rel_path: str) -> bool:
        """Revert a file to its pre-edit state."""
        if rel_path not in self._backups:
            return False
        (self.root / rel_path).write_text(self._backups[rel_path], encoding="utf-8")
        return True

    def revert_all(self):
        for rel_path in list(self._backups):
            self.revert(rel_path)
