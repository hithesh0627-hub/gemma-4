"""
tests/test_graph_builder.py — Unit tests for GraphBuilder.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import tempfile
from pathlib import Path

from src.repository.graph_builder import GraphBuilder, CodeGraph


def _make_py_files(tmp: Path) -> list[str]:
    (tmp / "mod_a.py").write_text(
        "from mod_b import helper\n\ndef main_func():\n    helper()\n"
    )
    (tmp / "mod_b.py").write_text(
        "def helper():\n    pass\n\nclass Worker:\n    def run(self):\n        pass\n"
    )
    return ["mod_a.py", "mod_b.py"]


def test_graph_builds_nodes():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        files = _make_py_files(root)
        builder = GraphBuilder(root)
        graph = builder.build(files)
        assert len(graph.nodes) > 0


def test_graph_contains_functions():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        files = _make_py_files(root)
        builder = GraphBuilder(root)
        graph = builder.build(files)
        fn_nodes = [n for n in graph.nodes.values() if n.kind == "function"]
        names = [n.name for n in fn_nodes]
        assert "main_func" in names
        assert "helper" in names


def test_graph_contains_classes():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        files = _make_py_files(root)
        builder = GraphBuilder(root)
        graph = builder.build(files)
        cls_nodes = [n for n in graph.nodes.values() if n.kind == "class"]
        names = [n.name for n in cls_nodes]
        assert "Worker" in names


def test_graph_edges_exist():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        files = _make_py_files(root)
        builder = GraphBuilder(root)
        graph = builder.build(files)
        assert len(graph.edges) > 0


def test_graph_get_neighbors():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        files = _make_py_files(root)
        builder = GraphBuilder(root)
        graph = builder.build(files)
        # file node should have neighbors (function nodes it defines)
        file_node_id = "file::mod_b.py"
        neighbors = graph.get_neighbors(file_node_id)
        assert len(neighbors) > 0


def test_graph_subgraph():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        files = _make_py_files(root)
        builder = GraphBuilder(root)
        graph = builder.build(files)
        file_node_id = "file::mod_b.py"
        sub = graph.get_subgraph(file_node_id, depth=1)
        assert len(sub.nodes) >= 1


def test_graph_find_by_name():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        files = _make_py_files(root)
        builder = GraphBuilder(root)
        graph = builder.build(files)
        results = graph.find_by_name("helper")
        assert len(results) > 0
        assert any(r.name == "helper" for r in results)


def test_graph_to_dict():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        files = _make_py_files(root)
        builder = GraphBuilder(root)
        graph = builder.build(files)
        d = graph.to_dict()
        assert "nodes" in d and "edges" in d
        assert isinstance(d["nodes"], list)


if __name__ == "__main__":
    tests = [
        test_graph_builds_nodes, test_graph_contains_functions,
        test_graph_contains_classes, test_graph_edges_exist,
        test_graph_get_neighbors, test_graph_subgraph,
        test_graph_find_by_name, test_graph_to_dict,
    ]
    passed = failed = 0
    for t in tests:
        try:
            t(); print(f"  PASS  {t.__name__}"); passed += 1
        except Exception as e:
            print(f"  FAIL  {t.__name__}: {e}"); failed += 1
    print(f"\n{passed} passed, {failed} failed")
    exit(failed)
