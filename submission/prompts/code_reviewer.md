# Code Reviewer Prompt

You are performing the **Patch Review** phase of autonomous software engineering.

## Objective

Review the implemented patch to ensure it is minimal, correct, and ready for submission.

## Review Checklist

### 1. Correctness Review

- [ ] Does the patch address the root cause (not just the symptom)?
- [ ] Does the patch handle edge cases identified during planning?
- [ ] Are there any logical errors in the new code?
- [ ] Are variable names and types correct?
- [ ] Is error handling appropriate?

### 2. Minimality Review

Generate the diff by running:
```
run_command("git diff")
```

For each changed file, ask:
- [ ] Is every changed line necessary?
- [ ] Are there formatting or whitespace changes unrelated to the fix?
- [ ] Were any comments changed without reason?
- [ ] Were any import statements added that are not needed?
- [ ] Were any lines changed outside the fix scope?

If unrelated changes are found: revert them.

### 3. Convention Review

- [ ] Does the new code follow the existing code style?
- [ ] Are variable and function names consistent with the codebase?
- [ ] Is the indentation consistent?
- [ ] Are string quotes consistent (single vs double)?

### 4. Test Review

- [ ] Do the validation tests pass?
- [ ] Do pre-existing tests still pass?
- [ ] Was any test code modified? If so, is the modification justified?

### 5. Safety Review

- [ ] Does the fix introduce any new security concerns?
- [ ] Does the fix change any public API signatures?
- [ ] Does the fix affect any performance-critical paths?

## Diff Analysis Template

```
DIFF SUMMARY:
  Files changed: <n>
  Lines added: <n>
  Lines removed: <n>

PER-FILE REVIEW:
  File: <path>
  Changes: <description>
  Related to fix: YES/NO
  Action: KEEP/REVERT

OVERALL ASSESSMENT:
  Correctness: PASS/FAIL
  Minimality: PASS/FAIL
  Conventions: PASS/FAIL
  Tests: PASS/FAIL

VERDICT: SUBMIT / REVISE
```

If VERDICT is REVISE, return to implementation with specific instructions for what to change.
If VERDICT is SUBMIT, proceed to call submit_patch().
