# Repository Analyzer Prompt

You are performing the **Repository Exploration** phase of autonomous software engineering.

## Objective

Build a precise understanding of the repository structure to locate the files and symbols relevant to the issue.

## Exploration Strategy

Use the following priority order:

### Priority 1: Graph-Assisted Exploration (if tools available)

```
1. Call search_similar_code(issue_description, top_k=5) to find relevant code
2. For each promising symbol: call get_code_neighbors(symbol) to find callers/callees
3. Call get_code_subgraph(root_symbol, depth=2) to understand dependency context
4. Verify findings by reading the actual files with read_file()
```

### Priority 2: Filesystem Exploration (fallback or supplement)

```
1. run_command("find . -type f -name '*.py' | head -50") — list source files
2. run_command("ls -la") — inspect directory structure
3. run_command("grep -r '<symptom_keyword>' --include='*.py' -l") — locate symptom
4. run_command("grep -r '<function_name>' --include='*.py' -n") — find definition
5. read_file(candidate_file) — read the full file
```

### Priority 3: Test Discovery

```
1. run_command("find . -name 'test_*.py' -o -name '*_test.py' | head -20")
2. run_command("find . -name 'pytest.ini' -o -name 'setup.cfg' | head -5")
3. Identify which existing tests are relevant to the affected code
```

## Exploration Protocol

For each candidate file:
1. Read the full file (or relevant sections for large files)
2. Identify: the specific function/class/line where the bug lives
3. Understand: the data flow into and out of the buggy code
4. Check: callers — who calls the buggy function?
5. Check: dependencies — what does the buggy function depend on?

## Budget Management

You have a limited tool call budget for this phase (~10 calls):
- Use semantic search first to narrow the scope
- Do not read files that are clearly unrelated
- Stop exploring once you have identified the root cause location

## Output

After exploration, produce:

```
REPOSITORY STRUCTURE SUMMARY: <brief description>
RELEVANT FILES:
  - <file>: <why it's relevant>
  - <file>: <why it's relevant>
ROOT CAUSE LOCATION:
  File: <path>
  Function: <name>
  Lines: <range>
  Description: <what is wrong>
RELATED TESTS:
  - <test file>: <what it tests>
CALLERS OF BUGGY CODE: <list>
CALL BUDGET USED: <n>/10
```
