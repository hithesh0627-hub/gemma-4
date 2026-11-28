# System Design — Detailed Technical Specification

## 1. Architecture Overview

The system is a single-agent architecture powered by `gemma-4-12b-it-qat-w4a16-ct`. The agent uses structured prompts and specialized skills to decompose the software engineering task into discrete cognitive phases.

---

## 2. Information Flow

```mermaid
sequenceDiagram
    participant H as Harness
    participant A as Agent (Gemma 4)
    participant T as Tools
    participant R as Repository

    H->>A: Issue + Repo context
    A->>T: run_command(ls -R)
    T->>R: Inspect structure
    R->>T: File tree
    T->>A: Structure result
    A->>T: search_similar_code(issue_query)
    T->>A: Relevant code snippets
    A->>T: get_code_neighbors(symbol)
    T->>A: Call graph neighbors
    A->>A: Root-cause analysis (internal reasoning)
    A->>T: read_file(target_file)
    T->>R: Read file
    R->>T: File content
    T->>A: Content
    A->>A: Generate patch
    A->>T: write_file(target_file, patched_content)
    T->>R: Write patch
    A->>T: run_command(pytest tests/)
    T->>A: Test results
    A->>H: submit_patch()
```

---

## 3. Component State Machine

```mermaid
stateDiagram-v2
    [*] --> IssueAnalysis
    IssueAnalysis --> RepoExploration : issue understood
    RepoExploration --> GraphAnalysis : files identified
    GraphAnalysis --> SemanticRetrieval : graph traversed
    SemanticRetrieval --> RootCauseAnalysis : context gathered
    RootCauseAnalysis --> SolutionPlanning : root cause found
    SolutionPlanning --> Implementation : plan ready
    Implementation --> TestValidation : files modified
    TestValidation --> RootCauseAnalysis : tests fail, iterations < max
    TestValidation --> PatchVerification : tests pass
    TestValidation --> PatchVerification : max iterations reached
    PatchVerification --> Implementation : diff has unrelated changes
    PatchVerification --> Submission : diff is clean
    Submission --> [*]
```

---

## 4. Prompt Architecture

Each cognitive phase is guided by a dedicated prompt file. The system prompt establishes the agent identity and overall behavioral constraints.

| Prompt File | Phase | Purpose |
|------------|-------|---------|
| `system.md` | All | Agent identity, tools, global constraints |
| `issue_analyzer.md` | Phase 1 | Extract structured issue understanding |
| `repository_analyzer.md` | Phase 2 | Guide repository exploration strategy |
| `solution_planner.md` | Phase 3 | Generate minimal solution plan |
| `code_reviewer.md` | Phase 4 | Review and clean the diff |
| `test_validator.md` | Phase 5 | Analyze test results and decide next action |

---

## 5. Tool Budget Management

The agent tracks tool call counts internally. Budget allocation:

| Phase | Max Tool Calls |
|-------|---------------|
| Issue Analysis | 2 |
| Repository Exploration | 10 |
| Graph Analysis | 8 |
| Semantic Retrieval | 5 |
| Root-Cause Analysis | 5 |
| Implementation | 6 |
| Test Validation | 8 |
| Review and Submit | 4 |
| **Total** | **48** |

If the budget is exhausted, the agent submits the best available patch.

---

## 6. Repair Loop Design

The repair loop is bounded at 5 iterations:

```
attempt = 0
while attempt < 5:
    implement_patch()
    results = run_tests()
    if all_tests_pass(results):
        break
    root_cause_analysis(results)  # refine understanding
    attempt += 1
submit_patch()
```

---

## 7. Graph Tool Integration

Graph tools are probed at the start of each task:

```python
# Probe graph tool availability
try:
    result = get_code_neighbors("__probe__", max_neighbors=1)
    graph_available = True
except:
    graph_available = False
```

When available, the agent uses a graph-first exploration strategy. When unavailable, it falls back to filesystem-based discovery using `run_command` and `read_file`.

---

## 8. Context Window Management

The 12B model has a limited context window. The agent manages context by:

1. **Summarizing** long file contents (keeping first 100 and last 50 lines)
2. **Prioritizing** the most relevant code snippets from semantic search
3. **Truncating** test output to the first 50 lines of failures
4. **Deferring** large files until specifically needed

---

## 9. Patch Minimality Enforcement

Before submission, the agent reviews its diff:

1. Count changed lines per file
2. Flag changes unrelated to the issue
3. Revert unrelated changes
4. Confirm that only issue-relevant files are modified

---

## 10. Failure Modes and Recovery

| Failure Mode | Detection | Recovery |
|-------------|-----------|----------|
| Wrong file identified | Test fails with unexpected error | Re-run repo exploration |
| Incorrect patch | Test fails with assertion error | Revisit root-cause analysis |
| Syntax error introduced | Test fails with SyntaxError | Re-read file and re-patch |
| Regression introduced | Previously passing test fails | Narrow the patch scope |
| Budget exhausted | Tool count >= 48 | Submit best available patch |
| Graph tools unavailable | Tool call exception | Fall back to file inspection |
