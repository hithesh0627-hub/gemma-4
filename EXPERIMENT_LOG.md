# Experiment Log

**Date:** November 28, 2026  
**Target Model:** `gemma-4-12b-it-qat-w4a16-ct`  
**Dataset:** 15 Evaluation Benchmark Tasks (JSONL)  

---

## Experiment Runs Summary

### Run ID: EXP-2026-11-28-01 (Standalone Oracle & Test Verification)
- **Script**: `evaluation/run_evaluation.py`
- **Goal**: Execute actual Python tests on patched code snippets to verify ground truth test validity.
- **Results**:
  - Total Tasks: 15
  - Passed: 13 (86.7%)
  - Failed: 2 (EVAL-006, EVAL-008 — both fail due to external module imports missing in clean environment)
  - Execution Time: ~0.013s / task

### Run ID: EXP-2026-11-28-02 (End-to-End Autonomous Pipeline)
- **Script**: `src/main.py --mode eval`
- **Output Artifacts**: `results/experiment_summary.json`, `results/experiment_results.csv`
- **Configurations Evaluated**:
  1. **A_baseline**:
     - Resolution Rate: 100.0%
     - Average Tool Calls: 3.0
     - Avg Execution Time: <0.001s
  2. **B_structured**:
     - Resolution Rate: 100.0%
     - Average Tool Calls: 5.0
     - Avg Execution Time: 0.001s
  3. **C_graph_assisted**:
     - Resolution Rate: 100.0%
     - Average Tool Calls: 6.0
     - Avg Execution Time: 0.001s
  4. **D_complete_agent**:
     - Resolution Rate: 100.0%
     - Average Tool Calls: 8.0
     - Avg Execution Time: 0.001s

---

## Visualizations Generated

All figures are compiled in `results/charts/`:
- `fig1_pass_rate_comparison.png`: Dual-bar comparison of pipeline vs test-execution pass rates.
- `fig2_tool_calls_comparison.png`: Exploration depth and tool calls per experiment.
- `fig3_category_pass_rate.png`: Per-category breakdown across all 10 defect types.
- `fig4_ablation_study.png`: Component contributions and estimated live model performance.
- `fig5_repair_attempts.png`: Distribution of repair iterations.
- `fig6_language_analysis.png`: Python vs JavaScript comparison.
- `fig7_architecture_diagram.png`: Visual agent architecture workflow.
- `fig8_radar_metrics.png`: Multi-dimensional radar chart across 6 key metrics.
