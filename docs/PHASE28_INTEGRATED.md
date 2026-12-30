# Phase 2.8 — Offline mixed corpus smoke test

Run `python -m pytest tests/test_phase28_integrated.py -q` then `python -m src.evaluation.integrated` from the project root. The CSV is created exclusively at reports/phase28_integrated_v1.csv; existing reports are never replaced.

Phase 2.7 Windows evidence: 54 tests passed, pip check clean. Both uploaded 12-row CSVs matched replay. PDF-only raw vs normalized Hit@1 .50/.8333, page Hit@1 .8333/.8333, Recall@3 .8333/1, MRR@3 .6667/.9167. One synthetic PDF, three chunks; not a general quality estimate.

Mixed v1: 10 fixed OR 12 structure-aware chunks + the same three PDF chunks (base first). No indexing or source filtering. Two lexical modes inherited from Phase 2.7. Only positive scores count. Source scope controls scoring, not retrieval. General cases accept direct evidence across documents and languages. For numerical queries require an explicit percentage, not an inferred fraction. The simulated OCR transcript is separate from actual PDF OCR. Gold IDs are intersected with each pool. Hit@1 and MRR@3 use the first relevant result; Recall@3 measures the fraction of labeled chunks found, not answer accuracy. Macro averages include title lookup.

Cases 01–06 adapt demo v1 (04 clarified; PDF definitions merged into 01–02). Cases 07–10 adapt PDF 3–6, including exact title lookup 09. Cases 11–12 explicitly request PDF evidence. Labels are provisional; review before model selection. Related query pairs, small synthetic sample, overlap, score ties and unequal pool sizes limit inference. Do not compare these scores directly with isolated PDF scores. No live rates, generation, semantic search or production claims.
