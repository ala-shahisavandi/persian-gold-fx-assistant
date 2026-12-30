# Phase 2 report — Ingestion and chunking

**Date:** 2026-12-29  
**Status:** Complete on synthetic educational corpus

## Deliverables

| Artifact | Path |
|----------|------|
| Metadata schema | `docs/CHUNK_METADATA_SCHEMA.json` |
| Pipeline doc | `docs/INGESTION_PIPELINE.md` |
| Experiment notes | `docs/CHUNKING_EXPERIMENTS.md` |
| Chunkers | `src/ingestion/chunkers.py` |
| Runner | `src/ingestion/run_phase2_chunking.py` |
| All chunks | `data/processed/chunks.jsonl` |
| Sample | `data/processed/chunks.sample.jsonl` |
| Stats | `reports/phase-2-chunk-stats.json` |
| Retrieval probe | `reports/phase-2-retrieval.csv` |

## Sources used

1. `data/raw/phase2_doc_gold_basics.md` — concepts + table  
2. `data/raw/phase2_doc_fx_notes.md` — FX notes + process list  
3. `data/raw/phase2_doc_ocr_scan.txt` — simulated OCR page  

All: `permission_status=synthetic_demo`, `is_live=false`.

## Comparison summary

Two chunkers ran on the **same** documents:

1. **fixed_size_overlap** — character windows, overlap 60  
2. **structure_aware** — heading/table aware with oversized fallback  

Schema validation: required fields present on every chunk (jsonschema if available).

## Safety / boundaries

- No live TGJU/Estjt HTML was fetched.  
- No seller phones in OCR fixture.  
- Knowledge corpus does not include Divar asking prices.

## Gate

Phase 2 educational gate is met: reproducible dual chunking, schema-valid metadata, sample JSONL, experiment write-up. Replace synthetic files with approved sources when permission coordination completes, then re-run the same commands without changing schemas.

## Windows addendum — 2026-12-30

Scope: offline synthetic only. Approved Estjt pages have not been evaluated. This is not full acceptance on authorized real sources.

- The original TXT is simulated. In `data/fixtures/phase25_demo.pdf`, page 1 has a table (6/6 cells); page 2 is a clean synthetic scan (CER/WER 0 after whitespace collapse). Visual review of the page render against the OCR chunk confirmed the heading and both definition lines. No noisy-scan claim.
- Separate PDF corpus: 3 chunks. Both base strategies share these same PDF chunks; this does not compare PDF splitters. The 22 base and 3 PDF records validate against the docs schema. The eight sample rows are not additional evidence.
- `reports/phase28_integrated_v1.csv`, 12 shared cases per setting; Hit@1 / Recall@3 / MRR@3:
  - fixed (13) raw: .5000 / .7361 / .6944; normalized: .6667 / .7778 / .7778
  - structure (15) raw: .5833 / .7917 / .7500; normalized: .7500 / .8333 / .8333
- Provisional choice: normalized structure. mix-10 first relevant rank 2; mix-11 requested PDF table absent from top 3; mix-12 requested page at rank 2. Scope is not a retrieval filter. Multi-label recall uses available gold per pool. Related cases, ties and unequal pools limit generalization. Do not compare directly with PDF-only scores.
- Known boundary loss: structure fallback splits the Persian word شماره in simulated OCR. Preserve v1 for comparison. Windows suite: 61 passed before documentation changes; pip check clean. See docs/PHASE28_INTEGRATED.md. Existing reports are not to be overwritten.
