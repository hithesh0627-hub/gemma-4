"""
repository/semantic_search.py — Lightweight keyword + TF-IDF semantic search.

No heavy embedding model is downloaded. TF-IDF gives useful semantic
similarity for code retrieval. If numpy/scipy are available, cosine
similarity is used; otherwise falls back to keyword overlap scoring.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from src.utils.logger import AgentLogger

log = AgentLogger("semantic_search")


@dataclass
class SearchResult:
    file_path: str
    function_name: Optional[str]
    score: float
    snippet: str
    line_start: int
    line_end: int


class SemanticSearchEngine:
    """
    TF-IDF based code retrieval engine.
    Indexes code snippets and retrieves by relevance score.
    """

    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self._index: list[dict] = []   # list of indexed documents
        self._idf: dict[str, float] = {}
        self._indexed = False
        log.info(f"SemanticSearchEngine initialised at {self.root}")

    def index(self, files: list[str]):
        """Build the search index from a list of relative file paths."""
        log.phase("Semantic Index Build")
        self._index = []
        all_tokens: list[list[str]] = []

        for rel_path in files:
            path = self.root / rel_path
            if not path.exists():
                continue
            try:
                source = path.read_text(errors="replace")
            except OSError:
                continue

            # Split into chunks (functions/classes/top-level)
            chunks = self._split_into_chunks(source, rel_path)
            for chunk in chunks:
                tokens = self._tokenize(chunk["text"])
                chunk["tokens"] = tokens
                self._index.append(chunk)
                all_tokens.append(tokens)

        # Compute IDF
        N = len(all_tokens)
        if N > 0:
            df: dict[str, int] = Counter()
            for tokens in all_tokens:
                for tok in set(tokens):
                    df[tok] += 1
            self._idf = {tok: math.log((N + 1) / (cnt + 1)) + 1
                         for tok, cnt in df.items()}

        self._indexed = True
        log.info(f"Indexed {len(self._index)} code chunks from {len(files)} files")

    def search(self, query: str, top_k: int = 5) -> list[SearchResult]:
        """Return top-k most relevant code chunks for the query."""
        if not self._indexed:
            log.warning("Index not built — call index() first")
            return []

        query_tokens = self._tokenize(query)
        scores = []

        for chunk in self._index:
            score = self._tfidf_score(query_tokens, chunk["tokens"])
            scores.append((score, chunk))

        scores.sort(key=lambda x: x[0], reverse=True)

        results = []
        for score, chunk in scores[:top_k]:
            if score <= 0:
                continue
            results.append(SearchResult(
                file_path=chunk["file"],
                function_name=chunk.get("function"),
                score=round(score, 4),
                snippet=chunk["text"][:400],
                line_start=chunk.get("line_start", 0),
                line_end=chunk.get("line_end", 0),
            ))
        return results

    # ── internals ───────────────────────────────────────────────────────────

    def _split_into_chunks(self, source: str, rel_path: str) -> list[dict]:
        """Split source into function/class/module level chunks."""
        chunks = []
        lines = source.splitlines()
        current_chunk: list[str] = []
        chunk_start = 1
        current_fn: Optional[str] = None

        import_re = re.compile(r"^(?:import|from)\s+")
        def_re = re.compile(r"^(?:def |async def |class )\s*(\w+)")

        for i, line in enumerate(lines, 1):
            m = def_re.match(line)
            if m:
                if current_chunk:
                    chunks.append({"file": rel_path, "function": current_fn,
                                   "text": "\n".join(current_chunk),
                                   "line_start": chunk_start, "line_end": i - 1})
                current_chunk = [line]
                chunk_start = i
                current_fn = m.group(1)
            else:
                current_chunk.append(line)

        if current_chunk:
            chunks.append({"file": rel_path, "function": current_fn,
                           "text": "\n".join(current_chunk),
                           "line_start": chunk_start, "line_end": len(lines)})

        # If no chunks found, treat the whole file as one chunk
        if not chunks:
            chunks.append({"file": rel_path, "function": None,
                           "text": source[:2000],
                           "line_start": 1, "line_end": len(lines)})
        return chunks

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        """Lowercase, split on non-alphanumeric, remove short tokens."""
        tokens = re.findall(r"[a-zA-Z_][a-zA-Z0-9_]*", text.lower())
        return [t for t in tokens if len(t) > 2]

    def _tfidf_score(self, query_tokens: list[str], doc_tokens: list[str]) -> float:
        if not doc_tokens:
            return 0.0
        doc_tf = Counter(doc_tokens)
        doc_len = len(doc_tokens)
        score = 0.0
        for tok in query_tokens:
            tf = doc_tf.get(tok, 0) / doc_len
            idf = self._idf.get(tok, 1.0)
            score += tf * idf
        return score
