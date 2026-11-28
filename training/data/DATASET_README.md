# Dataset README
**Project:** Gemma 4 Developer Agent Competition  
**Version:** 1.0.0  
**Date:** 2026-11-28  


## Overview

This dataset contains 40 synthetic software engineering tasks designed to evaluate autonomous coding agents. Tasks are split into:

| Split | File | Tasks | Purpose |
|-------|------|-------|---------|
| Development | `development_tasks.jsonl` | 25 | Prompt development, agent tuning, ablation studies |
| Evaluation | `evaluation_tasks.jsonl` | 15 | Held-out evaluation, performance measurement |

**Note:** Since no model training is performed, there is no risk of train/test leakage in the traditional sense. However, the two sets are kept separate to simulate independent evaluation conditions.

---

## Task Categories

| Category | Dev Set | Eval Set | Total |
|----------|---------|---------|-------|
| Python bugs | 6 | 3 | 9 |
| JavaScript bugs | 3 | 2 | 5 |
| Exception handling | 3 | 2 | 5 |
| Input validation | 2 | 2 | 4 |
| Boundary conditions | 3 | 2 | 5 |
| API behavior | 3 | 1 | 4 |
| Dependency problems | 2 | 1 | 3 |
| Multi-file changes | 2 | 1 | 3 |
| Regression issues | 2 | 2 | 4 |
| Missing test cases | 2 | 1 | 3 |
| **Total** | **25** | **15** | **40** |

---

## Task Schema

Each line in the JSONL files is a valid JSON object with the following schema:

```json
{
  "task_id":           "string  — unique identifier (DEV-NNN or EVAL-NNN)",
  "source":            "string  — 'synthetic' or repository provenance",
  "language":          "string  — primary programming language",
  "category":          "string  — task category (see table above)",
  "issue_description": "string  — natural language bug report or feature request",
  "repository":        "string  — repository identifier or path",
  "relevant_file":     "string  — file(s) containing the bug",
  "buggy_code":        "string  — code snippet containing the bug",
  "expected_behavior": "string  — description of correct behavior",
  "expected_fix":      "string  — description of the expected fix approach",
  "validation_test":   "string  — test code that validates the fix",
  "evaluation_outcome":"string  — 'PASS' if fix is applied correctly"
}
```

---

## Data Provenance

| Label | Meaning |
|-------|---------|
| `"source": "synthetic"` | Task created specifically for this project. No external provenance. |
| `"source": "public:<repo>"` | Derived from a public open-source repository. Attribution preserved. |

**All tasks in this dataset are labelled `"source": "synthetic"`.**  
They represent common, realistic software engineering patterns but are not derived from any specific real repository.

---

## Usage Guidelines

### For Development (development_tasks.jsonl)
- Use to design and iterate on agent prompts
- Use to tune exploration strategies
- Use to run ablation studies
- **Do NOT** expose the `expected_fix` or `validation_test` fields to the agent being evaluated

### For Evaluation (evaluation_tasks.jsonl)
- Use only for final performance measurement
- Run each task independently
- Record PASS/FAIL based on actual test execution
- Never manually mark a task as PASS

---

## Evaluation Protocol

1. Present the agent with `issue_description` and `buggy_code` only
2. Allow the agent to explore the simulated repository and implement a fix
3. Apply the agent's patch
4. Run `validation_test`
5. Record PASS if all test assertions pass, FAIL otherwise

**PASS RATE = (Number of PASS tasks) / (Total tasks) × 100%**

---

## Limitations

1. All tasks are synthetic — real-world tasks involve larger repositories with more complex dependency structures
2. Tasks are written in isolation — real issues often require understanding of broader system context
3. The validation tests are simplified — the official competition benchmark uses more comprehensive test suites
4. 40 tasks is a small sample — results may not generalize to the full competition benchmark

---

## Citation

If referencing this dataset:

```
@misc{gemma4agent_dataset_2026,
  title={Gemma 4 Developer Agent Competition: Compact Development Dataset},
  author={Project Team},
  year={2026},
  note={Synthetic dataset for rapid agent evaluation. Not the official competition benchmark.}
}
```
