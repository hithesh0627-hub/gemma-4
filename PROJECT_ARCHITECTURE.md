# Gemma 4 Developer Agent — Project Architecture

## Overview

This project implements a **Graph-Assisted Autonomous Software Engineering Agent** using the pretrained `gemma-4-12b-it-qat-w4a16-ct` model. The agent resolves software issues autonomously through structured reasoning, repository intelligence, and test-driven patch verification — without any model training or fine-tuning.

---

## System Architecture

```mermaid
flowchart TD
    A([ISSUE INPUT]) --> B[Issue Understanding Agent]
    B --> C{Ambiguous?}
    C -- Yes --> B
    C -- No --> D[Repository Navigation Engine]
    D --> E[Code Graph Analyzer]
    E --> F[Semantic Code Retrieval]
    F --> G[Root-Cause Analysis]
    G --> H[Solution Planning]
    H --> I[Code Implementation]
    I --> J[Test Validation]
    J --> K{Tests Pass?}
    K -- No, attempts < max --> G
    K -- No, max reached --> L[Patch Verification]
    K -- Yes --> L
    L --> M{Diff Clean?}
    M -- No --> I
    M -- Yes --> N([SUBMIT PATCH])
```

---

## Component Descriptions

### 1. Issue Understanding Agent
- Parses and interprets the issue description
- Extracts: expected behavior, actual behavior, reproduction steps, affected components
- Produces a structured issue summary for downstream components

### 2. Repository Navigation Engine
- Inspects directory structure via `run_command` and `read_file`
- Discovers relevant source files, test files, configuration files
- Builds a local map of the repository layout

### 3. Code Graph Analyzer
- Uses `get_code_neighbors` and `get_code_subgraph` when available
- Traces call relationships and import dependencies
- Identifies transitive impact of potential changes

### 4. Semantic Code Retrieval
- Uses `search_similar_code` to find relevant code passages
- Augments file discovery with embedding-based similarity
- Prioritizes most relevant context for the LLM

### 5. Root-Cause Analysis
- Correlates issue symptoms with discovered code
- Distinguishes root causes from downstream symptoms
- Produces a root-cause hypothesis with supporting evidence

### 6. Solution Planning
- Selects the minimal set of file modifications
- Defines acceptance criteria (which tests must pass)
- Plans the implementation steps

### 7. Code Implementation
- Applies targeted edits preserving coding conventions
- Avoids unrelated refactoring
- Writes changes via `write_file`

### 8. Test Validation
- Runs targeted tests via `run_command`
- Runs regression suite to detect regressions
- Analyzes failures and feeds back to Root-Cause Analysis

### 9. Patch Verification
- Inspects the final diff
- Removes unrelated changes
- Confirms the patch is minimal and correct

### 10. Submission
- Calls `submit_patch()` to finalize

---

## Primary Workflow

```
ISSUE → UNDERSTAND → EXPLORE → ANALYZE → PLAN → IMPLEMENT → TEST → REVIEW → SUBMIT
```

Each step has a bounded iteration budget. The repair loop (ANALYZE → IMPLEMENT → TEST) is capped at **5 iterations** to prevent runaway execution.

---

## Agent Configuration

| Property | Value |
|----------|-------|
| Base model | `gemma-4-12b-it-qat-w4a16-ct` |
| Architecture | Single orchestrating agent |
| Sub-agents | None (single agent per official harness) |
| Max tool calls | 50 per task |
| Repair loop limit | 5 iterations |
| Skills | 4 (repo_navigation, dependency_analysis, test_driven_repair, patch_verification) |

---

## File Structure

```
gemma/
├── docs/                        # Documentation
│   ├── environment_audit.md
│   ├── competition_specification.md
│   ├── resource_inventory.md
│   └── system_design.md
├── training/data/               # Datasets
│   ├── development_tasks.jsonl
│   ├── evaluation_tasks.jsonl
│   └── DATASET_README.md
├── submission/                  # Competition submission
│   ├── agent.yaml
│   ├── configs/sampling.yaml
│   ├── prompts/
│   └── skills/
├── evaluation/                  # Evaluation results
│   ├── results/
│   ├── experiment_results.csv
│   └── benchmark_summary.json
├── reports/                     # Research reports
│   ├── FINAL_PROJECT_REPORT.md
│   └── optimization_analysis.md
├── PROJECT_ARCHITECTURE.md      ← this file
├── README.md
├── IMPLEMENTATION_STATUS.md
├── EXPERIMENT_LOG.md
├── FINAL_SUBMISSION_CHECKLIST.md
└── submission.zip
```

---

## Design Principles

1. **No training** — pretrained instruction-tuned checkpoint used directly
2. **Minimal footprint** — targeted patches, not rewrites
3. **Bounded execution** — hard limits on tool calls and repair iterations
4. **Graph-first exploration** — use graph tools when available, file inspection as fallback
5. **Test-driven validation** — no patch submitted without test confirmation
6. **Graceful degradation** — works even when graph tools are unavailable
