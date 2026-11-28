"""
tests/test_retrieval.py — Unit tests for SemanticSearchEngine.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import tempfile
from pathlib import Path

from src.repository.semantic_search import SemanticSearchEngine, SearchResult


def _make_code_files(tmp: Path) -> list[str]:
    (tmp / "stats.py").write_text(
        "def calculate_average(numbers):\n"
        "    '''Calculate the arithmetic mean of a list of numbers.'''\n"
        "    return sum(numbers) / len(numbers)\n\n"
        "def calculate_variance(numbers):\n"
        "    mean = calculate_average(numbers)\n"
        "    return sum((x - mean)**2 for x in numbers) / len(numbers)\n"
    )
    (tmp / "pagination.py").write_text(
        "def get_page(items, page, page_size=10):\n"
        "    '''Return a page of items from a list.'''\n"
        "    start = (page - 1) * page_size\n"
        "    return items[start:start + page_size]\n"
    )
    (tmp / "auth.py").write_text(
        "def verify_password(plain, stored_hash):\n"
        "    '''Verify a plaintext password against a stored hash.'''\n"
        "    import hashlib\n"
        "    return hashlib.sha256(plain.encode()).hexdigest() == stored_hash\n"
    )
    return ["stats.py", "pagination.py", "auth.py"]


def test_index_builds_without_error():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        files = _make_code_files(root)
        engine = SemanticSearchEngine(root)
        engine.index(files)   # should not raise
        assert engine._indexed


def test_search_returns_results():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        files = _make_code_files(root)
        engine = SemanticSearchEngine(root)
        engine.index(files)
        results = engine.search("calculate average of numbers", top_k=3)
        assert len(results) > 0


def test_search_relevance_ordering():
    """stats.py should score higher for 'average' query than auth.py."""
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        files = _make_code_files(root)
        engine = SemanticSearchEngine(root)
        engine.index(files)
        results = engine.search("calculate average mean numbers", top_k=3)
        if results:
            assert results[0].file_path in ("stats.py",)


def test_search_returns_search_result_objects():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        files = _make_code_files(root)
        engine = SemanticSearchEngine(root)
        engine.index(files)
        results = engine.search("password hash verify", top_k=2)
        for r in results:
            assert isinstance(r, SearchResult)
            assert r.file_path
            assert r.score >= 0


def test_search_without_index_returns_empty():
    with tempfile.TemporaryDirectory() as td:
        engine = SemanticSearchEngine(Path(td))
        results = engine.search("any query", top_k=5)
        assert results == []


def test_search_snippet_not_empty():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        files = _make_code_files(root)
        engine = SemanticSearchEngine(root)
        engine.index(files)
        results = engine.search("page items list", top_k=3)
        for r in results:
            assert len(r.snippet) > 0


if __name__ == "__main__":
    tests = [
        test_index_builds_without_error, test_search_returns_results,
        test_search_relevance_ordering, test_search_returns_search_result_objects,
        test_search_without_index_returns_empty, test_search_snippet_not_empty,
    ]
    passed = failed = 0
    for t in tests:
        try:
            t(); print(f"  PASS  {t.__name__}"); passed += 1
        except Exception as e:
            print(f"  FAIL  {t.__name__}: {e}"); failed += 1
    print(f"\n{passed} passed, {failed} failed")
    exit(failed)
