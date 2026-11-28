"""
evaluation/experiment_runner.py — Runs all 4 experiments and saves results.
"""
from __future__ import annotations

import csv
import json
import time
from pathlib import Path

from src.model.gemma_client import GemmaClient
from src.agent.orchestrator import AgentOrchestrator
from src.evaluation.metrics import compute_all
from src.utils.logger import AgentLogger
from src.utils.config_loader import get_model_config, get_eval_config

log = AgentLogger("experiment_runner")

CONFIG_MAP = {
    "A_baseline": "A",
    "B_structured": "B",
    "C_graph_assisted": "C",
    "D_complete_agent": "D",
}


class ExperimentRunner:
    def __init__(self, task_file: str | Path, results_dir: str | Path,
                 repo_root: str | Path | None = None):
        self.task_file = Path(task_file)
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(parents=True, exist_ok=True)
        self.repo_root = Path(repo_root) if repo_root else Path("/tmp/agent_repo")
        self.model_cfg = get_model_config()
        self.eval_cfg = get_eval_config()

    def load_tasks(self) -> list[dict]:
        tasks = []
        with open(self.task_file) as f:
            for line in f:
                line = line.strip()
                if line:
                    tasks.append(json.loads(line))
        max_t = self.eval_cfg.get("max_tasks", 15)
        return tasks[:max_t]

    def run_all(self) -> dict:
        tasks = self.load_tasks()
        log.info(f"Loaded {len(tasks)} tasks from {self.task_file}")

        all_summary = {}
        all_rows = []

        for exp_name, config_char in CONFIG_MAP.items():
            log.info(f"\n{'='*60}\nRunning experiment: {exp_name}\n{'='*60}")
            model = GemmaClient(self.model_cfg)
            orchestrator = AgentOrchestrator(
                model=model,
                root=self.repo_root,
                config=config_char,
            )

            exp_results = []
            for task in tasks:
                orchestrator._tool_calls = 0   # reset per task
                result = orchestrator.solve(task)
                result["experiment"] = exp_name
                exp_results.append(result)

                # Save per-task JSON
                out_path = self.results_dir / f"{exp_name}_{task['task_id']}.json"
                with open(out_path, "w") as f:
                    json.dump(result, f, indent=2)

            metrics = compute_all(exp_results)
            all_summary[exp_name] = metrics
            all_rows.extend(exp_results)

            log.info(f"Experiment {exp_name}: "
                     f"PASS={metrics['passed']}/{metrics['total_tasks']} "
                     f"({metrics['pass_rate_pct']}%)")

        # Write CSV
        self._write_csv(all_rows)

        # Write summary JSON
        summary = {
            "run_date": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "model": self.model_cfg.get("model_id"),
            "tasks": len(tasks),
            "experiments": all_summary,
            "overall_best": max(all_summary,
                                key=lambda k: all_summary[k]["pass_rate_pct"]),
        }
        summary_path = self.results_dir.parent / "experiment_summary.json"
        with open(summary_path, "w") as f:
            json.dump(summary, f, indent=2)

        log.info(f"Summary written to {summary_path}")
        return summary

    def _write_csv(self, rows: list[dict]):
        csv_path = self.results_dir.parent / "experiment_results.csv"
        if not rows:
            return
        fieldnames = ["task_id", "experiment", "config", "language", "category",
                      "outcome", "attempts", "tool_calls", "elapsed_s",
                      "root_cause_identified", "files_modified",
                      "failure_reason"]
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: row.get(k, "") for k in fieldnames})
        log.info(f"CSV written to {csv_path}")
