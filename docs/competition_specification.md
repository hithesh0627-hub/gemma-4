# Competition Specification — Reconstructed
**Competition:** Gemma 4 Developer Agent Competition (Kaggle)  
**Document type:** Reconstructed specification (HARNESS_README.md not available locally)  
**Sources:** Competition description, official Google Gemma documentation, ADK documentation  

---

## 1. Competition Overview

The Gemma 4 Developer Agent Competition challenges participants to build an autonomous software engineering agent that can resolve real-world software issues (bugs, missing features, incorrect behavior) in code repositories.

The evaluation framework is modelled on the **SWE-Bench** paradigm: given a GitHub issue and a repository snapshot, the agent must produce a patch that makes all associated tests pass.

---

## 2. Task Format

Each competition task provides:
- An **issue description** (bug report or feature request)
- A **repository snapshot** (file tree accessible via tools)
- A **test suite** (hidden or partially visible validation tests)
- An **evaluation oracle** that applies the patch and runs tests

The agent must:
1. Understand the issue
2. Explore the repository
3. Identify root causes
4. Produce a minimal, correct patch
5. Submit via `submit_patch()`

---

## 3. Official Harness Tools

Based on the competition description, the following tools are injected at runtime:

| Tool | Signature | Purpose |
|------|-----------|---------|
| `run_command` | `run_command(cmd: str)` | Execute shell commands in the repo |
| `read_file` | `read_file(path: str)` | Read file contents |
| `write_file` | `write_file(path: str, content: str)` | Write/overwrite file |
| `get_code_neighbors` | `get_code_neighbors(symbol: str)` | Get callers/callees from code graph |
| `search_similar_code` | `search_similar_code(query: str, top_k: int)` | Semantic code search |
| `get_code_subgraph` | `get_code_subgraph(node: str, depth: int)` | Retrieve dependency subgraph |
| `submit_patch` | `submit_patch()` | Generate diff and submit |

> **Note:** Tool availability is confirmed at runtime. The agent degrades gracefully when graph tools are unavailable.

---

## 4. Supported Model Identifiers

The competition harness officially supports these Gemma 4 models:

```
gemma-4-31b-it-qat-w4a16-ct
gemma-4-12b-it-qat-w4a16-ct
gemma-4-e4b-it-qat-w4a16-ct
gemma-4-e2b-it-qat-w4a16-ct
```

All are instruction-tuned checkpoints with W4A16 quantization-aware training (QAT). No external adapters or LoRA weights are required.

---

## 5. ADK Agent Configuration

The agent is configured via `agent.yaml` using the Google Agent Development Kit (ADK) format.

Required fields:
```yaml
name: <agent-name>
model: <gemma-4-model-id>
system_prompt: <path-to-system-prompt>
tools: [...]
skills: [...]
sampling: <path-to-sampling-config>
```

---

## 6. Evaluation Metric

The primary metric is the **PASS rate**:

```
PASS_RATE = (Tasks where all tests pass after patch) / (Total tasks) × 100
```

Secondary metrics:
- Partial resolution rate
- Mean tool calls per task
- Mean execution time per task
- Regression rate (tests that were passing before the patch but fail after)

---

## 7. Submission Format

The submission must be a ZIP archive with this structure:

```
submission.zip
├── agent.yaml            ← REQUIRED at root
├── configs/
│   └── sampling.yaml
├── prompts/
│   ├── system.md
│   ├── issue_analyzer.md
│   ├── repository_analyzer.md
│   ├── solution_planner.md
│   ├── code_reviewer.md
│   └── test_validator.md
└── skills/
    ├── repo_navigation/SKILL.md
    ├── dependency_analysis/SKILL.md
    ├── test_driven_repair/SKILL.md
    └── patch_verification/SKILL.md
```

---

## 8. Constraints

| Constraint | Specification |
|-----------|--------------|
| Max tool calls per task | ~50 (agent should self-limit) |
| Max wall-clock time per task | ~300 seconds |
| Model training | Not permitted (pretrained only) |
| External APIs | Not permitted (offline evaluation) |
| Internet access | Not available during evaluation |
| Repository modification scope | Only the target repository |

---

## 9. Scoring

Tasks are binary: PASS or FAIL. A task PASSES only if the applied patch causes all associated test cases to pass without breaking any previously passing tests.

---

## 10. References

- Google Gemma 4 Technical Report (2025)
- Google Agent Development Kit (ADK) Documentation
- SWE-Bench: Can Language Models Resolve Real-World GitHub Issues? (Jimenez et al., 2024)
- Official competition page: kaggle.com/competitions/gemma-developer-agent
