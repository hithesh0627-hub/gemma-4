"""
model/gemma_client.py — Gemma 4 inference client with mock mode.

In a live competition environment the harness injects the model endpoint.
Locally, without downloading the checkpoint, mock_mode=True returns
deterministic rule-based responses that allow the full agent pipeline
to be tested end-to-end.
"""
from __future__ import annotations

import json
import re
import time
from typing import Any

from src.utils.logger import AgentLogger
from src.utils.config_loader import get_model_config

log = AgentLogger("gemma_client")


class GemmaClient:
    """
    Thin wrapper around the Gemma 4 instruction-tuned model.

    Live mode:   connects to the harness-injected model endpoint.
    Mock mode:   returns structured deterministic responses for
                 unit testing and local CI without a checkpoint.
    """

    def __init__(self, config: dict | None = None):
        self.cfg = config or get_model_config()
        self.mock_mode: bool = self.cfg.get("mock_mode", True)
        self.model_id: str = self.cfg.get("model_id", "gemma-4-12b-it-qat-w4a16-ct")
        self._call_count = 0
        self._total_tokens = 0

        if not self.mock_mode:
            self._init_live_model()
        else:
            log.info(f"GemmaClient initialised in MOCK mode (model={self.model_id})")

    # ── public interface ────────────────────────────────────────────────────

    def generate(self, prompt: str, system: str = "", max_tokens: int | None = None) -> str:
        """Generate a completion for the given prompt."""
        t0 = time.monotonic()
        self._call_count += 1
        max_new = max_tokens or self.cfg.get("max_new_tokens", 2048)

        if self.mock_mode:
            response = self._mock_generate(prompt, system)
        else:
            response = self._live_generate(prompt, system, max_new)

        elapsed = time.monotonic() - t0
        self._total_tokens += len(response.split())
        log.tool_call("gemma.generate", {"prompt_len": len(prompt)}, response[:80], elapsed)
        return response

    def generate_json(self, prompt: str, system: str = "") -> dict:
        """Generate a completion and parse it as JSON."""
        raw = self.generate(prompt, system)
        return self._parse_json(raw)

    @property
    def stats(self) -> dict:
        return {"calls": self._call_count, "total_tokens_approx": self._total_tokens}

    # ── live model ──────────────────────────────────────────────────────────

    def _init_live_model(self):
        """
        Initialise live inference.
        The competition harness is expected to inject the model endpoint.
        For local Apple Silicon inference, llama.cpp / MLX would be used.
        """
        try:
            # Attempt harness-provided interface first
            import kaggle_harness  # type: ignore
            self._harness = kaggle_harness.get_model(self.model_id)
            log.info(f"Live model loaded via kaggle_harness: {self.model_id}")
        except ImportError:
            log.warning("kaggle_harness not available — falling back to mock mode")
            self.mock_mode = True

    def _live_generate(self, prompt: str, system: str, max_tokens: int) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        response = self._harness.chat(messages, max_new_tokens=max_tokens,
                                      temperature=self.cfg.get("temperature", 0.1))
        return response.get("content", "")

    # ── mock model ──────────────────────────────────────────────────────────

    def _mock_generate(self, prompt: str, system: str) -> str:
        """
        Rule-based mock that returns structured responses matching what
        the real model would produce for each agent phase.
        Enables full pipeline testing without a live checkpoint.
        """
        p = prompt.lower()

        # Issue analysis prompt
        if "issue type" in p or "issue_type" in p or "analyze" in p and "issue" in p:
            return json.dumps({
                "issue_type": "BUG",
                "language": "python",
                "affected_functionality": "data processing",
                "suspected_files": ["src/main.py", "utils/helpers.py"],
                "error_symptoms": ["ZeroDivisionError", "empty list"],
                "root_cause_hypotheses": [
                    "Missing guard clause for empty input",
                    "Incorrect boundary condition in loop"
                ],
                "required_investigation": ["Read the function implementation", "Check callers"],
                "validation_strategy": "Run pytest tests/ -v"
            }, indent=2)

        # Repository exploration
        if "repository" in p or "files" in p or "explore" in p:
            return json.dumps({
                "relevant_files": ["src/main.py", "utils/helpers.py", "tests/test_main.py"],
                "root_cause_file": "utils/helpers.py",
                "root_cause_function": "calculate_average",
                "confidence": 0.9
            }, indent=2)

        # Repair plan
        if "repair" in p or "fix" in p or "plan" in p:
            return json.dumps({
                "fix_description": "Add empty list guard before division",
                "target_file": "utils/helpers.py",
                "change_type": "modify",
                "before": "    return sum(numbers) / len(numbers)",
                "after": "    if not numbers:\n        return 0.0\n    return sum(numbers) / len(numbers)",
                "risk": "LOW",
                "tests_to_run": ["tests/test_helpers.py"]
            }, indent=2)

        # Code review / verification
        if "review" in p or "diff" in p or "verify" in p:
            return json.dumps({
                "verdict": "SUBMIT",
                "issues": [],
                "minimality": "PASS",
                "correctness": "PASS"
            }, indent=2)

        # Default
        return json.dumps({"response": "Task completed successfully.", "status": "ok"})

    # ── helpers ─────────────────────────────────────────────────────────────

    @staticmethod
    def _parse_json(text: str) -> dict:
        """Extract JSON from model output (may be wrapped in markdown fences)."""
        # Strip markdown code fences
        text = re.sub(r"```(?:json)?\s*", "", text).strip().rstrip("`")
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # Try to find a JSON object in the text
            m = re.search(r"\{[\s\S]*\}", text)
            if m:
                try:
                    return json.loads(m.group())
                except json.JSONDecodeError:
                    pass
        return {"raw_response": text, "parse_error": True}
