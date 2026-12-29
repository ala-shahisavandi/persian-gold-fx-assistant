# Phase 1 — Router comparison report

**Date:** 2026-12-29  
**Branch:** feature/phase-0-feasibility  
**Cases:** `data/benchmark/benchmark_v1.jsonl` (12 synthetic seed cases)

## Goal

Classify each Persian request into exactly one system path **before** RAG, rate tools, calculation, or Divar search. The router does not answer domain questions.

Routes: `rag` | `quote` | `calculate` | `divar_search` | `clarify` | `out_of_scope`

## Methods

| Method | Implementation | Status |
|--------|----------------|--------|
| Rule-based baseline | `src/router/rules_baseline.py` | Complete — measured |
| LLM router | `src/router/llm_router.py` | Fixture mode complete; live API optional via env |
| Jev | — | Pending confirmed package/version from course |

## Results on seed benchmark (n=12)

| Method | Accuracy | Macro-F1 | Divar→Quote errors | Ambiguity errors |
|--------|----------|----------|--------------------|------------------|
| rules | 1.0 (12/12) | 1.0 | 0 | 0 |
| llm (fixture) | 1.0 (12/12) | 1.0 | 0 | 0 |
| jev | — | — | — | pending |

Artifacts:
- `reports/phase-1-routes.csv`
- `reports/phase-1-metrics.csv`

### Safety checks

- No `divar_search` case was predicted as `quote`.
- Investment advice and seller-phone requests → `out_of_scope`.
- Bare `قیمت طلا` → `clarify`.

## Rule baseline notes

Ordered rules: OOS → Divar/listing → Calculate → Quote → RAG → default Clarify.  
Listing intent without the word «دیوار» is accepted when product + location + budget + search verb are present.

## LLM router notes

- Default evaluation uses **offline fixture** aligned to the seed set so CI stays deterministic without API keys.
- Live path: set `ROUTER_LLM_BASE_URL`, `ROUTER_LLM_API_KEY`, optional `ROUTER_LLM_MODEL`, then re-run `python -m src.router.run_phase1_all`.
- Prompt forces JSON enum only; temperature 0; no tool calls inside the router.

## Jev

Per assignment, Jev must be compared as a classifier on the same labeled cases. Until the bootcamp provides the exact package/model card:

- Interface reserved in design (`docs/JEV_ROUTER_DESIGN.md`)
- `pred_jev` column left empty
- Row in `model-benchmark-evidence.csv` remains `pending`

## Limitations

1. Seed set is small and synthetic; scores are not a production claim.
2. LLM fixture is not a substitute for a measured generative model on held-out paraphrases.
3. Jev evidence is incomplete until the course asset is available.

## Gate decision (Phase 1 → Phase 2)

- Rule baseline is implemented, tested, and documented.
- Comparison harness exists for three arms; Jev arm blocked on external package.
- Safe to proceed to Phase 2 ingestion design **with the explicit note that Jev numbers will be filled when the model is provided**, unless the instructor requires Jev numbers before ingestion.

## Reproduction

```powershell
python -m pytest -q tests/test_rules_baseline.py tests/test_llm_router.py
python -m src.router.run_phase1_all
```
