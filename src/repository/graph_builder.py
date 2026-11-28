"""
repository/graph_builder.py — Build a lightweight code dependency graph
using Python's AST. Nodes: files, functions, classes. Edges: imports, calls.
"""
from __future__ import annotations

import ast
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from src.utils.logger import AgentLogger

log = AgentLogger("graph_builder")


@dataclass
class GraphNode:
    id: str           # unique: "file::function" or "file"
    kind: str         # "file" | "function" | "class"
    file: str
    name: str
    lines: tuple[int, int] = (0, 0)
    metadata: dict = field(default_factory=dict)


@dataclass
class GraphEdge:
    source: str
    target: str
    relation: str     # "imports" | "calls" | "defines" | "inherits"


class CodeGraph:
    """
    Lightweight in-memory code graph.
    Supports neighbour queries, subgraph extraction and similarity search.
    """

    def __init__(self):
        self.nodes: dict[str, GraphNode] = {}
        self.edges: list[GraphEdge] = []
        self._adjacency: dict[str, list[str]] = {}

    def add_node(self, node: GraphNode):
        self.nodes[node.id] = node

    def add_edge(self, edge: GraphEdge):
        self.edges.append(edge)
        self._adjacency.setdefault(edge.source, []).append(edge.target)
        self._adjacency.setdefault(edge.target, []).append(edge.source)

    def get_neighbors(self, node_id: str, max_n: int = 10) -> list[GraphNode]:
        """Return nodes directly connected to node_id."""
        neighbor_ids = self._adjacency.get(node_id, [])[:max_n]
        return [self.nodes[nid] for nid in neighbor_ids if nid in self.nodes]

    def get_subgraph(self, node_id: str, depth: int = 2) -> "CodeGraph":
        """BFS subgraph up to `depth` hops from node_id."""
        sub = CodeGraph()
        visited = set()
        queue = [(node_id, 0)]
        while queue:
            nid, d = queue.pop(0)
            if nid in visited or d > depth:
                continue
            visited.add(nid)
            if nid in self.nodes:
                sub.add_node(self.nodes[nid])
            for eid, edge in enumerate(self.edges):
                if edge.source == nid and edge.target not in visited:
                    sub.add_edge(edge)
                    queue.append((edge.target, d + 1))
                elif edge.target == nid and edge.source not in visited:
                    sub.add_edge(edge)
                    queue.append((edge.source, d + 1))
        return sub

    def find_by_name(self, name: str) -> list[GraphNode]:
        return [n for n in self.nodes.values() if name.lower() in n.name.lower()]

    def to_dict(self) -> dict:
        return {
            "nodes": [{"id": n.id, "kind": n.kind, "file": n.file, "name": n.name}
                      for n in self.nodes.values()],
            "edges": [{"source": e.source, "target": e.target, "relation": e.relation}
                      for e in self.edges],
        }

    def stats(self) -> dict:
        return {"nodes": len(self.nodes), "edges": len(self.edges)}


class GraphBuilder:
    """
    Build a CodeGraph from Python source files.
    For other languages, falls back to file-level import edges.
    """

    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self.graph = CodeGraph()
        log.info(f"GraphBuilder initialised at {self.root}")

    def build(self, files: list[str]) -> CodeGraph:
        log.phase("Graph Build")
        for rel_path in files:
            path = self.root / rel_path
            if path.suffix == ".py":
                self._process_python(path, rel_path)
            else:
                self._process_generic(path, rel_path)

        log.info(f"Graph built: {self.graph.stats()}")
        return self.graph

    def _process_python(self, path: Path, rel_path: str):
        try:
            source = path.read_text(errors="replace")
            tree = ast.parse(source)
        except (OSError, SyntaxError):
            return

        file_id = f"file::{rel_path}"
        self.graph.add_node(GraphNode(id=file_id, kind="file",
                                      file=rel_path, name=rel_path))

        # Collect definitions and imports
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                fn_id = f"{rel_path}::{node.name}"
                self.graph.add_node(GraphNode(
                    id=fn_id, kind="function", file=rel_path, name=node.name,
                    lines=(node.lineno, getattr(node, "end_lineno", node.lineno))
                ))
                self.graph.add_edge(GraphEdge(file_id, fn_id, "defines"))
                # Scan for calls within this function
                for child in ast.walk(node):
                    if isinstance(child, ast.Call):
                        callee = self._extract_callee(child)
                        if callee:
                            self.graph.add_edge(GraphEdge(fn_id, callee, "calls"))

            elif isinstance(node, ast.ClassDef):
                cls_id = f"{rel_path}::{node.name}"
                self.graph.add_node(GraphNode(id=cls_id, kind="class",
                                              file=rel_path, name=node.name,
                                              lines=(node.lineno,
                                                     getattr(node, "end_lineno", node.lineno))))
                self.graph.add_edge(GraphEdge(file_id, cls_id, "defines"))

            elif isinstance(node, ast.Import):
                for alias in node.names:
                    self.graph.add_edge(GraphEdge(file_id, alias.name, "imports"))

            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    self.graph.add_edge(GraphEdge(file_id, node.module, "imports"))

    def _process_generic(self, path: Path, rel_path: str):
        file_id = f"file::{rel_path}"
        self.graph.add_node(GraphNode(id=file_id, kind="file",
                                      file=rel_path, name=rel_path))

    @staticmethod
    def _extract_callee(call_node: ast.Call) -> Optional[str]:
        func = call_node.func
        if isinstance(func, ast.Name):
            return func.id
        if isinstance(func, ast.Attribute):
            return func.attr
        return None
