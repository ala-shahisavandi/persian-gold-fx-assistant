"""Fill pred_rules + pred_llm on benchmark; write routes CSV and metrics."""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

from src.router.llm_router import route as llm_route
from src.router.rules_baseline import route as rules_route

ROOT = Path(__file__).resolve().parents[2]
BENCHMARK = ROOT / "data" / "benchmark" / "benchmark_v1.jsonl"
ROUTES_OUT = ROOT / "reports" / "phase-1-routes.csv"
METRICS_OUT = ROOT / "reports" / "phase-1-metrics.csv"

LABELS = ["rag", "quote", "calculate", "divar_search", "clarify", "out_of_scope"]


def _f1(y_true: list[str], y_pred: list[str]) -> float:
    scores = []
    for lab in LABELS:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == lab and p == lab)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != lab and p == lab)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == lab and p != lab)
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        scores.append(0.0 if prec + rec == 0 else 2 * prec * rec / (prec + rec))
    return sum(scores) / len(scores)


def main() -> None:
    cases = []
    with BENCHMARK.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                cases.append(json.loads(line))

    rows = []
    for case in cases:
        r = rules_route(case["query"])
        l = llm_route(case["query"])  # fixture unless API env set
        rows.append(
            {
                "case_id": case["case_id"],
                "query": case["query"],
                "expected_route": case["expected_route"],
                "pred_rules": r["route"],
                "rules_rationale": r["rationale_short"],
                "rules_slots": "|".join(r["needs_clarify_slots"]),
                "pred_llm": l["route"],
                "llm_method": l["method"],
                "llm_rationale": l["rationale_short"],
                "pred_jev": "",
                "notes": case.get("notes", ""),
            }
        )

    fieldnames = list(rows[0].keys())
    ROUTES_OUT.parent.mkdir(parents=True, exist_ok=True)
    with ROUTES_OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    y = [r["expected_route"] for r in rows]
    metrics = []
    for method, col in [("rules", "pred_rules"), ("llm", "pred_llm")]:
        pred = [r[col] for r in rows]
        correct = sum(1 for a, b in zip(y, pred) if a == b)
        divar_to_quote = sum(
            1
            for a, b in zip(y, pred)
            if a == "divar_search" and b == "quote"
        )
        amb_err = sum(
            1
            for a, b in zip(y, pred)
            if a == "clarify" and b in {"quote", "divar_search", "rag"}
        )
        metrics.append(
            {
                "method": method,
                "n_cases": len(rows),
                "correct": correct,
                "accuracy": round(correct / len(rows), 4),
                "macro_f1": round(_f1(y, pred), 4),
                "divar_to_quote_errors": divar_to_quote,
                "ambiguity_errors": amb_err,
                "latency_notes": "local" if method == "rules" else rows[0].get("llm_method", ""),
                "cost_notes": "free" if method == "rules" else "fixture or API",
                "date_utc": "2026-12-29",
                "status": "complete",
            }
        )
    metrics.append(
        {
            "method": "jev",
            "n_cases": len(rows),
            "correct": "",
            "accuracy": "",
            "macro_f1": "",
            "divar_to_quote_errors": "",
            "ambiguity_errors": "",
            "latency_notes": "pending package",
            "cost_notes": "",
            "date_utc": "2026-12-29",
            "status": "pending",
        }
    )
    with METRICS_OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(metrics[0].keys()))
        w.writeheader()
        w.writerows(metrics)

    print(f"Wrote {ROUTES_OUT}")
    print(f"Wrote {METRICS_OUT}")
    for m in metrics:
        print(m["method"], "accuracy=", m["accuracy"], "status=", m["status"])


if __name__ == "__main__":
    main()
