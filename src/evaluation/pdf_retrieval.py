"""Offline single-PDF lexical retrieval smoke test."""
import csv
from statistics import mean

from src.evaluation.retrieval_demo import ROOT, load, metrics
from src.ingestion.pdf_chunking import EXPECTED, OUTPUT
from src.ingestion.run_phase2_chunking import lexical_retrieve

CASES = 'data/benchmark/pdf_retrieval_v1.jsonl'
REPORT = ROOT / 'reports/phase27_pdf_retrieval_v1.csv'
DIGITS = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩يك', '01234567890123456789یک')


def normalize(text):
    return text.casefold().translate(DIGITS).replace('\u200c', ' ')


def evaluate(chunks, cases):
    pages = {c['chunk_id']: c['page_number'] for c in chunks}
    if len(chunks) != 3 or len(pages) != 3 or not all(
        c['synthetic'] is True and c['is_live'] is False and
        c['permission_status'] == 'synthetic_demo' and c['document_hash'] == EXPECTED
        and c['source_type'] == 'pdf' for c in chunks
    ):
        raise ValueError('Expected three unique synthetic demo PDF chunks')
    if not cases or len({q['case_id'] for q in cases}) != len(cases):
        raise ValueError('Missing or duplicate cases')
    for method, transform in [('raw', str), ('normalized', normalize)]:
        pool = [dict(c, text=transform(c['text'])) for c in chunks]
        for q in cases:
            gold = q['gold']
            if gold not in pages or pages[gold] != q['page'] or not q['query'].strip():
                raise ValueError('Invalid case: ' + q['case_id'])
            hits = lexical_retrieve(pool, transform(q['query']), k=3)
            ids = [h['chunk_id'] for h in hits if h['score'] > 0]
            first = pages[ids[0]] if ids else None
            yield dict(method=method, **q, ranked='|'.join(ids), first_page=first,
                       page_hit1=int(first == q['page']), **metrics(ids, {gold}))


def main():
    rows = list(evaluate(load(OUTPUT), load(CASES)))
    with REPORT.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for method in ('raw', 'normalized'):
        print(method, {k: round(mean(r[k] for r in rows if r['method'] == method), 4)
                       for k in ('hit@1', 'page_hit1', 'recall@3', 'mrr@3')})
    for r in rows:
        if not r['hit@1']:
            print('MISS', r['method'], r['case_id'], r['ranked'])


if __name__ == '__main__':
    main()
