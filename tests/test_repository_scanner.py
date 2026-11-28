"""
tests/test_repository_scanner.py — Unit tests for RepositoryScanner.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import tempfile
from pathlib import Path

from src.repository.repository_scanner import RepositoryScanner, FileInfo


def _make_repo(tmp: Path) -> Path:
    """Create a minimal synthetic repo for testing."""
    (tmp / "src").mkdir()
    (tmp / "tests").mkdir()
    (tmp / "src" / "main.py").write_text(
        "def calculate_average(numbers):\n    return sum(numbers) / len(numbers)\n"
    )
    (tmp / "src" / "helpers.py").write_text(
        "import os\nclass Config:\n    pass\n"
    )
    (tmp / "tests" / "test_main.py").write_text(
        "def test_placeholder():\n    assert True\n"
    )
    (tmp / "requirements.txt").write_text("numpy>=1.20\n")
    (tmp / ".git").mkdir()
    (tmp / "node_modules").mkdir()
    return tmp


def test_scanner_finds_python_files():
    with tempfile.TemporaryDirectory() as td:
        root = _make_repo(Path(td))
        scanner = RepositoryScanner(root)
        repo_map = scanner.scan()
        py_files = [f.path for f in repo_map.files if f.language == "python"]
        assert len(py_files) >= 2, f"Expected >=2 py files, got: {py_files}"


def test_scanner_identifies_test_files():
    with tempfile.TemporaryDirectory() as td:
        root = _make_repo(Path(td))
        scanner = RepositoryScanner(root)
        repo_map = scanner.scan()
        assert len(repo_map.test_files) >= 1
        assert any("test_main" in f for f in repo_map.test_files)


def test_scanner_skips_git_and_node_modules():
    with tempfile.TemporaryDirectory() as td:
        root = _make_repo(Path(td))
        scanner = RepositoryScanner(root)
        repo_map = scanner.scan()
        for f in repo_map.files:
            assert ".git" not in f.path
            assert "node_modules" not in f.path


def test_scanner_detects_manifests():
    with tempfile.TemporaryDirectory() as td:
        root = _make_repo(Path(td))
        scanner = RepositoryScanner(root)
        repo_map = scanner.scan()
        assert "requirements.txt" in repo_map.dep_manifests


def test_scanner_extracts_functions():
    with tempfile.TemporaryDirectory() as td:
        root = _make_repo(Path(td))
        scanner = RepositoryScanner(root)
        repo_map = scanner.scan()
        # Functions may be in src/main.py (subdirectory)
        all_functions = []
        for f in repo_map.files:
            all_functions.extend(f.functions)
        assert "calculate_average" in all_functions, f"Functions found: {all_functions}"


def test_scanner_extracts_classes():
    with tempfile.TemporaryDirectory() as td:
        root = _make_repo(Path(td))
        scanner = RepositoryScanner(root)
        repo_map = scanner.scan()
        helpers_file = next((f for f in repo_map.files if "helpers.py" in f.path), None)
        assert helpers_file is not None
        assert "Config" in helpers_file.classes


def test_file_tree_generated():
    with tempfile.TemporaryDirectory() as td:
        root = _make_repo(Path(td))
        scanner = RepositoryScanner(root)
        repo_map = scanner.scan()
        assert len(repo_map.file_tree) > 0
        assert "src" in repo_map.file_tree


if __name__ == "__main__":
    tests = [
        test_scanner_finds_python_files,
        test_scanner_identifies_test_files,
        test_scanner_skips_git_and_node_modules,
        test_scanner_detects_manifests,
        test_scanner_extracts_functions,
        test_scanner_extracts_classes,
        test_file_tree_generated,
    ]
    passed = failed = 0
    for t in tests:
        try:
            t(); print(f"  PASS  {t.__name__}"); passed += 1
        except Exception as e:
            print(f"  FAIL  {t.__name__}: {e}"); failed += 1
    print(f"\n{passed} passed, {failed} failed")
    exit(failed)
