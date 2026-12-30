"""Evaluate the synthetic Phase 2 corpus only. No network or model needed."""
import csv
import json
from pathlib import Path
from statistics import mean

from src.ingestion.run_phase2_chunking import lexical_retrieve

ROOT = Path(__file__).resolve().parents[2]


def load(path):
    return [json.loads(line) for line in (ROOT / path).read_text(encoding='utf-8-sig').splitlines() if line.strip()]


def metrics(ids, gold):
    if not gold:
        raise ValueError('Missing gold labels')
    rank = next((i for i, key in enumerate(ids[:3], 1) if key in gold), None)
    return {'hit@1': int(rank == 1), 'recall@3': len(set(ids[:3]) & gold) / len(gold),
            'mrr@3': 1 / rank if rank else 0}


def evaluate():
    chunks = load('data/processed/chunks.jsonl')
    cases = load('data/benchmark/retrieval_demo_v1.jsonl')
    keys = {c['chunk_id'] for c in chunks}
    if len(keys) != len(chunks) or not all(c['permission_status'] == 'synthetic_demo' and c['is_live'] is False for c in chunks):
        raise ValueError('Expected unique synthetic demo chunks only')
    for method in ('fixed_size_overlap', 'structure_aware'):
        pool = [c for c in chunks if c['chunker_name'] == method]
        for case in cases:
            labels = set(case['gold_chunk_ids'])
            if not labels <= keys:
                raise ValueError('Stale labels: ' + case['case_id'])
            gold = labels & {c['chunk_id'] for c in pool}
            hits = lexical_retrieve(pool, case['query'], k=3)
            ids = [h['chunk_id'] for h in hits if h['score'] > 0]
            yield dict(method=method, case_id=case['case_id'], query=case['query'],
                       gold='|'.join(sorted(gold)), ranked='|'.join(ids), **metrics(ids, gold))


def main():
    rows = list(evaluate())
    path = ROOT / 'reports/phase-2-retrieval-demo-v1.csv'
    path.parent.mkdir(exist_ok=True)
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for method in sorted({r['method'] for r in rows}):
        print(method, {k: round(mean(r[k] for r in rows if r['method'] == method), 4)
                       for k in ('hit@1', 'recall@3', 'mrr@3')})


if __name__ == '__main__':
    main()
