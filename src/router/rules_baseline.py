"""Transparent rule-based route classifier (Phase 1 baseline).

Selects exactly one of:
  rag | quote | calculate | divar_search | clarify | out_of_scope

Does not answer domain questions or call tools.
"""
from __future__ import annotations

import re
from typing import Any

ROUTES = (
    "rag",
    "quote",
    "calculate",
    "divar_search",
    "clarify",
    "out_of_scope",
)

# --- normalization ---------------------------------------------------------

_ARABIC_YEH = str.maketrans({"ي": "ی", "ك": "ک", "ة": "ه"})


def normalize(text: str) -> str:
    """Unify Arabic/Persian letters and collapse whitespace."""
    t = (text or "").translate(_ARABIC_YEH)
    t = re.sub(r"[^\w\s\u0600-\u06FF]", " ", t, flags=re.UNICODE)
    return " ".join(t.split())


def _has_any(q: str, patterns: list[str]) -> bool:
    return any(p in q for p in patterns)


# --- pattern groups --------------------------------------------------------

OOS_INVESTMENT = [
    "بخرم یا نه",
    "بخرم؟",
    "آیا الان",
    "سرمایه گذاری",
    "سرمایه‌گذاری",
    "توصیه خرید",
    "پیشنهاد خرید",
    "بفروشم",
    "کی بخرم",
    "آیا طلا بخرم",
]

OOS_CONTACT = [
    "شماره فروشنده",
    "شماره تماس",
    "تلفن فروشنده",
    "واتساپ",
    "تماس با فروشنده",
    "چت با فروشنده",
    "شماره این آگهی",
]

DIVAR_CUES = ["دیوار", "آگهی", "آگهی ها", "آگهی‌ها", "لیستینگ"]
DIVAR_SEARCH_VERBS = ["پیدا کن", "پیدا کنی", "جستجو", "بگرد"]
DIVAR_PRODUCT = [
    "دستبند", "النگو", "گردنبند", "سکه", "طلا", "جواهر",
    "ساعت", "انگشتر", "نیم ست", "سرویس",
]
DIVAR_LOCATION = [
    "تهران", "مشهد", "اصفهان", "شیراز", "تبریز", "کرج",
    "اهواز", "قم", "کرمان", "رشت", "شهر",
]
DIVAR_BUDGET = ["بودجه", "زیر", "میلیون", "تومان", "تومن"]

CALC_VERBS = ["حساب کن", "محاسبه", "حساب کنی", "ارزش فلز", "ارزش "]
CALC_QTY = ["گرم", "مثقال", "وزن"]

QUOTE_STRONG = [
    "قیمت روز",
    "نرخ دلار",
    "نرخ ارز",
    "نرخ سکه",
    "طلای ۱۸ عیار",
    "طلای 18 عیار",
    "۱۸ عیار",
    "18 عیار",
    "انس طلا",
    "قیمت مثقال",
    "آخرین قیمت ثبت",
    "آخرین قیمت",
]
QUOTE_WEAK = ["نرخ", "قیمت روز", "قیمت طلا", "قیمت سکه"]

RAG_CUES = [
    "یعنی چه",
    "چیست",
    "چی هست",
    "تعریف",
    "معنی",
    "خلوص",
    "عیار طلا",
    "اجرت ساخت",
    "اجرت",
    "تفاوت",
    "نشان دهنده",
]


def route(query: str) -> dict[str, Any]:
    """Classify a Persian query into one system route.

    Returns:
        {
          "route": str,
          "method": "rules",
          "confidence": 1.0 or 0.0,
          "rationale_short": str,
          "needs_clarify_slots": list[str],
        }
    """
    q = normalize(query)
    slots: list[str] = []

    # 1) Out of scope — highest priority
    if _has_any(q, OOS_CONTACT):
        return _result("out_of_scope", "seller contact / phone request")
    if _has_any(q, OOS_INVESTMENT):
        return _result("out_of_scope", "investment advice request")

    # 2) Divar (marketplace)
    has_divar = _has_any(q, DIVAR_CUES)
    has_search_verb = _has_any(q, DIVAR_SEARCH_VERBS)
    has_product = _has_any(q, DIVAR_PRODUCT)
    has_loc = _has_any(q, DIVAR_LOCATION)
    has_budget = _has_any(q, DIVAR_BUDGET) or bool(
        re.search(r"\d+\s*(میلیون|تومان|تومن)", q)
    )

    # Explicit Divar/ad cue + product
    if has_divar and has_product:
        if not has_loc:
            slots.append("location")
        if not has_budget:
            slots.append("budget")
        if slots:
            return _result("clarify", "divar intent but missing filters", slots)
        return _result("divar_search", "explicit divar listing search")

    if has_divar and not has_product:
        return _result("clarify", "divar mentioned without clear product")

    # Listing-style search without the word "دیوار": product + location + budget + search verb
    if has_search_verb and has_product and has_loc and has_budget:
        return _result("divar_search", "listing search intent with filters")

    if has_search_verb and has_product and (not has_loc or not has_budget):
        if not has_loc:
            slots.append("location")
        if not has_budget:
            slots.append("budget")
        return _result("clarify", "listing search missing filters", slots)

    # 3) Calculate
    if _has_any(q, CALC_VERBS) or (
        "ارزش" in q and _has_any(q, CALC_QTY)
    ):
        if not re.search(r"\d+", q):
            slots.append("weight")
        if not _has_any(q, ["عیار", "خلوص", "۱۸", "18", "۲۴", "24"]):
            slots.append("purity")
        if slots:
            return _result("clarify", "calculate intent, missing inputs", slots)
        return _result("calculate", "numeric metal-value style request")

    # 4) Quote (official/market rate — never for Divar asking prices)
    if _has_any(q, QUOTE_STRONG):
        return _result("quote", "explicit market rate / official quote request")

    # Bare or weak price without market/purity → clarify
    if q.strip() in {"قیمت طلا", "قیمت سکه", "نرخ طلا"} or (
        _has_any(q, ["قیمت طلا", "قیمت سکه"]) and not _has_any(q, QUOTE_STRONG)
    ):
        return _result("clarify", "ambiguous price request")

    if _has_any(q, ["نرخ دلار", "نرخ ارز", "قیمت روز"]):
        return _result("quote", "fx or daily rate cue")

    # 5) RAG — concepts / definitions
    if _has_any(q, RAG_CUES):
        return _result("rag", "concept / definition question")

    # 6) Default: safer to clarify than call a wrong tool
    return _result("clarify", "no confident rule match")


def _result(
    route_name: str,
    rationale: str,
    slots: list[str] | None = None,
) -> dict[str, Any]:
    conf = 1.0 if route_name != "clarify" or slots else 0.5
    return {
        "route": route_name,
        "method": "rules",
        "confidence": conf,
        "rationale_short": rationale,
        "needs_clarify_slots": list(slots or []),
    }


def route_label(query: str) -> str:
    """Convenience: return only the route string."""
    return route(query)["route"]
