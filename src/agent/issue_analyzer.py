"""
agent/issue_analyzer.py — Structured issue parsing using Gemma 4.
"""
from __future__ import annotations

import json
from typing import Any

from src.model.gemma_client import GemmaClient
from src.model.inference import build_issue_analysis_prompt
from src.utils.logger import AgentLogger

log = AgentLogger("issue_analyzer")

REQUIRED_KEYS = {
    "issue_type", "language", "affected_functionality",
    "suspected_files", "error_symptoms", "root_cause_hypotheses",
    "required_investigation", "validation_strategy",
}


class IssueAnalyzer:
    """
    Parses a raw software issue into a structured JSON analysis
    using the Gemma 4 instruction-tuned model.
    """

    def __init__(self, model: GemmaClient):
        self.model = model

    def analyze(self, issue: dict) -> dict:
        """
        Input:  raw issue dict with keys: issue_title, issue_description,
                expected_behavior, error_message (optional).
        Output: structured analysis dict.
        """
        log.phase("Issue Analysis")
        log.info(f"Analyzing: {issue.get('task_id', 'unknown')} — "
                 f"{issue.get('issue_title', issue.get('issue_description', ''))[:60]}")

        prompt = build_issue_analysis_prompt(issue)
        raw = self.model.generate(prompt)

        analysis = self.model._parse_json(raw)
        analysis = self._validate_and_repair(analysis, issue)

        log.info(f"Issue type: {analysis.get('issue_type')} | "
                 f"Language: {analysis.get('language')} | "
                 f"Hypotheses: {len(analysis.get('root_cause_hypotheses', []))}")
        return analysis

    def _validate_and_repair(self, analysis: dict, issue: dict) -> dict:
        """Ensure required keys are present; fill defaults from the issue if missing."""
        if "parse_error" in analysis:
            log.warning("Model returned unparseable JSON — using defaults")
            analysis = {}

        # Fill missing required fields with reasonable defaults
        defaults = {
            "issue_type": "BUG",
            "language": issue.get("language", "python"),
            "affected_functionality": "unknown",
            "suspected_files": [issue.get("relevant_file", "")],
            "error_symptoms": [issue.get("issue_description", "")[:80]],
            "root_cause_hypotheses": ["Inspect relevant files for the described behavior"],
            "required_investigation": ["Read the relevant source file"],
            "validation_strategy": "Run the validation test",
        }
        for key, default in defaults.items():
            if key not in analysis:
                analysis[key] = default

        return analysis
