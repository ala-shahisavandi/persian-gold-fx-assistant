"""Run rule baseline on benchmark_v1.jsonl and write phase-1-routes.csv."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from src.router.rules_baseline import route

ROOT = Path(__file__).resolve().parents[2]
BENCHMARK = ROOT / "data" / "benchmark" / "benchmark_v1.jsonl"
OUT = ROOT / "reports" / "phase-1-routes.csv"


def main() -> None:
    rows = []
    with BENCHMARK.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            case = json.loads(line)
            pred = route(case["query"])
            rows.append(
                {
                    "case_id": case["case_id"],
                    "query": case["query"],
                    "expected_route": case["expected_route"],
                    "pred_rules": pred["route"],
                    "rules_rationale": pred["rationale_short"],
                    "rules_slots": "|".join(pred["needs_clarify_slots"]),
                    "pred_llm": "",
                    "pred_jev": "",
                    "notes": case.get("notes", ""),
                }
            )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "case_id",
        "query",
        "expected_route",
        "pred_rules",
        "rules_rationale",
        "rules_slots",
        "pred_llm",
        "pred_jev",
        "notes",
    ]
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    correct = sum(1 for r in rows if r["pred_rules"] == r["expected_route"])
    print(f"Wrote {OUT}")
    print(f"Rules accuracy: {correct}/{len(rows)}")


if __name__ == "__main__":
    main()
