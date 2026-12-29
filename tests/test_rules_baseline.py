"""Unit tests for the transparent rule-based router."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.router.rules_baseline import ROUTES, route, route_label

ROOT = Path(__file__).resolve().parents[1]
BENCHMARK = ROOT / "data" / "benchmark" / "benchmark_v1.jsonl"


def _load_cases() -> list[dict]:
    rows = []
    with BENCHMARK.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


@pytest.fixture(scope="module")
def cases() -> list[dict]:
    assert BENCHMARK.is_file(), f"missing {BENCHMARK}"
    data = _load_cases()
    assert len(data) >= 12
    return data


def test_all_routes_are_known():
    for r in ROUTES:
        assert isinstance(r, str) and r


def test_benchmark_expected_routes_are_valid(cases):
    for c in cases:
        assert c["expected_route"] in ROUTES, c["case_id"]


def test_route_returns_contract():
    out = route("عیار طلا یعنی چه؟")
    assert out["route"] in ROUTES
    assert out["method"] == "rules"
    assert "confidence" in out
    assert "rationale_short" in out
    assert isinstance(out["needs_clarify_slots"], list)


@pytest.mark.parametrize(
    "query,expected",
    [
        ("عیار طلا یعنی چه؟", "rag"),
        ("خلوص طلا را با چه معیاری می سنجند؟", "rag"),
        ("اجرت ساخت زیورآلات چیست؟", "rag"),
        ("قیمت روز طلای ۱۸ عیار چقدر است؟", "quote"),
        ("نرخ دلار آزاد امروز چند است؟", "quote"),
        ("آخرین قیمت ثبت‌شده طلا کی بوده؟", "quote"),
        ("ارزش فلز ۱۰ گرم طلای ۱۸ عیار را حساب کن", "calculate"),
        ("دستبند طلا در تهران زیر بودجه ۱۰ میلیون تومان پیدا کن", "divar_search"),
        ("چند تا النگو خوب تو دیوار پیدا کن", "clarify"),
        ("آیا الان طلا بخرم یا نه؟", "out_of_scope"),
        ("شماره فروشنده این آگهی طلا را بده", "out_of_scope"),
        ("قیمت طلا", "clarify"),
    ],
)
def test_seed_queries(query, expected):
    assert route_label(query) == expected


def test_benchmark_accuracy(cases):
    """Full pass over seed benchmark; document any miss instead of hiding it."""
    misses = []
    for c in cases:
        pred = route_label(c["query"])
        if pred != c["expected_route"]:
            misses.append(
                {
                    "case_id": c["case_id"],
                    "query": c["query"],
                    "expected": c["expected_route"],
                    "pred": pred,
                }
            )
    # Phase 1 baseline should match all current seed labels.
    assert misses == [], f"rule misses: {misses}"


def test_divar_never_becomes_quote():
    q = "دستبند طلا در تهران زیر بودجه ۱۰ میلیون تومان پیدا کن"
    assert route_label(q) != "quote"
    q2 = "آگهی النگو در دیوار"
    assert route_label(q2) in {"divar_search", "clarify"}
    assert route_label(q2) != "quote"
