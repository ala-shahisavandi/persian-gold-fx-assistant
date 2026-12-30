"""Offline, read-only corpus comparison with an exclusive CSV output."""
import csv
from statistics import mean
from src.evaluation.pdf_retrieval import normalize, OUTPUT, EXPECTED
from src.evaluation.retrieval_demo import ROOT, load, metrics, lexical_retrieve

REPORT = ROOT / 'reports/phase28_integrated_v1.csv'
GROUPS = {'fixed_size_overlap': 10, 'structure_aware': 12}


def inputs():
    return (load('data/processed/chunks.jsonl'), load(OUTPUT),
            load('data/benchmark/integrated_v1.jsonl'))


def evaluate(base, pdf, cases):
    chunks = base + pdf
    keys = {c['chunk_id'] for c in chunks}
    pdf_keys = {c['chunk_id'] for c in pdf}
    if len(keys) != len(chunks) or not all(
        c['synthetic'] is True and c['is_live'] is False and
        c['permission_status'] == 'synthetic_demo' for c in chunks
    ):
        raise ValueError('Expected unique synthetic demo chunks')
    if len(base) != 22 or len(pdf) != 3 or not all(
        c['source_type'] == 'pdf' and c['document_hash'] == EXPECTED for c in pdf
    ):
        raise ValueError('Unexpected corpus')
    if len(cases) != 12 or len({q['case_id'] for q in cases}) != len(cases):
        raise ValueError('Expected 12 distinct cases')
    rows = []
    for group, size in GROUPS.items():
        pool = [c for c in base if c['chunker_name'] == group] + pdf
        if len(pool) != size + 3:
            raise ValueError('Invalid group size')
        available = {c['chunk_id'] for c in pool}
        for method, transform in [('raw', str), ('normalized', normalize)]:
            docs = [dict(c, text=transform(c['text'])) for c in pool]
            for q in cases:
                labels = set(q['gold_chunk_ids'])
                gold = labels & available
                if (not gold or not labels <= keys or not q['query'].strip() or
                        len(labels) != len(q['gold_chunk_ids']) or
                        q['scope'] not in ('general', 'pdf-only', 'pdf-title') or
                        (q['scope'] != 'general' and not labels <= pdf_keys)):
                    raise ValueError('Invalid labels: ' + q['case_id'])
                hits = lexical_retrieve(docs, transform(q['query']), k=3)
                ids = [h['chunk_id'] for h in hits if h['score'] > 0]
                rows.append(dict(group=group, method=method, case_id=q['case_id'],
                                 scope=q['scope'], query=q['query'], gold='|'.join(sorted(gold)),
                                 ranked='|'.join(ids), **metrics(ids, gold)))
    return rows


def main():
    rows = evaluate(*inputs())
    with REPORT.open('x', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for group in GROUPS:
        for method in ('raw', 'normalized'):
            subset = [r for r in rows if (r['group'], r['method']) == (group, method)]
            print(group, method, {k: round(mean(r[k] for r in subset), 4)
                                  for k in ('hit@1', 'recall@3', 'mrr@3')})
            print('MISS:', [r['case_id'] for r in subset if not r['hit@1']])


if __name__ == '__main__':
    main()
