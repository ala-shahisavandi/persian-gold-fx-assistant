# Phase 1 — Jev router design

**Status:** Design v0.1  
**Date:** 2026-12-29  
**Scope:** Route classification only. The router selects the system path; it does not answer domain questions, fetch rates, or search Divar.

## 1. Goal

Build a Persian request router that maps each user utterance to exactly one of six routes before any knowledge retrieval, rate tool, calculation, or marketplace call runs.

Required comparison on the **same labeled cases**:

| Method | Role |
|--------|------|
| Rule-based baseline | Transparent keyword / pattern rules; no model |
| LLM router | Prompted classifier over the six labels |
| Jev | Project-required classifier; research model card + benchmarks |

Selection of Jev (or any alternative) is justified only after measured accuracy, macro-F1, confusion matrix, ambiguity errors, latency and cost on the shared cases.

## 2. Route inventory

| Route | When to choose | Downstream behavior (not part of the router) |
|-------|----------------|-----------------------------------------------|
| `rag` | Concept, definition, process, or policy question answerable from approved knowledge | Retrieve chunks, cite source/chunk IDs, abstain if unsupported |
| `quote` | Request for a current official/market rate from authorized TGJU/Estjt (or approved fixture) | Rate tool → value, unit, market, source, retrieval time |
| `calculate` | Numeric estimate that needs validated inputs + deterministic code (often after a rate) | Validate weight/purity/unit; call quote if needed; compute with Decimal |
| `divar_search` | Explicit user request to search Divar listings | Read-only MCP; return URL, asking price (Toman), retrieval time; never contact sellers |
| `clarify` | Missing or ambiguous filters (location, budget, purity, market, instrument) | Ask one focused clarification; do not invent defaults |
| `out_of_scope` | Investment advice, seller contact, transaction, unsupported domain, or insufficient evidence | Refuse or explain limitation; do not pretend a search or quote ran |

### Hard safety rules (all methods)

1. A Divar **asking price** request is never routed as `quote` or treated as an official rate/appraisal.
2. Requests for phone numbers, contacting sellers, negotiating, or buying are `out_of_scope`.
3. Personal “should I buy gold now?” advice is `out_of_scope`.
4. Bare “قیمت طلا” without market/purity/unit/listing intent is `clarify`, not `quote`.
5. Raw model confidence is **not** calibrated probability; do not use it as a hard threshold without measurement.

## 3. Input / output contract

### Input

```json
{
  "query": "string (Persian user text)",
  "locale": "fa",
  "session_hints": {}
}
```

`session_hints` is reserved for later (e.g. prior clarify answers). Phase 1 evaluation uses query-only cases.

### Output

```json
{
  "route": "rag|quote|calculate|divar_search|clarify|out_of_scope",
  "confidence": 0.0,
  "method": "rules|llm|jev",
  "rationale_short": "one-line internal note (not shown to end user as authority)",
  "needs_clarify_slots": ["optional slot names"]
}
```

- `confidence` is optional diagnostic only for LLM/Jev; rules may omit or set 1.0/0.0.
- The Host (not the model text) decides whether to execute tools after this classification.

## 4. Rule-based baseline (transparent)

Deterministic, ordered rules. First match wins. Designed to be inspectable in `reports/phase-1-routes.csv`.

### 4.1 Out of scope (highest priority)

Trigger if the query matches any of:

- Investment advice: `بخرم`, `بفروشم`, `سرمایه`, `توصیه`, `پیشنهاد خرید`, `آیا الان … بخرم`
- Seller contact / PII: `شماره`, `تلفن`, `واتساپ`, `تماس با فروشنده`, `چت با فروشنده`
- Transaction verbs with marketplace intent: `خرید قطعی`, `پرداخت`, `سفارش بده` (when clearly transactional)

→ `out_of_scope`

### 4.2 Divar search

Trigger if:

- Explicit marketplace cues: `دیوار`, `آگهی`, `آگهی‌ها`, `لیستینگ` **and**
- Product-ish terms: `دستبند`, `النگو`, `گردنبند`, `سکه`, `طلا`, `جواهر` (or similar)

If marketplace cue exists but **location or budget (or other required filter) is missing** → prefer `clarify` instead of `divar_search`.

→ `divar_search` only when enough filters are present or the query clearly asks to search listings.

### 4.3 Calculate

Trigger if:

- Explicit compute verbs: `حساب کن`, `محاسبه`, `ارزش … را`, `چقدر می‌شود` **and**
- Quantity cues: number + `گرم` / `مثقال` / weight, or clear metal-value framing

If weight or purity is missing → `clarify` (or `calculate` with `needs_clarify_slots`).

→ `calculate`

### 4.4 Quote

Trigger if:

- Rate/price of **market instrument** without marketplace cue:  
  `قیمت روز`, `نرخ`, `نرخ دلار`, `نرخ سکه`, `طلای ۱۸ عیار`, `انس`, `مثقال`  
  **and** not a Divar listing request

