"""
tools/patch_generator.py — Generate unified diffs from modified files.
"""
from __future__ import annotations

import difflib
from pathlib import Path

from src.utils.logger import AgentLogger

log = AgentLogger("patch_generator")


class PatchGenerator:
    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()

    def diff(self, rel_path: str, original: str, modified: str) -> str:
        """Generate a unified diff between original and modified content."""
        orig_lines = original.splitlines(keepends=True)
        mod_lines = modified.splitlines(keepends=True)
        diff = difflib.unified_diff(
            orig_lines, mod_lines,
            fromfile=f"a/{rel_path}", tofile=f"b/{rel_path}", lineterm=""
        )
        return "".join(diff)

    def diff_from_backup(self, rel_path: str, backup: str) -> str:
        """Diff the current file against its backup content."""
        path = self.root / rel_path
        if not path.exists():
            return f"# ERROR: {rel_path} not found"
        current = path.read_text(errors="replace")
        return self.diff(rel_path, backup, current)

    def summarise(self, patch: str) -> dict:
        """Extract stats from a unified diff."""
        added = sum(1 for l in patch.splitlines() if l.startswith("+") and not l.startswith("+++"))
        removed = sum(1 for l in patch.splitlines() if l.startswith("-") and not l.startswith("---"))
        files = [l[6:] for l in patch.splitlines() if l.startswith("+++ b/")]
        return {"files_changed": len(files), "lines_added": added,
                "lines_removed": removed, "files": files}
