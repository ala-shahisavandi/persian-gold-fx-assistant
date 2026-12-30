# Phase 2.7 — PDF lexical smoke test

Run `python -m src.evaluation.pdf_retrieval` after Phase 2.6. Each run replaces reports/phase27_pdf_retrieval_v1.csv only. Run `python -m pytest -q tests/test_phase27_pdf_retrieval.py`.

Six hand-written cases over three synthetic chunks from one PDF. Each gold label identifies the evidence chunk, not an answer. Compare unchanged Phase 2 lexical scoring against the same scorer after case folding, Persian/Arabic digit conversion, Arabic yeh/kaf mapping and ZWNJ splitting on both sides. Zero scores are excluded. Ties preserve JSONL order. Page Hit@1 is weaker than chunk Hit@1. Recall@3 covers the whole pool if all scores are positive. Cases 3 and 4 share a table and are not independent evidence of generalization. Case 6 requires numerical evidence in English despite overlapping Persian prose. This is not answer extraction, semantic retrieval or a production estimate.