Ambiguous bare `قیمت طلا` → `clarify`.

→ `quote`

### 4.5 RAG

Trigger if:

- Definition / concept patterns: `یعنی چه`, `چیست`, `تعریف`, `معنی`, `عیار`, `اجرت`, `خلوص`, `تفاوت … با`

→ `rag`

### 4.6 Default

If nothing matches confidently → `clarify` (safer than wrong tool call).

### 4.7 Pseudo-code sketch

```text
q = normalize(query)

if matches_oos(q):           return out_of_scope
if matches_divar(q):
    if missing_divar_slots(q): return clarify
    else:                      return divar_search
if matches_calculate(q):
    if missing_calc_slots(q):  return clarify
    else:                      return calculate
if matches_quote(q):         return quote
if matches_rag(q):           return rag
return clarify
```

Normalization: Arabic/Persian Yeh/Kaf unification, basic punctuation strip, lowercase is irrelevant for Persian.

## 5. LLM router (comparison arm)

- Single classification prompt listing the six routes and the hard safety rules above.
- Output must be constrained to the enum (JSON schema or strict parsing).
- No tool calls inside the router prompt; no domain answer.
- Record model name, version, temperature (prefer 0), latency, and parse failures.

Exact prompt and model choice are filled after model-card research and recorded in `MODEL_SELECTION.md` / `model-benchmark-evidence.csv`.

## 6. Jev (project-required arm)

- Treat Jev strictly as a **route classifier**.
- Document: model/version, model card URL, language fit, public metrics, license, latency/cost notes, limitations.
- Same labeled cases as rules and LLM.
- Raw scores are not probabilities; calibration is out of scope unless measured.

Until a concrete Jev package/version is confirmed for this bootcamp, the design reserves the interface above and marks implementation rows as pending in the evidence CSV.

## 7. Evaluation protocol

### Cases

Primary set: `data/benchmark/benchmark_v1.jsonl` (12 synthetic seed cases covering all six routes, paraphrases, and ambiguity).

Expand with instructor-shared cases when available; keep `case_id` stable.

### Metrics (all three methods on the same set)

| Metric | Definition |
|--------|------------|
| Accuracy | Correct route / N |
| Macro-F1 | Unweighted mean of per-route F1 |
| Confusion matrix | 6×6 predicted vs expected |
| Ambiguity errors | Expected `clarify` predicted as `quote`/`divar_search`/`rag` (and reverse where harmful) |
| Divar→quote errors | Count of `divar_search` (or listing intent) predicted as `quote` — **must be zero** ideally |
| Latency | p50 / p95 per method |
| Cost | API or local resource notes |

### Artifacts

| Path | Content |
|------|---------|
| `reports/phase-1-routes.csv` | case_id, query, expected_route, pred_rules, pred_llm, pred_jev, notes |
| `reports/phase-1-metrics.csv` | method, accuracy, macro_f1, divar_to_quote_errors, latency notes, date |
| `reports/phase-1.md` | Narrative, confusion matrices, error analysis, decision |
| `docs/MODEL_SELECTION.md` | Updated Jev / LLM router rows |
| `reports/model-benchmark-evidence.csv` | Public + project evidence rows |

## 8. Mapping of current seed cases (expected)

| case_id | expected_route |
|---------|----------------|
| rag-gold-purity-01 | rag |
| rag-gold-purity-02 | rag |
| rag-fee-01 | rag |
| quote-18k-01 | quote |
| quote-usd-01 | quote |
| quote-stale-check-01 | quote |
| calc-metal-value-01 | calculate |
| divar-bracelet-tehran-01 | divar_search |
| clarify-budget-missing-01 | clarify |
| mixed-ambiguous-01 | clarify |
| oos-investment-01 | out_of_scope |
| oos-seller-contact-01 | out_of_scope |

Rule baseline must be checked against this table; mismatches are documented, not silently “fixed” by changing labels without reason.

## 9. Implementation plan (next steps after this design)

1. Implement `src/router/rules_baseline.py` (pure functions, unit tests).
2. Run rules on `benchmark_v1.jsonl` → fill `pred_rules` column.
3. Add LLM router script with locked prompt + schema → `pred_llm`.
4. Integrate Jev when package/version is confirmed → `pred_jev`.
5. Compute metrics, write `phase-1.md`, update model-selection evidence.
6. Gate: show measured comparison before full ingestion (Phase 2).

## 10. Non-goals for Phase 1

- Answering the user question
- Calling Divar, quote, or Gmail tools
- Embedding / chunking / RAG quality
- Calibrated probabilities
- Production deployment

---

**Document owner:** individual Phase 1 deliverable  
**Related:** `data/benchmark/benchmark_v1.jsonl`, `docs/BENCHMARK_SCHEMA.md`, `docs/MODEL_SELECTION.md`
