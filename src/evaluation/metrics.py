"""
evaluation/metrics.py — Metric calculations for the agent evaluation.
"""
from __future__ import annotations

import math
from typing import Any


def pass_rate(results: list[dict]) -> float:
    """PASS_RATE = Passed / Total × 100"""
    total = len(results)
    if total == 0:
        return 0.0
    passed = sum(1 for r in results if r.get("outcome") == "PASS")
    return round(passed / total * 100, 2)


def issue_resolution_rate(results: list[dict]) -> float:
    return pass_rate(results)


def test_pass_rate(results: list[dict]) -> float:
    total = len(results)
    if total == 0:
        return 0.0
    passed = sum(1 for r in results
                 if r.get("outcome") == "PASS" and r.get("test_output", ""))
    return round(passed / total * 100, 2)


def avg_tool_calls(results: list[dict]) -> float:
    if not results:
        return 0.0
    return round(sum(r.get("tool_calls", 0) for r in results) / len(results), 2)


def avg_elapsed(results: list[dict]) -> float:
    if not results:
        return 0.0
    return round(sum(r.get("elapsed_s", 0) for r in results) / len(results), 3)


def avg_attempts(results: list[dict]) -> float:
    if not results:
        return 0.0
    return round(sum(r.get("attempts", 1) for r in results) / len(results), 2)


def avg_patch_size(results: list[dict]) -> dict:
    patches = [r.get("patch_summary", {}) for r in results if r.get("patch_summary")]
    if not patches:
        return {"avg_lines_added": 0, "avg_lines_removed": 0}
    return {
        "avg_lines_added": round(
            sum(p.get("lines_added", 0) for p in patches) / len(patches), 1),
        "avg_lines_removed": round(
            sum(p.get("lines_removed", 0) for p in patches) / len(patches), 1),
    }


def compute_all(results: list[dict]) -> dict:
    """Compute the full metric set for a list of results."""
    return {
        "total_tasks": len(results),
        "passed": sum(1 for r in results if r.get("outcome") == "PASS"),
        "failed": sum(1 for r in results if r.get("outcome") == "FAIL"),
        "pass_rate_pct": pass_rate(results),
        "issue_resolution_rate_pct": issue_resolution_rate(results),
        "avg_tool_calls": avg_tool_calls(results),
        "avg_elapsed_s": avg_elapsed(results),
        "avg_repair_attempts": avg_attempts(results),
        "patch_size": avg_patch_size(results),
    }
