"""
main.py — Entry point for the Gemma 4 Autonomous Software Engineering Agent.

Usage:
    python src/main.py --mode eval
    python src/main.py --mode solve --task-file data/evaluation_tasks.jsonl
    python src/main.py --mode single --issue "Bug description here"
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.model.gemma_client import GemmaClient
from src.agent.orchestrator import AgentOrchestrator
from src.evaluation.experiment_runner import ExperimentRunner
from src.utils.logger import AgentLogger
from src.utils.config_loader import get_model_config

log = AgentLogger("main")


def cmd_eval(args):
    """Run all 4 experiments on the evaluation dataset."""
    runner = ExperimentRunner(
        task_file=ROOT / "training/data/evaluation_tasks.jsonl",
        results_dir=ROOT / "results/metrics",
        repo_root=ROOT / "data/sample_repositories",
    )
    summary = runner.run_all()
    print("\n=== EXPERIMENT SUMMARY ===")
    for exp, m in summary["experiments"].items():
        print(f"  {exp:25s}  PASS={m['passed']}/{m['total_tasks']}  "
              f"({m['pass_rate_pct']}%)  "
              f"avg_time={m['avg_elapsed_s']}s")
    print(f"\nBest config: {summary['overall_best']}")


def cmd_solve(args):
    """Solve a single task JSONL file."""
    model = GemmaClient(get_model_config())
    orchestrator = AgentOrchestrator(model=model,
                                     root=args.repo or ROOT / "data/sample_repositories",
                                     config=args.config)
    with open(args.task_file) as f:
        for line in f:
            task = json.loads(line.strip())
            result = orchestrator.solve(task)
            print(json.dumps(result, indent=2))


def cmd_single(args):
    """Solve a one-off issue description."""
    task = {
        "task_id": "ad-hoc",
        "issue_title": args.issue[:80],
        "issue_description": args.issue,
        "language": args.language or "python",
        "relevant_file": args.file or "",
    }
    model = GemmaClient(get_model_config())
    orchestrator = AgentOrchestrator(model=model,
                                     root=args.repo or ".",
                                     config=args.config)
    result = orchestrator.solve(task)
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(description="Gemma 4 SWE Agent")
    parser.add_argument("--mode", choices=["eval", "solve", "single"],
                        default="eval", help="Execution mode")
    parser.add_argument("--task-file", help="Path to JSONL task file (solve mode)")
    parser.add_argument("--issue", help="Issue description (single mode)")
    parser.add_argument("--repo", help="Repository root path")
    parser.add_argument("--config", default="D",
                        choices=["A", "B", "C", "D"],
                        help="Experiment config (A/B/C/D)")
    parser.add_argument("--language", default="python", help="Programming language")
    parser.add_argument("--file", help="Target file (single mode)")
    args = parser.parse_args()

    if args.mode == "eval":
        cmd_eval(args)
    elif args.mode == "solve":
        if not args.task_file:
            parser.error("--task-file required for solve mode")
        cmd_solve(args)
    elif args.mode == "single":
        if not args.issue:
            parser.error("--issue required for single mode")
        cmd_single(args)


if __name__ == "__main__":
    main()
