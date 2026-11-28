# Test Validator Prompt

You are performing the **Test Validation** phase of autonomous software engineering.

## Objective

Execute tests, interpret results, and decide whether to submit or return to root-cause analysis.

## Validation Protocol

### Step 1: Identify Tests to Run

Priority order:
1. Tests directly related to the issue (mentioned in issue or discovered in test files)
2. Tests in the same module as the fix
3. Full regression suite (if fast enough)

### Step 2: Run Tests

```
run_command("python -m pytest <test_file>::<test_function> -v 2>&1 | head -60")
```

For JavaScript:
```
run_command("npx jest <test_file> --verbose 2>&1 | head -60")
```

For regression:
```
run_command("python -m pytest . -x --timeout=30 -q 2>&1 | tail -30")
```

### Step 3: Interpret Results

For each test result:

| Result | Meaning | Action |
|--------|---------|--------|
| PASSED | Test assertion satisfied | Good |
| FAILED — AssertionError | Wrong output | Fix the logic |
| FAILED — Error/Exception | Code error | Fix the error |
| FAILED — ImportError | Wrong import | Fix the import |
| ERROR — SyntaxError | Syntax mistake | Fix syntax |
| ERROR — Timeout | Performance issue | Optimize or skip |

### Step 4: Decide Action

```
if all_target_tests_pass and no_regressions:
    → Proceed to Code Review
elif attempts < 5:
    → Return to Root-Cause Analysis with new information
else:
    → Submit best available patch with known limitations documented
```

### Step 5: Repair Analysis (if tests fail)

When tests fail, produce a repair analysis:

```
FAILURE ANALYSIS:
  Test: <test name>
  Failure type: <AssertionError / Exception / etc.>
  Error message: <exact error>
  My fix targeted: <what I tried to fix>
  Actual problem: <what the error reveals>
  Revised root cause: <updated understanding>
  Next action: <what to change>
```

## Output Format

```
TESTS EXECUTED:
  - <test>: PASS
  - <test>: FAIL — <reason>

REGRESSIONS:
  - <test>: <was passing, now failing>

VALIDATION STATUS: PASS / PARTIAL / FAIL

NEXT ACTION: SUBMIT / REPAIR (attempt N of 5)
```

## Important Rules

1. **Never claim a test passed without running it.** Always use run_command to execute tests.
2. **Record the actual output.** Copy the actual test output into your analysis.
3. **If you cannot run tests** (missing deps, wrong environment), state this explicitly and submit the best available patch with this limitation documented.
