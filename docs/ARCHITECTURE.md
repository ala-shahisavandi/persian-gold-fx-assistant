# Persian Gold & FX Assistant — Phase 0 architecture

[Conceptual diagram](../images/Project-Definition4-conceptual-architecture.svg) · [Mermaid source](../images/Project-Definition4-conceptual-architecture.mmd)

## Implemented boundary

`python -m src.ingestion.crawl_sources` reads an in-memory synthetic index and allowlisted article once per URL. `data/fixtures/demo_articles.jsonl` records a synthetic URL, local read time (UTC), MIME type, SHA-256 of UTF-8 HTML, title and text. It is not approved source evidence. No network transport is enabled. Run `python -m pytest -q tests/test_phase0_crawl.py`.

## Target design (not yet verified)

- Local Windows deployment: Uvicorn/FastAPI with streaming chat, Qdrant Local Mode, no Docker. This deviates from the container delivery requirement.
- Router distinguishes knowledge, current rates, calculations, read-only listings and mixed queries. Clarify ambiguous instrument, unit or location. Validate inputs and tool responses before synthesis.
- Knowledge ingestion: register permissions first; restrict remote requests to coordinated URLs and methods, enforce rate limits, exclude personal data and record provenance. Use approved timestamped snapshots only with documented substitution. Normalize Persian text, deduplicate, chunk, embed and index with source metadata. Cite retrieved evidence; abstain without support.
- Current prices: authorized source → rate extractor → unit, currency, source time and freshness validation → MCP tool. Never substitute vector hits or synthetic fixtures for live quotes. Use Decimal for calculations. Report unavailable or stale data explicitly.
- Divar MCP is read-only. Separate seller quotes from market rates. Return listing links and retrieval time. No personal data or credentials in logs.
- MCP: Divar discovery recorded; Gmail pending approved endpoint. Vector KB prototype (synthetic) and offline rate extraction are measured; see `docs/PHASE0_VECTOR_KB.md` and `docs/PHASE0_FEASIBILITY.md`. Live Estjt/TGJU access, approved source content, model selection decisions and durable Docker delivery remain pending. Diagrams describe the target architecture.
