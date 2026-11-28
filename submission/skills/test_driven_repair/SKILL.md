---
name: test_driven_repair
description: Bounded test-driven repair loop for autonomous software engineering with failure analysis and iterative correction
version: 1.0.0
---

# Test-Driven Repair Skill

## Purpose

This skill implements a disciplined, bounded repair loop. After an initial fix attempt fails validation tests, this skill guides the agent through a structured failure analysis, hypothesis revision, and re-implementation cycle — with hard limits to prevent infinite loops.

## Activation Conditions

Activate this skill when:
- Tests fail after the first fix attempt
- A previously successful fix has introduced a regression
- The agent needs to iterate on a solution with structured guidance

## Inputs

| Input | Type | Description |
|-------|------|-------------|
| `test_output` | string | Full output from the failing test run |
| `current_patch` | string | The diff of the current (failing) implementation |
| `original_root_cause` | string | Root cause hypothesis from issue analysis |
| `attempt_number` | integer | Current repair attempt (1–5) |
| `max_attempts` | integer | Maximum allowed attempts (default: 5) |

## Workflow

### Entry Check

```
IF attempt_number >= max_attempts:
    → Skip repair loop
    → Document known failures
    → Submit best available patch
    → DONE
```

### Phase 1: Failure Classification

Classify the test failure:

| Error Pattern | Category | Typical Cause |
|--------------|----------|---------------|
| `AssertionError: assert X == Y` | Wrong output | Logic error in implementation |
| `AssertionError: assert X != Y` (unexpected) | Wrong output | Off-by-one or sign error |
| `AttributeError: object has no attribute` | Missing attribute | Wrong object type or missing property |
| `TypeError: function() takes N args` | Signature mismatch | Wrong parameter handling |
| `ImportError: cannot import name` | Broken import | Missing export or wrong module |
| `SyntaxError` | Syntax error | Invalid Python/JS syntax introduced |
| `KeyError: 'field'` | Missing key | Dict/object structure mismatch |
| `FileNotFoundError` | Missing file | Path error |
| Previously passing test now fails | Regression | Change too broad |

### Phase 2: Root Cause Revision

```
Compare:
  expected = test expected value
  actual   = test actual value
  my_fix   = what my implementation does

IF actual matches pre-fix behavior:
    → My fix did not take effect (write to wrong location?)
    → Verify file was actually saved
    → Re-read the file to confirm changes are present

IF actual is different from pre-fix but still wrong:
    → My root cause analysis was partially correct
    → I fixed one aspect but missed another
    → Narrow the hypothesis

IF previously passing test fails:
    → My change is too broad or changed semantics
    → Revert the regression-causing change
    → Find a more targeted fix
```

### Phase 3: Targeted Re-implementation

```
1. Read the current state of the file (DO NOT rely on memory):
   read_file("<target_file>")

2. Identify exactly what line/block is still wrong

3. Write a targeted correction — do NOT rewrite the entire function

4. write_file("<target_file>", corrected_content)
```

### Phase 4: Re-validation

```
1. Run the failing test specifically:
   run_command("python -m pytest <test>::<test_name> -v")

2. If PASS: run full regression suite
   run_command("python -m pytest . -x -q --timeout=30")

3. Record outcome
```

### Phase 5: Decide

```
IF all tests pass:
    → Proceed to Patch Verification
    → DONE

ELIF attempt_number < max_attempts:
    → Increment attempt_number
    → Return to Phase 1 with new test_output

ELSE:
    → Document known failures
    → Submit best available patch
    → DONE
```

## Permitted Tools

- `read_file` — always re-read before modifying
- `write_file` — targeted corrections
- `run_command` — test execution and diff inspection

**NOT permitted during repair:**
- `search_similar_code` — exploration is complete; focus on fixing
- `get_code_subgraph` — exploration is complete

## Expected Outputs

```yaml
repair_result:
  attempt: 2
  failure_category: "Wrong output"
  original_error: "AssertionError: assert -1 == 0"
  root_cause_revision: "Binary search loop termination uses < instead of <="
  fix_applied: "Changed 'while left < right' to 'while left <= right' at line 8"
  tests_after_fix:
    - name: "test_binary_search_single_element"
      result: "PASS"
    - name: "test_binary_search_found"
      result: "PASS"
    - name: "test_binary_search_not_found"
      result: "PASS"
  regressions: []
  outcome: "SUCCESS"
  next_action: "Proceed to Patch Verification"
```

## Failure Recovery

| Failure | Recovery Action |
|---------|----------------|
| File write fails | Check permissions; try alternative path |
| Test runner not available | Document; submit patch with note |
| All 5 attempts exhausted | Submit best patch with failure analysis |
| Repair makes things worse | Revert to original + partial fix |

## Budget

Maximum tool calls per repair iteration: **8**  
Maximum total repair calls (5 attempts × 8): **40**
