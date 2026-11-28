"""
agent/planner.py — Repair plan generation using Gemma 4.
"""
from __future__ import annotations

from src.model.gemma_client import GemmaClient
from src.model.inference import build_repair_plan_prompt
from src.utils.logger import AgentLogger

log = AgentLogger("planner")


class RepairPlanner:
    """
    Generates a structured repair plan from the issue analysis and
    the relevant code retrieved from the repository.
    """

    def __init__(self, model: GemmaClient):
        self.model = model

    def plan(self, issue: dict, root_cause: dict, code_context: str) -> dict:
        """
        Returns a repair plan dict:
        {
          fix_description, target_file, change_type,
          before, after, risk, tests_to_run
        }
        """
        log.phase("Repair Planning")

        prompt = build_repair_plan_prompt(issue, root_cause, code_context)
        raw = self.model.generate(prompt)
        plan = self.model._parse_json(raw)

        if "parse_error" in plan:
            log.warning("Plan parsing failed — using minimal default plan")
            plan = self._fallback_plan(issue, root_cause)

        self._validate_plan(plan)
        log.info(f"Plan: {plan.get('fix_description', '')[:80]} | "
                 f"Risk: {plan.get('risk', 'UNKNOWN')}")
        return plan

    def _fallback_plan(self, issue: dict, root_cause: dict) -> dict:
        return {
            "fix_description": issue.get("expected_fix", "Apply the described fix"),
            "target_file": root_cause.get("root_cause_file",
                                          issue.get("relevant_file", "unknown")),
            "change_type": "modify",
            "before": "",
            "after": "",
            "risk": "MEDIUM",
            "tests_to_run": [],
        }

    @staticmethod
    def _validate_plan(plan: dict):
        for key in ("fix_description", "target_file", "risk"):
            if key not in plan:
                plan[key] = "unknown"
        if "tests_to_run" not in plan:
            plan["tests_to_run"] = []
