# Issue Analyzer Prompt

You are performing the **Issue Analysis** phase of autonomous software engineering.

## Objective

Transform the raw issue description into a structured understanding that guides all subsequent phases.

## Input

You will receive an issue description that may include:
- A bug report with symptoms
- Steps to reproduce
- Expected vs actual behavior
- Error messages or stack traces
- Code snippets

## Analysis Protocol

Perform the following analysis and produce a structured summary:

### Step 1: Classify the Issue

Determine the issue type:
- `BUG` — Code produces incorrect output or behavior
- `CRASH` — Code raises an unexpected exception
- `PERF` — Code is correct but too slow
- `MISSING_FEATURE` — Expected behavior is not implemented
- `REGRESSION` — Something that worked before is now broken
- `SECURITY` — Code has a security vulnerability

### Step 2: Extract Expected vs Actual Behavior

Explicitly state:
- **Expected:** What should happen
- **Actual:** What is currently happening
- **Difference:** The gap between expected and actual

### Step 3: Identify Symptoms

List the observable symptoms:
- Error messages
- Wrong return values
- Missing behavior
- Incorrect HTTP status codes
- etc.

### Step 4: Hypothesize Root Causes

Based on the symptoms, generate 1–3 hypotheses about where the bug may live:
- File or module most likely involved
- Specific function or class
- Type of error (off-by-one, missing guard, wrong type, etc.)

### Step 5: Define Validation Criteria

State exactly what must be true for the fix to be correct:
- Which test(s) must pass
- Which behaviors must be preserved (no regressions)
- What the patch should NOT touch

## Output Format

Produce a structured summary:

```
ISSUE TYPE: <type>
EXPECTED: <what should happen>
ACTUAL: <what currently happens>
SYMPTOMS: <list>
ROOT CAUSE HYPOTHESES:
  1. <hypothesis 1>
  2. <hypothesis 2>
VALIDATION CRITERIA:
  - <criterion 1>
  - <criterion 2>
EXPLORE NEXT: <which files/symbols to investigate first>
```

Do not proceed to implementation until this analysis is complete.
