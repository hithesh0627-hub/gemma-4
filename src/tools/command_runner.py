"""
tools/command_runner.py — Safe subprocess executor for test running and git ops.
"""
from __future__ import annotations

import os
import shlex
import subprocess
import time
from pathlib import Path
from typing import Optional

from src.utils.logger import AgentLogger

log = AgentLogger("command_runner")

SAFE_PREFIXES = (
    "python", "pytest", "python3", "node", "npm", "npx",
    "git diff", "git status", "find ", "ls ", "cat ",
    "grep ", "head ", "tail ", "wc ", "diff ",
)


class CommandRunner:
    """
    Execute shell commands inside a repository directory.
    Enforces a whitelist of safe command prefixes in strict mode.
    """

    def __init__(self, cwd: str | Path, timeout: int = 60, strict: bool = False):
        self.cwd = Path(cwd).resolve()
        self.timeout = timeout
        self.strict = strict

    def run(self, cmd: str, timeout: Optional[int] = None) -> dict:
        """
        Run a shell command.
        Returns: {stdout, stderr, returncode, elapsed_s, cmd}
        """
        if self.strict and not self._is_safe(cmd):
            return {"stdout": "", "stderr": f"Command not allowed: {cmd}",
                    "returncode": -1, "elapsed_s": 0, "cmd": cmd}

        t0 = time.monotonic()
        try:
            proc = subprocess.run(
                cmd, shell=True, capture_output=True, text=True,
                cwd=self.cwd, timeout=timeout or self.timeout,
                env={**os.environ, "PYTHONPATH": str(self.cwd)}
            )
            elapsed = round(time.monotonic() - t0, 3)
            result = {
                "stdout": proc.stdout[:8000],
                "stderr": proc.stderr[:2000],
                "returncode": proc.returncode,
                "elapsed_s": elapsed,
                "cmd": cmd,
            }
        except subprocess.TimeoutExpired:
            elapsed = round(time.monotonic() - t0, 3)
            result = {
                "stdout": "", "stderr": f"TIMEOUT after {timeout or self.timeout}s",
                "returncode": -1, "elapsed_s": elapsed, "cmd": cmd,
            }
        except Exception as e:
            result = {"stdout": "", "stderr": str(e), "returncode": -1,
                      "elapsed_s": 0, "cmd": cmd}

        log.tool_call("run_command", {"cmd": cmd[:60]},
                      result["returncode"], result["elapsed_s"])
        return result

    def run_tests(self, test_path: str = "tests/", extra_args: str = "-v -x --timeout=30") -> dict:
        """Run pytest and parse results."""
        result = self.run(f"python3 -m pytest {test_path} {extra_args} 2>&1")
        result["passed"] = "passed" in result["stdout"].lower()
        result["test_summary"] = self._parse_pytest_summary(result["stdout"])
        return result

    def git_diff(self) -> str:
        """Return the current git diff."""
        r = self.run("git diff")
        return r["stdout"] if r["returncode"] == 0 else ""

    @staticmethod
    def _is_safe(cmd: str) -> bool:
        cmd_lower = cmd.strip().lower()
        return any(cmd_lower.startswith(p) for p in SAFE_PREFIXES)

    @staticmethod
    def _parse_pytest_summary(output: str) -> dict:
        import re
        m = re.search(r"(\d+) passed(?:,\s*(\d+) failed)?(?:,\s*(\d+) error)?", output)
        if m:
            return {
                "passed": int(m.group(1) or 0),
                "failed": int(m.group(2) or 0),
                "errors": int(m.group(3) or 0),
            }
        if "FAILED" in output:
            return {"passed": 0, "failed": 1, "errors": 0}
        return {"passed": 0, "failed": 0, "errors": 0}
