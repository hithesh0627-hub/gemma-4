"""
agent/repair_agent.py — Code repair engine: reads, edits, retries.
"""
from __future__ import annotations

import time
from pathlib import Path

from src.model.gemma_client import GemmaClient
from src.model.inference import build_code_repair_prompt, build_review_prompt
from src.tools.file_reader import FileReader, FileEditor
from src.tools.command_runner import CommandRunner
from src.tools.patch_generator import PatchGenerator
from src.utils.logger import AgentLogger

log = AgentLogger("repair_agent")

MAX_ATTEMPTS = 5


class RepairAgent:
    """
    Applies a repair plan to source code.
    Uses a bounded test-driven repair loop.
    """

    def __init__(self, model: GemmaClient, root: str | Path,
                 max_attempts: int = MAX_ATTEMPTS):
        self.model = model
        self.root = Path(root).resolve()
        self.max_attempts = max_attempts
        self.reader = FileReader(root)
        self.editor = FileEditor(root)
        self.runner = CommandRunner(root)
        self.patcher = PatchGenerator(root)

    def repair(self, plan: dict, issue: dict) -> dict:
        """
        Execute the repair loop.
        Returns a result dict with outcome, patch, test_results, attempts.
        """
        log.phase("Code Repair")
        target = plan.get("target_file", "")
        t0 = time.monotonic()
        backup = self.reader.read(target) if target else ""
        attempt = 0
        last_test_output = ""
        patch = ""

        while attempt < self.max_attempts:
            attempt += 1
            log.info(f"Repair attempt {attempt}/{self.max_attempts} — file: {target}")

            # 1. Read current file
            current_content = self.reader.read(target)
            if current_content.startswith("# ERROR"):
                log.warning(f"Cannot read {target} — skipping repair")
                break

            # 2. Generate repaired code
            prompt = build_code_repair_prompt(plan, current_content)
            repaired = self.model.generate(prompt)

            # Strip markdown fences from model output
            repaired = self._strip_fences(repaired)

            if not repaired or repaired.startswith("# ERROR"):
                log.warning("Model returned empty/error repair — skipping")
                break

            # 3. Write the repaired file
            self.editor.write(target, repaired)

            # 4. Run tests
            test_cmd = self._build_test_command(plan, issue)
            test_result = self.runner.run(test_cmd, timeout=30)
            last_test_output = test_result["stdout"] + test_result["stderr"]

            # 5. Assess result
            if test_result["returncode"] == 0 and "FAIL" not in test_result["stdout"].upper():
                log.info(f"Tests PASSED on attempt {attempt}")
                patch = self.patcher.diff(target, backup, repaired)
                return self._make_result("PASS", patch, last_test_output,
                                        attempt, time.monotonic() - t0)

            log.warning(f"Tests FAILED on attempt {attempt}: "
                        f"{last_test_output[:200]}")
            # Revert and try again on next iteration
            self.editor.revert(target)

        # Exhausted attempts
        patch = self.patcher.diff(target, backup, self.reader.read(target)) if backup else ""
        return self._make_result("FAIL", patch, last_test_output,
                                 attempt, time.monotonic() - t0)

    # ── helpers ─────────────────────────────────────────────────────────────

    @staticmethod
    def _strip_fences(text: str) -> str:
        import re
        text = re.sub(r"```(?:python|javascript|js)?\s*\n?", "", text)
        text = text.rstrip("`").strip()
        return text

    @staticmethod
    def _build_test_command(plan: dict, issue: dict) -> str:
        tests = plan.get("tests_to_run", [])
        if tests:
            return f"python3 -m pytest {' '.join(tests)} -v --tb=short 2>&1"
        # Try to find a test file for the target
        target = plan.get("target_file", "")
        if target:
            basename = Path(target).stem
            return f"python3 -m pytest tests/test_{basename}.py -v --tb=short 2>&1"
        return "python3 -m pytest tests/ -x -v --tb=short 2>&1"

    @staticmethod
    def _make_result(outcome: str, patch: str, test_output: str,
                     attempts: int, elapsed: float) -> dict:
        return {
            "outcome": outcome,
            "patch": patch,
            "test_output": test_output[:2000],
            "attempts": attempts,
            "elapsed_s": round(elapsed, 3),
        }
