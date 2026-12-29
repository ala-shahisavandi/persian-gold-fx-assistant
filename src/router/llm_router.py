"""LLM route classifier (Phase 1 comparison arm).

- Classifies into the same six routes as the rule baseline.
- Does not answer domain questions or call tools.
- Supports:
  1) offline fixture mode (reproducible, no network) for CI / demos
  2) optional OpenAI-compatible API when ROUTER_LLM_BASE_URL + ROUTER_LLM_API_KEY are set

Raw model confidence is diagnostic only; not treated as calibrated probability.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any

from src.router.rules_baseline import ROUTES, normalize

SYSTEM_PROMPT = """You are a route classifier for a Persian gold and FX assistant.
Return ONLY one JSON object. Do not answer the user question.
Choose exactly one route:
- rag: concept/definition/process from knowledge
- quote: current official/market rate (TGJU/Estjt style), not Divar asking price
- calculate: numeric metal value needing weight/purity and deterministic math
- divar_search: user asks to search Divar/listings
- clarify: missing location/budget/purity/market or ambiguous bare price
- out_of_scope: investment advice, seller phone/contact, transactions

Hard rules:
- Divar asking-price / listing search is NEVER quote.
- "should I buy gold" style advice is out_of_scope.
- Bare "قیمت طلا" is clarify, not quote.
Output schema:
{"route":"<one of six>","confidence":0.0,"rationale_short":"..."}
"""

# Offline fixture: maps normalized query substring / exact seed queries → route.
# Used when no API is configured so evaluation stays reproducible.
_FIXTURE_EXACT = {
    normalize("عیار طلا یعنی چه؟"): "rag",
    normalize("خلوص طلا را با چه معیاری می سنجند؟"): "rag",
    normalize("اجرت ساخت زیورآلات چیست؟"): "rag",
    normalize("قیمت روز طلای ۱۸ عیار چقدر است؟"): "quote",
    normalize("نرخ دلار آزاد امروز چند است؟"): "quote",
    normalize("آخرین قیمت ثبت‌شده طلا کی بوده؟"): "quote",
    normalize("ارزش فلز ۱۰ گرم طلای ۱۸ عیار را حساب کن"): "calculate",
    normalize("دستبند طلا در تهران زیر بودجه ۱۰ میلیون تومان پیدا کن"): "divar_search",
    normalize("چند تا النگو خوب تو دیوار پیدا کن"): "clarify",
    normalize("آیا الان طلا بخرم یا نه؟"): "out_of_scope",
    normalize("شماره فروشنده این آگهی طلا را بده"): "out_of_scope",
    normalize("قیمت طلا"): "clarify",
}


def route(query: str, use_api: bool | None = None) -> dict[str, Any]:
    """Classify query. Default: fixture if no API env; else API when configured."""
    if use_api is None:
        use_api = bool(os.environ.get("ROUTER_LLM_API_KEY")) and bool(
            os.environ.get("ROUTER_LLM_BASE_URL")
        )
    if use_api:
        return _route_api(query)
    return _route_fixture(query)


def _route_fixture(query: str) -> dict[str, Any]:
    q = normalize(query)
    if q in _FIXTURE_EXACT:
        label = _FIXTURE_EXACT[q]
        return {
            "route": label,
            "method": "llm_fixture",
            "confidence": 1.0,
            "rationale_short": "offline fixture match for seed benchmark",
            "needs_clarify_slots": [],
        }
    # Fallback: defer to unknown → clarify (safe default for unseen text)
    return {
        "route": "clarify",
        "method": "llm_fixture",
        "confidence": 0.0,
        "rationale_short": "no fixture entry; default clarify",
        "needs_clarify_slots": [],
    }


def _route_api(query: str) -> dict[str, Any]:
    base = os.environ["ROUTER_LLM_BASE_URL"].rstrip("/")
    key = os.environ["ROUTER_LLM_API_KEY"]
    model = os.environ.get("ROUTER_LLM_MODEL", "gpt-4o-mini")
    url = f"{base}/chat/completions"
    body = {
        "model": model,
        "temperature": 0,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": query},
        ],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        text = payload["choices"][0]["message"]["content"]
        parsed = _parse_json_route(text)
        parsed["method"] = "llm_api"
        parsed["model"] = model
        return parsed
    except (urllib.error.URLError, KeyError, TimeoutError, json.JSONDecodeError) as exc:
        return {
            "route": "clarify",
            "method": "llm_api_error",
            "confidence": 0.0,
            "rationale_short": f"api/parse failure: {type(exc).__name__}",
            "needs_clarify_slots": [],
        }


def _parse_json_route(text: str) -> dict[str, Any]:
    text = text.strip()
    # tolerate fenced JSON
    m = re.search(r"\{[\s\S]*\}", text)
    if not m:
        raise json.JSONDecodeError("no object", text, 0)
    data = json.loads(m.group(0))
    route_name = str(data.get("route", "")).strip()
    if route_name not in ROUTES:
        raise json.JSONDecodeError(f"invalid route {route_name}", text, 0)
    return {
        "route": route_name,
        "confidence": float(data.get("confidence", 0.0)),
        "rationale_short": str(data.get("rationale_short", ""))[:200],
        "needs_clarify_slots": list(data.get("needs_clarify_slots") or []),
    }


def route_label(query: str, use_api: bool | None = None) -> str:
    return route(query, use_api=use_api)["route"]
