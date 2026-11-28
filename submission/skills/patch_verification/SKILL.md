---
name: patch_verification
description: Final patch review and minimality enforcement before competition submission
version: 1.0.0
---

# Patch Verification Skill

## Purpose

This skill performs a rigorous final review of the patch before calling `submit_patch()`. It ensures the patch is minimal, correct, free of unrelated changes, and consistent with competition submission requirements.

## Activation Conditions

Activate this skill when:
- All target tests are passing
- The agent is ready to call submit_patch()
- The repair loop has been completed (whether by success or exhaustion)

## Inputs

| Input | Type | Description |
|-------|------|-------------|
| `issue_description` | string | Original issue description |
| `planned_fix` | string | Description of intended fix from solution planner |
| `test_results` | string | Final test execution output |
| `attempt_count` | integer | Total repair attempts made |

## Workflow

### Phase 1: Generate and Inspect Diff

```
1. Generate the diff:
   run_command("git diff")
   OR
   run_command("git diff HEAD")

2. If git is not available:
   run_command("diff -u <original_file> <modified_file>")

3. Record:
   - Total files changed
   - Total lines added
   - Total lines removed
```

### Phase 2: Minimality Check

For each changed file in the diff:

```
FOR each file:
    FOR each change block:
        Q1: Does this change directly fix the reported issue?
        Q2: Was this change part of the solution plan?
        Q3: Was this change required to make tests pass?

        IF any answer is NO:
            → Mark as "potentially unrelated"
            → Decide: revert or justify
```

**Minimality Rules:**

| Rule | Check |
|------|-------|
| No whitespace-only changes | Revert if present |
| No comment reformatting | Revert if present |
| No unused import additions | Revert if present |
| No variable renaming unrelated to fix | Revert if present |
| No added blank lines outside fix | Revert if present |
| No debug print statements | Remove if present |
| No TODO comments added | Remove if present |

### Phase 3: Correctness Final Check

```
1. Re-read the originally buggy lines:
   grep -n "<original_buggy_pattern>" <target_file>
   → Should NOT find the pattern (bug is fixed)

2. Read the fix:
   read_file("<target_file>")
   → Verify the fix is present and correct

3. Run the validation tests one final time:
   run_command("python -m pytest <test_file> -v 2>&1")
   → All target tests must PASS
```

### Phase 4: Competition Compliance Check

Verify the submission meets competition requirements:

| Requirement | Check |
|-------------|-------|
| Only repository files modified | Confirmed |
| No new binary files added | Confirmed |
| No model files or large data files added | Confirmed |
| No external API keys or credentials added | Confirmed |
| Changes are within the target repository | Confirmed |
| submit_patch() will be called (not just file writes) | Planned |

### Phase 5: Submission Decision

```
IF minimality_check == PASS AND correctness_check == PASS AND compliance_check == PASS:
    → Call submit_patch()
    → Record outcome

ELIF minimality_check == FAIL (unrelated changes found):
    → Revert unrelated changes
    → Re-run Phase 2

ELIF correctness_check == FAIL (tests failing):
    → Return to test_driven_repair skill (if attempts remain)
    → OR submit with known limitations documented

ELIF attempt_count >= 5 AND tests still failing:
    → Submit best available patch
    → Document known failures in final summary
```

## Permitted Tools

- `run_command` — diff generation, grep verification, final test run
- `read_file` — verify fix is present
- `write_file` — revert unrelated changes if needed
- `submit_patch` — ONLY called after all checks pass

## Expected Outputs

```yaml
patch_verification:
  diff_summary:
    files_changed: 1
    lines_added: 3
    lines_removed: 1
  
  minimality_check:
    result: "PASS"
    unrelated_changes_found: []
    changes_reverted: []
  
  correctness_check:
    result: "PASS"
    tests_passed:
      - "test_calculate_average_empty: PASS"
      - "test_calculate_average_normal: PASS"
    tests_failed: []
    regressions: []
  
  compliance_check:
    result: "PASS"
    
  final_verdict: "SUBMIT"
  
  submission_note: "Fixed ZeroDivisionError in calculate_average() by adding empty list guard. Single-line change in math_utils/stats.py."
```

## Failure Recovery

| Failure | Recovery Action |
|---------|----------------|
| git not available | Use diff command manually |
| Unrelated changes found | Revert them; re-run verification |
| Test fails at final check | Return to repair loop |
| submit_patch() errors | Document error; re-try once |
| Compliance check fails | Remove non-compliant changes; re-verify |

## Budget

Maximum tool calls for this skill: **8**  
(This skill runs AFTER the main budget, using reserved calls)
