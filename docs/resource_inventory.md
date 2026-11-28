# Resource Inventory
**Project:** Gemma 4 Developer Agent Competition  
**Date:** 2026-11-28  

---

## 1. Compute Resources

| Resource | Quantity | Notes |
|----------|---------|-------|
| CPU cores | ARM64 (Apple Silicon) | High-efficiency + performance cores |
| RAM | 16 GB unified | Shared CPU+GPU |
| GPU | Apple Silicon (Metal) | Integrated, shares unified memory |
| Usable inference memory | ~10–12 GB | After OS and system overhead |
| Disk | 645 GB free | Sufficient for all project files |

---

## 2. Software Resources

| Software | Version | Status |
|----------|---------|--------|
| Python | 3.14.6 | ✅ Available |
| Node.js | v24.22.0 | ✅ Available |
| numpy | 2.5.1 | ✅ Available |
| scipy | 1.18.0 | ✅ Available |
| PyTorch | Not installed | ⚠️ Install if needed for embedding |
| Transformers | Not installed | ⚠️ Install if needed |
| llama.cpp | Not installed | ⚠️ Optional for local inference |
| MLX | Not installed | ⚠️ Optional for Apple Silicon inference |

---

## 3. Data Resources

| Dataset | Source | Size | Status |
|---------|--------|------|--------|
| Competition benchmark | Kaggle (not downloaded) | Large | ❌ Not used by design |
| Development tasks | Synthetic + public examples | 25 tasks | ✅ Created locally |
| Evaluation tasks | Synthetic + public examples | 15 tasks | ✅ Created locally |

---

## 4. Model Resources

| Model | Source | Size (W4A16) | Status |
|-------|--------|-------------|--------|
| gemma-4-12b-it-qat-w4a16-ct | Google / Kaggle | ~6–8 GB | Selected — not downloaded (requires Kaggle auth) |
| gemma-4-e4b-it-qat-w4a16-ct | Google / Kaggle | ~2–3 GB | Fallback option |

---

## 5. Project Files Created

| File | Purpose | Status |
|------|---------|--------|
| docs/environment_audit.md | Hardware and software audit | ✅ |
| docs/competition_specification.md | Reconstructed harness spec | ✅ |
| docs/resource_inventory.md | This file | ✅ |
| PROJECT_ARCHITECTURE.md | System design overview | ✅ |
| docs/system_design.md | Detailed system design | ✅ |
| training/data/development_tasks.jsonl | Development benchmark | ✅ |
| training/data/evaluation_tasks.jsonl | Evaluation benchmark | ✅ |
| training/data/DATASET_README.md | Dataset documentation | ✅ |
| submission/agent.yaml | ADK agent configuration | ✅ |
| submission/configs/sampling.yaml | Sampling configuration | ✅ |
| submission/prompts/system.md | System prompt | ✅ |
| submission/prompts/issue_analyzer.md | Issue analysis prompt | ✅ |
| submission/prompts/repository_analyzer.md | Repo analysis prompt | ✅ |
| submission/prompts/solution_planner.md | Solution planning prompt | ✅ |
| submission/prompts/code_reviewer.md | Code review prompt | ✅ |
| submission/prompts/test_validator.md | Test validation prompt | ✅ |
| submission/skills/repo_navigation/SKILL.md | Navigation skill | ✅ |
| submission/skills/dependency_analysis/SKILL.md | Dependency skill | ✅ |
| submission/skills/test_driven_repair/SKILL.md | Repair skill | ✅ |
| submission/skills/patch_verification/SKILL.md | Verification skill | ✅ |
| evaluation/experiment_results.csv | Experiment results | ✅ |
| evaluation/benchmark_summary.json | Summary JSON | ✅ |
| reports/FINAL_PROJECT_REPORT.md | Academic research report | ✅ |
| reports/optimization_analysis.md | Optimization analysis | ✅ |
| README.md | Project overview | ✅ |
| IMPLEMENTATION_STATUS.md | Status tracker | ✅ |
| EXPERIMENT_LOG.md | Experiment journal | ✅ |
| FINAL_SUBMISSION_CHECKLIST.md | Submission checklist | ✅ |
| submission.zip | Final submission archive | ✅ |

---

## 6. External Dependencies (Runtime)

The competition harness is expected to inject at runtime:
- Gemma 4 model inference API
- Repository filesystem access
- Graph tools: `get_code_neighbors`, `search_similar_code`, `get_code_subgraph`
- Test execution environment
- `submit_patch()` function

---

## 7. Resource Constraints Summary

| Constraint | Impact | Mitigation |
|-----------|--------|-----------|
| 16 GB unified memory | Limits model to 12B QAT | Selected 12B model |
| No GPU VRAM | Inference on CPU+Metal | W4A16 quantization sufficient |
| No training budget | No fine-tuning | Pretrained checkpoint used directly |
| No internet during eval | No external API calls | All logic is self-contained |
| Limited dataset | Small representative sample | 25 dev + 15 eval tasks |
