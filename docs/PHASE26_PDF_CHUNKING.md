# Phase 2.6 — Offline PDF chunking

Run `python -m src.ingestion.pdf_chunking` from the repository root after Phase 2.5. Requires jsonschema and the local fixture plus reports/phase25_pdf_demo.json. No OCR rerun or network is needed. Run `python -m pytest -q tests/test_phase26_pdf_chunking.py`.

This adapter is intentionally limited to the reviewed synthetic two-page PDF (SHA-256 checked). It trusts the local extraction report, records its hash, and checks page order, permission, non-live flags and layout. It does not prove that the report was generated from those PDF bytes. Only a single heading followed by the exact flattened 3-by-2 table is split; ambiguous layouts fail. Page 2 preserves Persian line order. Native text has null ocr_method. No OCR quality grade is inferred.

Expected outputs: data/processed/phase26_pdf_chunks.jsonl (heading, table, OCR prose) and reports/phase26_pdf_chunk_stats.json. Reruns replace these outputs only. retrieved_at is local ingestion time in UTC; IDs identify stable positions within this fixture. document_hash is SHA-256 of the PDF bytes. Schema: schemas/CHUNK_METADATA_SCHEMA.json, Draft 2020-12. The baseline corpus is not indexed or modified. No retrieval or general OCR accuracy claim.
