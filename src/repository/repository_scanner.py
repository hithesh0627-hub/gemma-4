"""
repository/repository_scanner.py — Scans a code repository and builds a
structured map of its files, languages, imports and test locations.
"""
from __future__ import annotations

import ast
import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from src.utils.logger import AgentLogger

log = AgentLogger("repo_scanner")

SKIP_DIRS = {".git", ".hg", "__pycache__", "node_modules", ".venv", "venv",
             "env", ".env", "build", "dist", ".mypy_cache", ".pytest_cache",
             "*.egg-info", ".tox", "coverage"}

LANG_EXT: dict[str, str] = {
    ".py": "python", ".js": "javascript", ".ts": "typescript",
    ".java": "java", ".go": "go", ".rs": "rust", ".rb": "ruby",
    ".cpp": "cpp", ".c": "c", ".cs": "csharp", ".php": "php",
    ".swift": "swift", ".kt": "kotlin",
}

TEST_PATTERNS = re.compile(
    r"(test_.*\.py|.*_test\.py|.*\.test\.js|.*\.spec\.js|.*\.test\.ts|"
    r".*\.spec\.ts|Test.*\.java|.*Test\.java)$"
)


@dataclass
class FileInfo:
    path: str
    language: str
    size_bytes: int
    is_test: bool
    imports: list[str] = field(default_factory=list)
    classes: list[str] = field(default_factory=list)
    functions: list[str] = field(default_factory=list)
    lines: int = 0


@dataclass
class RepoMap:
    root: str
    languages: dict[str, int]        # lang → file count
    files: list[FileInfo]
    test_files: list[str]
    source_files: list[str]
    dep_manifests: list[str]          # requirements.txt, package.json …
    file_tree: str                    # human-readable tree

    def get_source_for_language(self, lang: str) -> list[FileInfo]:
        return [f for f in self.files if f.language == lang and not f.is_test]

    def find_by_name(self, name: str) -> list[FileInfo]:
        name_lower = name.lower()
        return [f for f in self.files if name_lower in f.path.lower()]


class RepositoryScanner:
    """Walk a repository and build a RepoMap."""

    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        log.info(f"RepositoryScanner initialised at {self.root}")

    def scan(self) -> RepoMap:
        log.phase("Repository Scan")
        files: list[FileInfo] = []
        lang_counts: dict[str, int] = {}

        for path in self._walk():
            info = self._inspect(path)
            if info:
                files.append(info)
                lang_counts[info.language] = lang_counts.get(info.language, 0) + 1

        test_files = [f.path for f in files if f.is_test]
        source_files = [f.path for f in files if not f.is_test]
        dep_manifests = self._find_manifests()
        tree = self._build_tree()

        log.info(f"Scanned {len(files)} files. Languages: {lang_counts}")
        return RepoMap(
            root=str(self.root),
            languages=lang_counts,
            files=files,
            test_files=test_files,
            source_files=source_files,
            dep_manifests=dep_manifests,
            file_tree=tree,
        )

    # ── internals ───────────────────────────────────────────────────────────

    def _walk(self):
        for dirpath, dirnames, filenames in os.walk(self.root):
            # Prune skip dirs in-place
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS
                           and not d.endswith(".egg-info")]
            for fname in filenames:
                yield Path(dirpath) / fname

    def _inspect(self, path: Path) -> Optional[FileInfo]:
        ext = path.suffix.lower()
        lang = LANG_EXT.get(ext)
        if not lang:
            return None
        try:
            stat = path.stat()
            rel = str(path.relative_to(self.root))
            is_test = bool(TEST_PATTERNS.match(path.name))
            info = FileInfo(
                path=rel, language=lang,
                size_bytes=stat.st_size, is_test=is_test,
            )
            if lang == "python" and stat.st_size < 500_000:
                self._parse_python(path, info)
            elif lang in ("javascript", "typescript") and stat.st_size < 500_000:
                self._parse_js(path, info)
            return info
        except Exception as e:
            log.debug(f"Skip {path}: {e}")
            return None

    def _parse_python(self, path: Path, info: FileInfo):
        try:
            source = path.read_text(errors="replace")
            info.lines = source.count("\n")
            tree = ast.parse(source)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        info.imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        info.imports.append(node.module)
                elif isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                    info.functions.append(node.name)
                elif isinstance(node, ast.ClassDef):
                    info.classes.append(node.name)
        except SyntaxError:
            pass

    def _parse_js(self, path: Path, info: FileInfo):
        try:
            source = path.read_text(errors="replace")
            info.lines = source.count("\n")
            # Simple regex extraction
            info.imports += re.findall(r'require\(["\'](.+?)["\']\)', source)
            info.imports += re.findall(r'from\s+["\'](.+?)["\']', source)
            info.functions += re.findall(r'function\s+(\w+)', source)
            info.functions += re.findall(r'const\s+(\w+)\s*=\s*(?:async\s+)?(?:\([^)]*\)|[\w]+)\s*=>', source)
        except Exception:
            pass

    def _find_manifests(self) -> list[str]:
        names = {"requirements.txt", "setup.py", "setup.cfg", "pyproject.toml",
                 "package.json", "Cargo.toml", "go.mod", "pom.xml", "build.gradle"}
        found = []
        for p in self.root.rglob("*"):
            if p.name in names and ".git" not in str(p):
                found.append(str(p.relative_to(self.root)))
        return found

    def _build_tree(self, max_lines: int = 60) -> str:
        lines = []
        for dirpath, dirnames, filenames in os.walk(self.root):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
            depth = len(Path(dirpath).relative_to(self.root).parts)
            indent = "  " * depth
            folder = Path(dirpath).name
            lines.append(f"{indent}{folder}/")
            for fname in sorted(filenames)[:20]:
                lines.append(f"{indent}  {fname}")
            if len(lines) > max_lines:
                lines.append("  ... (truncated)")
                break
        return "\n".join(lines)
