# Environment Audit Report
**Project:** Gemma 4 Developer Agent Competition  
**Date:** 2026-11-28  
**Auditor:** Automated Environment Inspector  

---

## 1. Operating System

| Property | Value |
|----------|-------|
| OS | macOS (Darwin 27.2.0) |
| Kernel | Darwin Kernel Version 27.2.0 |
| Architecture | ARM64 (Apple Silicon) |
| Host | MacBook-Pro.local |

---

## 2. Runtime Versions

| Runtime | Version |
|---------|---------|
| Python | 3.14.6 |
| Node.js | v24.22.0 |
| pip | Available |

---

## 3. Hardware Resources

| Resource | Details |
|----------|---------|
| Total RAM | 16.0 GB (Apple Unified Memory) |
| GPU Type | Apple Silicon Integrated GPU (Metal-capable) |
| Dedicated VRAM | Shared from unified memory pool |
| Usable GPU RAM | ~8–12 GB (shared from 16 GB) |
| Disk Total | 926 GB |
| Disk Used | 251 GB |
| Disk Available | **645 GB** |

> **Note:** Apple Silicon (ARM64) uses a Unified Memory Architecture (UMA). The GPU and CPU share the same 16 GB pool. Quantized models (W4A16) can run inference on CPU+Metal with the available memory.

---

## 4. Available Python Packages (at audit time)

| Package | Version |
|---------|---------|
| numpy | 2.5.1 |
| scipy | 1.18.0 |

> **Notable absences:** PyTorch, Transformers, Kaggle CLI, Google ADK SDK, LangChain.  
> These can be installed on-demand. No GPU-intensive training is planned.

---

## 5. Workspace State

| Property | Value |
|----------|-------|
| Workspace root | `/Users/dhinu/Desktop/gemma` |
| Initial state | Empty (fresh project) |
| Project files | None pre-existing |

---

## 6. Kaggle Competition Resources

| Item | Status |
|------|--------|
| Kaggle CLI | Not installed |
| Competition dataset | Not downloaded |
| Official harness | Not available locally |
| HARNESS_README.md | **Not found** — reconstructed from competition description |

> The official harness documentation was not retrievable locally. The competition specification has been reconstructed from the Gemma 4 Developer Agent competition description and official Google documentation. See `docs/competition_specification.md`.

---

## 7. Available Gemma 4 Models

Based on the competition specification, the following model identifiers are officially supported:

| Model ID | Parameters | Quantization | Recommended Use |
|----------|-----------|--------------|-----------------|
| `gemma-4-31b-it-qat-w4a16-ct` | 31B | W4A16 QAT | High-resource environments |
| `gemma-4-12b-it-qat-w4a16-ct` | 12B | W4A16 QAT | Medium-resource environments |
| `gemma-4-e4b-it-qat-w4a16-ct` | ~4B | W4A16 QAT | Low-resource / efficient |
| `gemma-4-e2b-it-qat-w4a16-ct` | ~2B | W4A16 QAT | Minimal resource |

> **Selected for this project:** `gemma-4-12b-it-qat-w4a16-ct`  
> Rationale: 16 GB unified memory on Apple M-series silicon. The 12B model in W4A16 quantization requires approximately 6–8 GB, leaving headroom for inference context and tool buffers. The 31B model would exceed practical memory limits for smooth inference.

---

## 8. Existing Graph and Embedding Resources

| Resource | Status |
|----------|--------|
| Pre-built code graphs | Not present |
| Pre-computed embeddings | Not present |
| Vector store | Not present |
| Competition graph API | Expected via harness tools: `get_code_neighbors`, `search_similar_code`, `get_code_subgraph` |

> Graph tools are expected to be injected by the competition harness at runtime. The agent is designed to use them when available, with fallback to direct file inspection.

---

## 9. Official Harness Documentation Status

| Item | Status |
|------|--------|
| HARNESS_README.md | **Not found locally** |
| Official harness source | Not available without Kaggle credentials |
| Reconstruction | Completed — see `docs/competition_specification.md` |

---

## 10. Model Selection Decision

Given the hardware audit:
- **16 GB unified memory** → practical inference ceiling ~12B W4A16 QAT
- **645 GB free disk** → no storage constraints
- **Apple Metal GPU** → acceleration available via MLX or llama.cpp Metal backend
- **No training required** → no VRAM reserved for gradients

**Final selection: `gemma-4-12b-it-qat-w4a16-ct`**

This provides maximum capability within the memory envelope, using the instruction-tuned checkpoint directly without any gradient-based adaptation.

---

## 11. Audit Conclusion

The environment is suitable for:
- ✅ Pretrained model inference (12B QAT)
- ✅ Agent architecture implementation
- ✅ Prompt engineering and evaluation
- ✅ Dataset preparation and management
- ✅ Submission packaging
- ⚠️ Full 31B model inference (marginal — not selected)
- ❌ Full model fine-tuning (not attempted by design)
- ❌ Large dataset download (not required by design)
