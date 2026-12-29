# Persian Gold & FX Assistant — Individual Project Plan

Status: Draft v0.1 | Specification: Project 4 v8 | Date: 2026-12-29

## Goal
Build a Persian assistant that distinguishes documented knowledge, source-reported rates, calculations and user-requested marketplace searches. Cite evidence, ask for missing inputs and state when a reliable answer is unavailable. Do not provide personal investment advice or appraisals.

## Boundaries and dependencies
- Use only instructor-approved Estjt and TGJU URLs and methods. TGJU requires a coordinated crawler or authorized Web Service. Record rights and access evidence before collection. Never commit credentials or personal data.
- Keep knowledge in Qdrant, time-sensitive rates in the rate tool and listings in read-only Divar MCP. Label asking prices in Toman; never contact sellers.
- Use the approved Gmail MCP for confirmed draft creation only. Never read or send mail.
- Required inputs: coordinated URL list, permission evidence, MCP configuration, shared benchmark and approved fallback fixtures. Access and test results are unverified at planning time.

## Phase 0 work and acceptance criteria
1. Register permissions in docs/SOURCE_REGISTER.csv and docs/ACCESS_AND_PERMISSIONS.md. Test minimal Divar and Gmail operations; log date, tools, scopes, reachability and blockers in reports/phase-0-mcp-checks.csv. A local mock is not proof of connectivity.
2. Implement src/ingestion/crawl_sources.py with an approved allowlist and rate limits. Preserve title, canonical URL, retrieval timestamp, content type and hash. If blocked, record the reason and approved snapshot or fixture provenance. Never label a fixture as live.
3. Create data/processed/phase0-vector-kb.sample.jsonl with traceable source and chunk IDs. Embed cleaned samples, load Qdrant and run Persian queries. Record model, collection settings, reproduction commands and retrieved IDs in docs/PHASE0_VECTOR_KB.md and reports/phase-0-vector-retrieval.csv.
4. Implement src/tools/rate_extractor.py. Test valid, missing, ambiguous and stale rates. Log value, currency, unit, source URL, retrieval time, parse status and evidence reference in reports/phase-0-rate-extraction.csv.
5. Review the shared route, answerability, retrieval and tool cases. Document the schema in docs/BENCHMARK_SCHEMA.md and version the approved cases in data/benchmark/benchmark_v1.jsonl. Start docs/MODEL_SELECTION.md and reports/model-benchmark-evidence.csv for embeddings, rerankers, generation, judge and Jev. Separate published evidence from later controlled Persian measurements.
6. Document architecture in docs/ARCHITECTURE.md with editable Mermaid and SVG. Review evidence and unresolved blockers in docs/PHASE0_FEASIBILITY.md before proceeding.

## Delivery sequence after Phase 0 review
- Phase 1: Compare Jev, LLM and rule-based routers on the same labeled cases before full ingestion.
- Phase 2: Build reproducible ingestion and OCR, validate metadata and compare two chunkers.
- Phase 3: Deliver cited Persian baseline RAG and map prompt requirements to tests.
- Phase 4: Compare retrieval, reranking, rewriting, models and prompts on fixed data; evaluate the judge.
- Phase 5: Validate MCP tools for rates, calculations, read-only Divar searches and confirmed Gmail drafts.
- Phase 6: Package FastAPI with Docker Compose, measure caching and freshness, and run final evaluation.

## Reproducibility
Review required artifacts before each transition. Record date, versions, configuration and reproduction commands in each report. Keep untested results explicitly pending and distinguish approved substitutions from live checks.
