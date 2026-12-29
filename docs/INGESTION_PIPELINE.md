# Phase 2 — Ingestion pipeline

**Status:** Implemented on synthetic educational sources  
**Date:** 2026-12-29  
**Code:** `src/ingestion/chunkers.py`, `src/ingestion/run_phase2_chunking.py`

## Scope and honesty

Live Estjt/TGJU crawling remains permission-blocked. This phase uses **synthetic_demo** documents under `data/raw/` that exercise:

| Source kind | File | Purpose |
|-------------|------|---------|
| Markdown with headings + table | `phase2_doc_gold_basics.md` | Structure-aware splits + table unit |
| Markdown process notes | `phase2_doc_fx_notes.md` | Multi-section prose |
| OCR-simulated page | `phase2_doc_ocr_scan.txt` | `source_type=image_ocr`, ocr_method/quality fields |

All records set `synthetic=true`, `is_live=false`, `permission_status=synthetic_demo`.

## Pipeline steps

1. **Load** raw files into `Document` objects (stable `document_id`, URI, publisher, retrieval time).
2. **Hash** full document text (`document_hash` SHA-256).
3. **Chunk** with two independent strategies on the same documents.
4. **Attach metadata** required by `schemas/CHUNK_METADATA_SCHEMA.json`.
5. **Validate** required fields (jsonschema if installed; otherwise required-key check).
6. **Write** `data/processed/chunks.jsonl` (all) and `chunks.sample.jsonl` (first 8).
7. **Mini lexical retrieval** for boundary sanity → `reports/phase-2-retrieval.csv`.
8. **Stats** → `reports/phase-2-chunk-stats.json`.

## Chunkers

### A) `fixed_size_overlap` (baseline)

- Window size: 280 characters  
- Overlap: 60 characters  
- Prefer whitespace break near window end  
- `section_path` always `body`  
- Records `char_start` / `char_end`

### B) `structure_aware` (comparison)

- Split on Markdown ATX headings (`#` … `######`)  
- Keep pipe-tables as atomic blocks when possible  
- If a section exceeds `max_chars=400`, fall back to 280-char slices inside that section  
- Populate `content_kind`, `table_id`, `table_headers`, `table_caption` when applicable  
- OCR docs keep `ocr_method` / `ocr_quality` on every chunk

## Metadata contract

See `schemas/CHUNK_METADATA_SCHEMA.json`. Required fields include provenance (`source_id`, `source_uri`, `permission_status`, `retrieved_at`, `document_hash`), chunker identity, sizes, and `text`.

Unknown optional values are JSON `null`.

## Reproduction

```powershell
python -m src.ingestion.run_phase2_chunking
python -m pytest -q tests/test_phase2_chunking.py
```

## Non-goals (this phase)

- Live network crawl of TGJU/Estjt  
- Production OCR engine (Tesseract etc.) — simulated transcript only  
- Embedding index rebuild (uses Phase 0 stack later)  
- Mixing Divar asking prices into the knowledge corpus
