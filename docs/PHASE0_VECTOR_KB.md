# Phase 0 — Vector KB prototype (synthetic)

**Status:** Completed (synthetic smoke test only)  
**Date:** 2026-12-29  
**Scope:** Proof that Qdrant Local Mode + embedding plumbing works on this machine.  
**Not:** Approved Estjt/TGJU evidence, shared benchmark, or model selection decision.

## What was built

| Item | Value |
|------|--------|
| Storage | Qdrant Local Mode (temporary disk path, closed and deleted after each run) |
| Distance | Cosine |
| Lexical baseline | `binary-word-presence-v1` (34 binary dimensions, bag-of-words) |
| Semantic candidate | `Xenova/multilingual-e5-small` (quantized ONNX, 384 dims) |
| Model revision | `761b726dd34fb83930e26aab4e9ac3899aa1fa78` |
| ONNX file | `onnx/model_quantized.onnx` |
| Pooling | Masked mean over last hidden state, L2-normalized |
| Prefixes | `passage: ` for documents, `query: ` for questions (E5 convention) |
| Token limit | Hard reject if > 128 tokens (fixtures are short) |
| Documents | 4 authored Persian sentences (`synthetic_demo`) |
| Queries | 4 matching Persian questions |
| is_live | Always `false` |

## Reproduction commands

From repository root (venv active):

```powershell
# Lexical baseline
python -m src.retrieval.phase0_kb

# Semantic (first run downloads public model files; no query text is sent to HF)
python -m src.retrieval.phase0_kb --semantic

# Offline after cache is warm
python -m src.retrieval.phase0_kb --semantic --offline

# Export metrics + sample JSONL required by the assignment
python -m src.retrieval.export_phase0

# Tests
python -m pytest -q tests/test_phase0_kb.py
```

## Generated artifacts

| Path | Purpose |
|------|---------|
| `reports/phase-0-synthetic_lexical.json` | Full lexical run report |
| `reports/phase-0-synthetic_e5.json` | Full E5 run report (model, revision, hits, scores) |
| `reports/phase-0-vector-retrieval.csv` | Ranked hits + Recall/MRR/nDCG rows for both methods |
| `data/processed/phase0-vector-kb.sample.jsonl` | Four synthetic records with `source_id`, `chunk_id`, `text`, `synthetic`, `is_live` |

## Measured results (synthetic only)

Both methods retrieved the expected chunk at rank 1 for all four questions:

| Method | Dimensions | Top-1 | Recall@1 | Recall@2 | MRR@2 | nDCG@2 |
|--------|------------|-------|----------|----------|-------|--------|
| binary-word-presence-v1 | 34 | 4/4 | 1.0 | 1.0 | 1.0 | 1.0 |
| Xenova/multilingual-e5-small | 384 | 4/4 | 1.0 | 1.0 | 1.0 | 1.0 |

Cosine scores are not comparable across methods (different embedding spaces). Perfect scores on four hand-authored pairs do **not** justify selecting a production embedding model.

## Environment (verified on this machine)

| Package | Version |
|---------|---------|
| Python | 3.12.7 |
| tokenizers | 0.21.4 |
| huggingface_hub | 0.36.2 |
| onnxruntime | 1.32.0 |
| numpy | 2.6.0 |
| qdrant-client | 1.21.0 |

Note: `tokenizers==1.0.1` lacked `encode` / `enable_truncation` and was replaced with `0.21.4`.

## Explicit limitations

1. All documents and queries are synthetic. They are not approved source text.
2. No OCR, no real Estjt/TGJU pages, no durable collection.
3. Local Mode is used only for this isolated experiment; Phase 6 still requires the documented Docker + Qdrant setup.
4. Model choice for later phases must be driven by public benchmarks plus controlled results on the shared Persian benchmark (`data/benchmark/benchmark_v1.jsonl`), not by this smoke test.
5. Live rate or Divar data must never be mixed into the knowledge index.

## Next required steps for a real vector KB

- Obtain instructor-approved Estjt/TGJU content (or approved timestamped fixtures).
- Expand `data/processed/` with source-traceable records that satisfy the Phase 2 chunk metadata schema.
- Re-run retrieval on the shared benchmark and record results under the model-selection process.
