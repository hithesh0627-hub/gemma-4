"""
model/inference.py — Prompt templates and structured inference helpers.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from src.model.gemma_client import GemmaClient

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts"


def _load_prompt(name: str) -> str:
    path = PROMPTS_DIR / f"{name}.md"
    return path.read_text() if path.exists() else ""


# ── Prompt builders ─────────────────────────────────────────────────────────


def build_issue_analysis_prompt(issue: dict) -> str:
    template = _load_prompt("issue_analysis")
    return f"""{template}

## Issue to Analyze

**Title:** {issue.get('issue_title', issue.get('title', 'Unknown'))}

**Description:**
{issue.get('issue_description', issue.get('description', ''))}

**Expected behavior:** {issue.get('expected_behavior', 'Not specified')}

**Actual behavior / Error:**
{issue.get('error_message', issue.get('actual_behavior', 'Not specified'))}

Produce a JSON analysis with keys:
issue_type, language, affected_functionality, suspected_files,
error_symptoms, root_cause_hypotheses, required_investigation, validation_strategy.
"""


def build_repository_analysis_prompt(issue_summary: dict, file_tree: str) -> str:
    template = _load_prompt("repository_analysis")
    return f"""{template}

## Issue Summary
{_fmt(issue_summary)}

## Repository File Tree
```
{file_tree[:3000]}
```

Identify the most relevant files and the root cause location.
Return JSON: relevant_files (list), root_cause_file, root_cause_function, confidence (0-1).
"""


def build_repair_plan_prompt(issue: dict, root_cause: dict, code_context: str) -> str:
    template = _load_prompt("repair_planning")
    return f"""{template}

## Issue
{issue.get('issue_description', '')}

## Root Cause
File: {root_cause.get('root_cause_file', '')}
Function: {root_cause.get('root_cause_function', '')}

## Relevant Code
```python
{code_context[:2000]}
```

Generate a minimal repair plan as JSON:
fix_description, target_file, change_type, before (exact string), after (replacement),
risk (LOW/MEDIUM/HIGH), tests_to_run (list).
"""


def build_code_repair_prompt(plan: dict, full_file_content: str) -> str:
    template = _load_prompt("code_repair")
    return f"""{template}

## Repair Plan
{_fmt(plan)}

## Full File Content
```python
{full_file_content[:4000]}
```

Apply the fix. Return ONLY the complete corrected file content.
Do not include any explanation outside the code block.
"""


def build_review_prompt(diff: str, issue: str, tests_output: str) -> str:
    return f"""You are reviewing a code patch.

## Issue Being Fixed
{issue[:500]}

## Diff
```diff
{diff[:2000]}
```

## Test Output
```
{tests_output[:1000]}
```

Review the patch. Return JSON:
verdict (SUBMIT or REVISE), issues (list), minimality (PASS/FAIL), correctness (PASS/FAIL).
"""


# ── Helpers ──────────────────────────────────────────────────────────────────


def _fmt(d: Any) -> str:
    import json
    if isinstance(d, dict):
        return json.dumps(d, indent=2)
    return str(d)
