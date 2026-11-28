"""
tests/test_patch_validation.py — Tests for patch generation, file editor, metrics.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import tempfile
from pathlib import Path

from src.tools.patch_generator import PatchGenerator
from src.tools.file_reader import FileReader, FileEditor
from src.evaluation.metrics import pass_rate, avg_tool_calls, compute_all


# ── PatchGenerator tests ────────────────────────────────────────────────────

def test_patch_generator_produces_diff():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        pg = PatchGenerator(root)
        original = "def foo():\n    return 1\n"
        modified = "def foo():\n    return 2\n"
        diff = pg.diff("foo.py", original, modified)
        assert "---" in diff and "+++" in diff


def test_patch_generator_empty_diff_on_no_change():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        pg = PatchGenerator(root)
        content = "def foo():\n    pass\n"
        diff = pg.diff("foo.py", content, content)
        assert diff == ""


def test_patch_generator_summarise():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        pg = PatchGenerator(root)
        diff = pg.diff("foo.py",
                       "def foo():\n    return 1\n",
                       "def foo():\n    return 2\n")
        summary = pg.summarise(diff)
        assert summary["lines_added"] >= 1
        assert summary["lines_removed"] >= 1


# ── FileEditor tests ─────────────────────────────────────────────────────────

def test_file_editor_write_and_read():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        editor = FileEditor(root)
        reader = FileReader(root)
        editor.write("test.py", "x = 1\n")
        content = reader.read("test.py")
        assert "x = 1" in content


def test_file_editor_replace():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        editor = FileEditor(root)
        editor.write("test.py", "def foo():\n    return 1\n")
        ok = editor.replace("test.py", "    return 1", "    return 2")
        assert ok
        content = (root / "test.py").read_text()
        assert "return 2" in content


def test_file_editor_revert():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        editor = FileEditor(root)
        original = "original content\n"
        editor.write("test.py", original)
        editor.write("test.py", "modified content\n")
        editor.revert("test.py")
        content = (root / "test.py").read_text()
        assert content == original


def test_file_reader_missing_file():
    with tempfile.TemporaryDirectory() as td:
        reader = FileReader(Path(td))
        content = reader.read("nonexistent.py")
        assert "ERROR" in content


def test_file_reader_line_range():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "test.py").write_text("line1\nline2\nline3\nline4\n")
        reader = FileReader(root)
        content = reader.read_lines("test.py", 2, 3)
        assert "line2" in content
        assert "line3" in content
        assert "line1" not in content


# ── Metrics tests ────────────────────────────────────────────────────────────

def test_pass_rate_all_pass():
    results = [{"outcome": "PASS"} for _ in range(10)]
    assert pass_rate(results) == 100.0


def test_pass_rate_all_fail():
    results = [{"outcome": "FAIL"} for _ in range(5)]
    assert pass_rate(results) == 0.0


def test_pass_rate_mixed():
    results = [{"outcome": "PASS"}] * 3 + [{"outcome": "FAIL"}] * 7
    assert pass_rate(results) == 30.0


def test_pass_rate_empty():
    assert pass_rate([]) == 0.0


def test_avg_tool_calls():
    results = [{"tool_calls": 10}, {"tool_calls": 20}, {"tool_calls": 30}]
    assert avg_tool_calls(results) == 20.0


def test_compute_all_returns_complete_metrics():
    results = [
        {"outcome": "PASS", "tool_calls": 12, "elapsed_s": 1.5,
         "attempts": 1, "patch_summary": {"lines_added": 2, "lines_removed": 1}},
        {"outcome": "FAIL", "tool_calls": 20, "elapsed_s": 3.0,
         "attempts": 3, "patch_summary": {}},
    ]
    m = compute_all(results)
    assert m["total_tasks"] == 2
    assert m["passed"] == 1
    assert m["failed"] == 1
    assert m["pass_rate_pct"] == 50.0
    assert "avg_tool_calls" in m


if __name__ == "__main__":
    tests = [
        test_patch_generator_produces_diff, test_patch_generator_empty_diff_on_no_change,
        test_patch_generator_summarise, test_file_editor_write_and_read,
        test_file_editor_replace, test_file_editor_revert,
        test_file_reader_missing_file, test_file_reader_line_range,
        test_pass_rate_all_pass, test_pass_rate_all_fail, test_pass_rate_mixed,
        test_pass_rate_empty, test_avg_tool_calls, test_compute_all_returns_complete_metrics,
    ]
    passed = failed = 0
    for t in tests:
        try:
            t(); print(f"  PASS  {t.__name__}"); passed += 1
        except Exception as e:
            print(f"  FAIL  {t.__name__}: {e}"); failed += 1
    print(f"\n{passed} passed, {failed} failed")
    exit(failed)
