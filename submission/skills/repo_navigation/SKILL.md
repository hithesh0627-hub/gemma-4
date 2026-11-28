---
name: repo_navigation
description: Autonomous repository exploration and relevant file discovery for software engineering tasks
version: 1.0.0
---

# Repository Navigation Skill

## Purpose

This skill guides the agent through systematic repository exploration to identify all files, symbols, and code paths relevant to a reported issue. It combines graph-based navigation with filesystem exploration to build a precise map of relevant code before any changes are made.

## Activation Conditions

Activate this skill when:
- A new issue has been received and analyzed
- The relevant files for the issue have NOT yet been identified
- A previous fix attempt failed and re-exploration is needed
- The issue description references symbols or modules not yet located

## Inputs

| Input | Type | Description |
|-------|------|-------------|
| `issue_summary` | string | Structured issue analysis output from issue_analyzer |
| `root_cause_hypotheses` | list[string] | 1–3 hypotheses about where the bug lives |
| `repository_root` | string | Path to the repository root (default: `.`) |

## Workflow

### Phase 1: Graph-Assisted Search (preferred)

```
IF search_similar_code is available:
    1. Query: search_similar_code(issue_description, top_k=5)
    2. For each result with score > 0.7:
        a. Record file path and symbol name
        b. Call get_code_neighbors(symbol) to expand context
    3. Query: get_code_subgraph(primary_symbol, depth=2)
    4. Build a list of candidate files sorted by relevance score
```

### Phase 2: Keyword-Based Search (always run to verify)

```
1. Extract key terms from the issue:
   - Function names mentioned in the issue
   - Error class names
   - Module names
   - Symptoms (e.g., "ZeroDivisionError", "returns None", "HTTP 200")

2. For each key term:
   run_command("grep -r '<term>' --include='*.py' -l --include='*.js'")

3. Inspect the top 3–5 matching files:
   read_file("<candidate_file>")

4. Find specific lines:
   run_command("grep -n '<function_name>' <candidate_file>")
```

### Phase 3: Test File Discovery

```
1. run_command("find . -name 'test_*.py' -o -name '*_test.py' -o -name '*.test.js' | head -20")
2. For each test file, check if it tests the affected code:
   run_command("grep -l '<function_name>' <test_files>")
3. Read relevant test files to understand expected behavior
```

### Phase 4: Import and Dependency Tracing

```
For Python:
1. run_command("grep -r 'import <module>' --include='*.py' -l")
2. run_command("grep -r 'from <module>' --include='*.py' -l")

For JavaScript:
1. run_command("grep -r 'require.*<module>' --include='*.js' -l")
2. run_command("grep -r 'import.*<module>' --include='*.js' -l")
```

## Permitted Tools

- `search_similar_code` — primary discovery
- `get_code_neighbors` — expand symbol context
- `get_code_subgraph` — trace dependency chains
- `run_command` — grep, find, ls
- `read_file` — read candidate files

**NOT permitted in this skill:**
- `write_file` — no modifications during exploration
- `submit_patch` — not during exploration

## Expected Outputs

After completing this skill, produce:

```yaml
exploration_result:
  relevant_files:
    - path: "src/module.py"
      relevance: "HIGH"
      reason: "Contains the buggy function identified in root cause"
    - path: "tests/test_module.py"
      relevance: "HIGH"
      reason: "Contains validation tests for the affected function"
  root_cause_location:
    file: "src/module.py"
    function: "calculate_average"
    lines: "10-15"
    description: "Missing guard for empty list input"
  callers:
    - "api/views.py:get_statistics"
    - "reports/generator.py:compute_summary"
  related_tests:
    - "tests/test_module.py::test_calculate_average"
  tool_calls_used: 8
```

## Failure Recovery

| Failure | Recovery Action |
|---------|----------------|
| `search_similar_code` returns no results | Fall back entirely to grep-based search |
| `get_code_neighbors` raises error | Use grep to trace callers manually |
| Repository is very large (>1000 files) | Limit exploration to directories named in the issue |
| File is too large to read | Read the first 100 and last 50 lines; grep for the specific function |
| No test files found | Note this and proceed; create test assertions inline |

## Budget

Maximum tool calls for this skill: **15**  
If budget is exceeded before all phases complete, skip Phase 4 and proceed with available information.
