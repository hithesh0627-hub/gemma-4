---
name: dependency_analysis
description: Code dependency graph analysis and impact assessment for autonomous software engineering
version: 1.0.0
---

# Dependency Analysis Skill

## Purpose

This skill analyzes the dependency relationships of code that is about to be modified. It identifies all callers, all dependencies, and the full impact radius of a proposed change — preventing regressions by understanding what else may be affected.

## Activation Conditions

Activate this skill when:
- A fix location has been identified and you need to assess its impact before modifying
- A previous fix introduced a regression that needs investigation
- The issue involves a function that is called from multiple places
- A module restructuring or import change is required
- You suspect the bug lives at an interface between modules

## Inputs

| Input | Type | Description |
|-------|------|-------------|
| `target_symbol` | string | Function, class, or module to analyze |
| `target_file` | string | File containing the target symbol |
| `change_type` | string | "modify", "rename", "delete", "add_parameter" |
| `proposed_change` | string | Description of the planned modification |

## Workflow

### Phase 1: Symbol Definition Analysis

```
1. Read the target file:
   read_file("<target_file>")

2. Extract the full definition of the target symbol:
   - Function signature
   - Parameters and return type
   - Docstring
   - Current behavior

3. Identify what the symbol depends on:
   - Imports it uses
   - Functions it calls
   - External state it accesses
```

### Phase 2: Caller Discovery

```
IF get_code_neighbors is available:
    neighbors = get_code_neighbors(target_symbol)
    callers = [n for n in neighbors if n.relationship == "caller"]
ELSE:
    # Grep-based fallback
    run_command("grep -rn '<target_symbol>' --include='*.py' .")
    # Filter results to identify actual call sites
```

### Phase 3: Downstream Impact Assessment

For each caller identified:
```
1. read_file("<caller_file>") — understand context
2. Assess: does the proposed change to <target_symbol> break this caller?
   - Parameter changes: does the caller pass the right arguments?
   - Return type changes: does the caller use the return value correctly?
   - Exception changes: does the caller handle the new exceptions?
   - Semantic changes: does the caller's logic still make sense?
3. Classify impact: BREAKING / COMPATIBLE / UNKNOWN
```

### Phase 4: Test Impact Assessment

```
1. Find tests that test the target symbol:
   run_command("grep -rn '<target_symbol>' --include='test_*.py' .")

2. For each relevant test:
   - Will the test still pass after the proposed change?
   - Does the test need to be updated?
   - Should a new test be added?
```

### Phase 5: Dependency Chain (for complex changes)

```
IF get_code_subgraph is available:
    subgraph = get_code_subgraph(target_symbol, depth=3)
    # Visualize and analyze 3-hop dependency chain
ELSE:
    # Manually trace 1-2 levels of dependencies
```

## Permitted Tools

- `get_code_neighbors` — primary caller discovery
- `get_code_subgraph` — deep dependency chains
- `search_similar_code` — find similar patterns that may need updating
- `run_command` — grep for callers and usages
- `read_file` — understand caller context

**NOT permitted in this skill:**
- `write_file` — no modifications during analysis
- `submit_patch` — not during analysis

## Expected Outputs

```yaml
dependency_analysis:
  target_symbol: "calculate_average"
  target_file: "math_utils/stats.py"
  change_type: "modify"
  
  callers:
    - file: "api/views.py"
      function: "get_statistics"
      line: 47
      impact: "COMPATIBLE"
      reason: "Caller handles both float and None return values"
    - file: "reports/generator.py"
      function: "compute_summary"
      line: 23
      impact: "COMPATIBLE"
      reason: "Caller only uses result if data is non-empty"
  
  affected_tests:
    - "tests/test_stats.py::test_average_empty"
    - "tests/test_stats.py::test_average_normal"
  
  new_tests_needed:
    - "test_calculate_average_empty_returns_zero"
  
  overall_risk: "LOW"
  
  regression_candidates: []
  
  recommendation: "Proceed with fix. No callers are broken by the guard clause addition."
```

## Impact Classification Guide

| Impact Level | Criteria |
|-------------|---------|
| LOW | Only modifying internal implementation, same signature and return type |
| MEDIUM | Modifying behavior in a way callers must handle (new exception, changed return) |
| HIGH | Changing signature (new required parameter, renamed symbol, removed function) |
| CRITICAL | Changing a widely-used public API or base class |

## Failure Recovery

| Failure | Recovery Action |
|---------|----------------|
| Graph tools unavailable | Use grep to find callers (less comprehensive) |
| Too many callers (>20) | Focus analysis on the top 5 most likely to be impacted |
| Caller in unreadable file | Note it as "unverified impact" and proceed cautiously |
| Circular dependency detected | Document it; fix the target only; monitor for regressions |

## Budget

Maximum tool calls for this skill: **12**
