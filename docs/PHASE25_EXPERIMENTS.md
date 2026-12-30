# Phase 2.5 — Offline PDF and retrieval experiments

Evidence: user-reported Windows run, base HEAD `059c0ca` plus untracked experiment files. HEAD alone does not contain these experiments.

## Environment

Python 3.12.7, PyMuPDF 1.28.2, Tesseract 5.4.0.20240606, Leptonica 1.84.1, pytest 9.2.0. Set TESSERACT_EXE to the executable and TESSDATA_PREFIX to the directory containing fas.traineddata. Do not commit personal environment scripts.

SHA-256 (observed, not independently authenticated):

- fas.traineddata: `DB1C0A91208AFF00D3CF1ED2C1D23F76419AFD5F024688B4F71ADC3F2CE4A505`
- data/fixtures/phase25_demo.pdf: `E8920CC422BB64B59C35FF661AD6E561B44F2A5D8207913BB9553DB373068136`

## Reproduction from repository root in the configured virtual environment

```powershell
python -m src.ingestion.pdf_demo
python -m src.evaluation.pdf_quality
python -m src.evaluation.retrieval_demo
python -m pytest -q -rs
python -m pip check
```

## Observed results

- `reports/phase25_pdf_demo.json`: page 1 native text and one table; page 2 Persian OCR.
- `reports/phase25_pdf_quality.json`: page 2 CER 0 and WER 0 after whitespace collapse. Page 1 native table: 6/6 correct cells. This is one clean synthetic document, not a scanned-table test or a general estimate of OCR accuracy.
- `reports/phase-2-retrieval-demo-v1.csv`: separate lexical retrieval experiment, six cases per method, 12 unique method-case pairs. Fixed overlap: Hit@1 0.8333, Recall@3 0.9167, MRR@3 0.8889. Structure-aware: 1.0 for each. Review demo-4 freshness labels before expanding the benchmark. No PDF retrieval or dense retrieval claims.
- 42 tests passed in 4.87 seconds, including six PDF/quality tests. pip check reported no broken requirements.

## Next integration gate

Keep PDF chunks separate from the baseline corpus. Validate against the existing schema, preserve page provenance and table headers, avoid duplicate table text, and mark synthetic content as non-live. Do not infer a general OCR quality rating from this single fixture.
