# Benchmark schema — Phase 0 (shared evaluation design)

**Status:** Draft v0.1  
**Date:** 2026-12-29  
**Purpose:** Define the structure of the shared Persian benchmark used for router, retrieval, answerability and tool evaluation. Cases are versioned in `data/benchmark/benchmark_v1.jsonl`.

## Design principles

- Every case has a stable `case_id`.
- Labels are explicit; ambiguous requests must be marked as such.
- Ground truth for knowledge answers cites approved source/chunk IDs only.
- Rate and Divar cases never treat asking prices as official quotes or appraisals.
- Fixtures are used when live services are unavailable; `is_live` is recorded.
- The same case set is reused across Phase 1 (router), Phase 3–4 (RAG) and Phase 5 (tools).

## Route labels (required by assignment)

| Route | Meaning |
|-------|---------|
| `rag` | Answer from approved knowledge with citations |
| `quote` | Authorized current rate (TGJU/Estjt or approved fixture) |
| `calculate` | Deterministic calculation from validated inputs |
| `divar_search` | User-requested read-only Divar listing search |
| `clarify` | Missing or ambiguous information; ask before acting |
| `out_of_scope` | Unsupported request or insufficient evidence |

## JSONL record schema

One JSON object per line. Required fields:

```json
{
  "case_id": "string (stable)",
  "version": "v1",
  "language": "fa",
  "query": "Persian user question",
  "expected_route": "rag|quote|calculate|divar_search|clarify|out_of_scope",
  "answerability": "answerable|partial|unanswerable",
  "gold_chunk_ids": ["optional list of chunk_ids for rag"],
  "gold_source_ids": ["optional list of source_ids"],
  "required_tools": ["optional tool names"],
  "notes": "short free text",
  "tags": ["optional keywords"],
  "is_paraphrase": false,
  "synthetic": true
}
```

### Field rules

| Field | Rule |
|-------|------|
| `case_id` | Unique, never reused for a different meaning |
| `expected_route` | Exactly one of the six labels above |
| `answerability` | `answerable` only when evidence or tool can fully support a reply |
| `gold_chunk_ids` | Empty for non-RAG routes; only approved chunk IDs later |
| `required_tools` | Empty for pure RAG/clarify/out_of_scope |
| `synthetic` | `true` for Phase 0 seed cases; set `false` when real approved cases are added |
| `is_paraphrase` | `true` when the query is a rewording of another case |

## Evaluation metrics (by component)

| Component | Metrics |
|-----------|---------|
| Router | Accuracy, macro-F1, confusion matrix, ambiguity errors |
| Retrieval | Recall@k, MRR, nDCG (k=1,2,5) |
| Answer | Citation support, faithfulness, abstention correctness |
| Tools | Route correctness, unit/source/freshness, safe failure modes |
| LLM judge | Agreement with human review on a fixed subset |

## Versioning

- File: `data/benchmark/benchmark_v1.jsonl`
- Schema changes require a new version (`v2`, …) and an entry in this document.
- Do not silently edit existing `case_id` meanings.

## Relation to model selection

Public benchmark / model-card evidence is recorded in `reports/model-benchmark-evidence.csv`.  
Controlled project results on this shared set are recorded in the same CSV under the `project_*` columns and summarized in `docs/MODEL_SELECTION.md`.
