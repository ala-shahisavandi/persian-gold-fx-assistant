"""Export paired Phase 0 smoke tests, never the shared benchmark."""
import csv
import json
from datetime import datetime, timezone
from math import log2
from pathlib import Path


def metrics(rank):
    return (int(rank == 1), int(bool(rank)), 1 / rank if rank else 0,
            1 / log2(rank + 1) if rank else 0)


def main():
    root = Path('reports')
    records = []
    reference = None
    for mode in ('lexical', 'e5'):
        path = root / f'phase-0-synthetic_{mode}.json'
        report = json.loads(path.read_text(encoding='utf-8'))
        docs = report['documents']
        cases = [(r['query'], r['expected']) for r in report['results']]
        if report['synthetic'] is not True or not cases or report['collection'] != 'synthetic_' + mode:
            raise ValueError(path)
        if reference is not None and reference != (docs, cases):
            raise ValueError('Mismatched documents or queries')
        reference = docs, cases
        scores = []
        for row in report['results']:
            hits = row['hits']
            ids = [h['chunk_id'] for h in hits]
            if (len(ids) != 2 or len(set(ids)) != 2 or row['expected'] not in docs
                    or any(h['is_live'] is not False or h['source_id'] != 'synthetic_demo'
                           or docs[h['chunk_id']] != h['text'] for h in hits)):
                raise ValueError('Invalid synthetic top-2')
            rank = ids.index(row['expected']) + 1 if row['expected'] in ids else 0
            scores.append(metrics(rank))
            for position, hit in enumerate(hits, 1):
                records.append([path.name, report['model'], report.get('revision', ''),
                                report['collection'], report['size'], report['distance'],
                                row['query'], row['expected'], position, hit['source_id'],
                                hit['chunk_id'], hit['score'], False])
        print(mode, dict(zip(['Recall@1', 'Recall@2', 'MRR@2', 'nDCG@2'],
                             [sum(col)/len(scores) for col in zip(*scores)])))
    out = Path('data/processed/phase0-vector-kb.sample.jsonl')
    out.parent.mkdir(parents=True, exist_ok=True)
    csv_path = root / 'phase-0-vector-retrieval.csv'
    for target in (out, csv_path):
        if target.exists():
            raise FileExistsError(f'Back up and move existing output first: {target}')
    with out.open('x', encoding='utf-8') as f:
        for key, text in docs.items():
            f.write(json.dumps(dict(source_id='synthetic_demo', chunk_id=key, text=text,
                                    synthetic=True, is_live=False), ensure_ascii=False) + '\n')
    with csv_path.open('x', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow('input_report model revision collection dimensions distance query expected rank source_id chunk_id score is_live exported_utc'.split())
        stamp = datetime.now(timezone.utc).isoformat()
        writer.writerows(row + [stamp] for row in records)
    print(out, csv_path)


if __name__ == '__main__':
    main()
