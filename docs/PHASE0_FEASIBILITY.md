# Phase 0 — Feasibility summary

**Date:** 2026-12-29  
**Evidence paths:** `reports/phase-0-mcp-checks.csv`, `reports/phase-0-rate-extraction.csv`, `reports/phase-0-vector-retrieval.csv`, `docs/PHASE0_VECTOR_KB.md`, `docs/SOURCE_REGISTER.csv`, `docs/ACCESS_AND_PERMISSIONS.md`.

## Completed on this machine

| Area | Result |
|------|--------|
| Divar MCP | DISCOVERED (initialize + first-page tools/list). Tools listed; no search executed. |
| Rate extractor | Offline fixture path exercised; value/unit/source/time/parse status logged. |
| Crawler plumbing | Allowlist + synthetic fixture path; no live network collection. |
| Qdrant Local Mode | Temporary collection works for both lexical baseline and E5 ONNX. |
| Semantic embedding | `Xenova/multilingual-e5-small` (revision `761b726…`) runs offline on CPU. |
| Vector retrieval export | `phase-0-vector-retrieval.csv` + `phase0-vector-kb.sample.jsonl` produced. |
| Tests | `pytest` green (9 tests at last check). |
| Benchmark scaffold | Schema + 12 synthetic seed cases in `data/benchmark/benchmark_v1.jsonl`. |
| Model research log | Started in `docs/MODEL_SELECTION.md` + `reports/model-benchmark-evidence.csv`. |

## Blockers / pending (honest)

| Item | Status |
|------|--------|
| Instructor permission coordination for live Estjt/TGJU URLs | Not received → live crawl not enabled |
| Approved timestamped source fixtures | Not yet substituted; only synthetic demo exists |
| Gmail MCP endpoint / test identity | NOT_CHECKED — no approved config supplied |
| Shared instructor benchmark cases | Seed synthetic cases only; replace/expand when provided |
| Durable Qdrant + Docker delivery | Deferred to Phase 6; Local Mode used only for Phase 0 proof |
| Production embedding / reranker / generation / Jev choice | Smoke test only; public + controlled evidence still required |

## Explicit statements required by the assignment

- Synthetic documents are **not** approved Estjt/TGJU evidence.
- Perfect scores on four authored pairs do **not** select a model.
- Divar asking prices are **not** official rates or appraisals.
- No seller contact, no phone numbers, no transactions.
- No credentials or personal data are committed.

## Gate readiness (Phase 0)

| Gate item | Ready? |
|-----------|--------|
| MCP checks recorded | Yes (Divar); Gmail pending config |
| Permission register + access notes | Yes (interim; live methods blocked) |
| Reproducible crawl path | Yes (offline / fixture only) |
| Working Qdrant vector KB prototype with provenance | Yes (synthetic, documented) |
| Auditable price extraction | Yes (fixture path) |
| Model-research plan started | Yes |
| Approved source content in KB | No — waiting on permission / fixture |

This document is the interim feasibility record. It does not claim full Phase 0 completion until approved source content (or documented approved substitution) and Gmail check (or approved fallback) are in place.
