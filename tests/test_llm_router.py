"""Tests for LLM router fixture mode (no network required)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.router.llm_router import route, route_label
from src.router.rules_baseline import ROUTES

ROOT = Path(__file__).resolve().parents[1]
BENCHMARK = ROOT / "data" / "benchmark" / "benchmark_v1.jsonl"


def test_fixture_covers_seed_benchmark():
    cases = [
        json.loads(line)
        for line in BENCHMARK.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    misses = []
    for c in cases:
        pred = route_label(c["query"], use_api=False)
        if pred != c["expected_route"]:
            misses.append((c["case_id"], c["expected_route"], pred))
    assert misses == [], misses


def test_contract():
    out = route("قیمت طلا", use_api=False)
    assert out["route"] in ROUTES
    assert out["method"] == "llm_fixture"
