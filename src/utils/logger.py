"""
utils/logger.py — Structured logger for the Gemma 4 SWE agent.
"""
import logging
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Any, Optional


LOG_DIR = Path(__file__).resolve().parents[2] / "results" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)


def _get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.DEBUG)
    fmt = logging.Formatter("[%(asctime)s] %(levelname)-8s %(name)s — %(message)s",
                            datefmt="%H:%M:%S")
    ch = logging.StreamHandler()
    ch.setFormatter(fmt)
    logger.addHandler(ch)
    log_file = LOG_DIR / f"agent_{datetime.now():%Y%m%d}.log"
    fh = logging.FileHandler(log_file)
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    return logger


class AgentLogger:
    """
    Structured logger that emits both human-readable console output and
    machine-readable JSONL event records for experiment tracking.
    """

    def __init__(self, name: str, experiment_id: Optional[str] = None):
        self._log = _get_logger(name)
        self.experiment_id = experiment_id or "default"
        self._events: list[dict] = []
        self._start_time = time.monotonic()
        self._jsonl_path = LOG_DIR / f"{self.experiment_id}.jsonl"

    # ── convenience wrappers ────────────────────────────────────────────────

    def info(self, msg: str, **kw): self._log.info(msg); self._emit("INFO", msg, kw)
    def debug(self, msg: str, **kw): self._log.debug(msg); self._emit("DEBUG", msg, kw)
    def warning(self, msg: str, **kw): self._log.warning(msg); self._emit("WARN", msg, kw)
    def error(self, msg: str, **kw): self._log.error(msg); self._emit("ERROR", msg, kw)

    def tool_call(self, tool: str, args: dict, result: Any, elapsed: float):
        self._log.debug(f"[TOOL] {tool}({args}) → {str(result)[:80]} ({elapsed:.3f}s)")
        self._emit("TOOL", tool, {"args": args, "elapsed_s": elapsed,
                                  "result_len": len(str(result))})

    def phase(self, name: str):
        elapsed = time.monotonic() - self._start_time
        self._log.info(f"{'='*20} PHASE: {name} (t+{elapsed:.1f}s) {'='*20}")
        self._emit("PHASE", name, {"elapsed_s": round(elapsed, 2)})

    def task_result(self, task_id: str, outcome: str, **kw):
        self._log.info(f"[RESULT] {task_id}: {outcome}")
        self._emit("RESULT", outcome, {"task_id": task_id, **kw})

    # ── internals ───────────────────────────────────────────────────────────

    def _emit(self, level: str, message: str, payload: dict):
        event = {
            "ts": datetime.utcnow().isoformat(),
            "experiment": self.experiment_id,
            "level": level,
            "message": message,
            "payload": payload,
        }
        self._events.append(event)
        with open(self._jsonl_path, "a") as f:
            f.write(json.dumps(event) + "\n")

    def get_events(self) -> list[dict]:
        return list(self._events)

    def elapsed(self) -> float:
        return round(time.monotonic() - self._start_time, 3)
