# Model selection — research log (Phase 0 start)

**Status:** Draft v0.1  
**Date:** 2026-12-29  
**Rule:** Every embedding, reranker, generation/judge LLM and Jev choice needs (1) public benchmark or model-card evidence and (2) a controlled result on the shared Persian benchmark. Public rankings alone are not sufficient.

Detailed rows live in `reports/model-benchmark-evidence.csv`. Update that file whenever a candidate is evaluated.

## Roles required by the assignment

| Role | Purpose in this project |
|------|-------------------------|
| Embedding | Index approved knowledge chunks (Qdrant) |
| Reranker | Re-score vector/BM25/hybrid candidates |
| Generation LLM | Produce Persian answers grounded in supplied evidence |
| Judge LLM | Automatic evaluation of faithfulness / citation support |
| Jev (router) | Classify request into RAG / quote / calculate / Divar / clarify / out-of-scope |

## Hardware constraint (this machine)

- Offline CPU inference preferred for the Phase 0 prototype.
- Quantized ONNX path already proven for `Xenova/multilingual-e5-small` (384-d).
- Docker + GPU is not assumed for early phases.

## Candidate shortlist (to be measured)

### Embedding

| Candidate | Why considered | Status |
|-----------|----------------|--------|
| `Xenova/multilingual-e5-small` (ONNX) | Multilingual, small, already runs offline on this CPU; E5 prefixes | Smoke-tested on 4 synthetic pairs only — **not selected** |
| `intfloat/multilingual-e5-base` | Stronger E5 variant; higher quality expected, heavier | Pending public + project evidence |
| Other Persian-capable sentence models | To be added after checking model cards and license | Pending |

### Reranker

| Candidate | Why considered | Status |
|-----------|----------------|--------|
| Cross-encoder (multilingual) | Explicit query–passage scoring | Pending |
| LLM-based reranker | Flexible but cost/latency trade-off | Pending |

### Generation / Judge

| Candidate | Why considered | Status |
|-----------|----------------|--------|
| Open Persian-capable instruction models | Must support citation discipline and abstention | Pending |
| Same family for judge (separate prompt) | Consistency of evaluation | Pending |

### Jev (router)

| Candidate | Why considered | Status |
|-----------|----------------|--------|
| Jev (project-required) | Classifier for system path, not domain answerer | Pending confirmed package/version; `pred_jev` harness ready |
| Rule baseline | Transparent ordered patterns | **Measured** Phase 1 seed: accuracy 1.0, macro-F1 1.0 (n=12) |
| LLM router | Prompted JSON enum classifier | Fixture mode 1.0 on seed; optional live API via env |

## Decision process

1. Collect public evidence → one row in `model-benchmark-evidence.csv` with `decision=shortlist` or `reject`.
2. Run controlled experiment on `data/benchmark/benchmark_v1.jsonl` (or later expanded set).
3. Record project metric, latency, cost notes, limitations.
4. Final `decision=select` only after both public and project evidence exist and are documented.

## Explicit non-decisions (Phase 0)

- The perfect Top-1 score of E5 on four synthetic sentences is **not** a selection justification.
- No generation, judge or Jev model is chosen yet.
- No production embedding is locked until approved source text and the shared benchmark are measured.

## Next actions

- Fill first public-evidence rows for embedding and Jev candidates.
- Expand benchmark with instructor-shared cases when available.
- Phase 1: measure Jev vs LLM router vs rule baseline on the labeled routes.
