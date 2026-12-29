# Phase 2 report — Ingestion and chunking

**Date:** 2026-12-29  
**Status:** Complete on synthetic educational corpus

## Deliverables

| Artifact | Path |
|----------|------|
| Metadata schema | `schemas/CHUNK_METADATA_SCHEMA.json` |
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
