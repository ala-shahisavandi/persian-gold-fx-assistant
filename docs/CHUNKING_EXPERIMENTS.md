# Phase 2 — Chunking experiments

**Date:** 2026-12-29  
**Corpus:** 3 synthetic documents in `data/raw/`  
**Run:** `python -m src.ingestion.run_phase2_chunking`

## Parameters

| Chunker | Key parameters | Version |
|---------|----------------|---------|
| fixed_size_overlap | size=280, overlap=60 | 1.0.0 |
| structure_aware | max_chars=400, oversized_fallback=280 | 1.0.0 |

## Size distribution

Filled automatically in `reports/phase-2-chunk-stats.json` after each run. Typical educational run:

- Fixed-size produces more, more uniform chunks.
- Structure-aware produces fewer chunks aligned to headings/tables; long sections may split via fallback.

## Boundary behaviour

| Scenario | Fixed-size | Structure-aware |
|----------|------------|-----------------|
| Heading mid-window | May split heading from body | Section starts at heading |
| Markdown table | May cut across rows | Prefers whole table block |
| OCR page | Same sliding window | Single section unless headings present |
| Very long section | Continues windows | Fallback fixed slices inside section |

## Retrieval probe (lexical)

Four Persian probes in `reports/phase-2-retrieval.csv`:

- عیار طلا چیست  
- اجرت ساخت چیست  
- نرخ ارز چه نسبتی است  
- تازگی قیمت  

Metric here is only **needle presence in top-1 text** (sanity), not a claim of production Recall@k. Full embedding evaluation remains Phase 0/4 tooling on approved text.

## Lost context / overlap redundancy

- Fixed-size: overlap=60 reduces boundary loss for short definitions but duplicates tokens across adjacent chunks.
- Structure-aware: less token duplication; risk is oversized sections that fallback-split without overlap.

## Decision for later phases

Use **structure-aware** as default for Markdown knowledge pages (better provenance via `section_path` and tables). Keep fixed-size as baseline control in comparisons. Re-run both when approved Estjt/TGJU text replaces synthetic fixtures.
