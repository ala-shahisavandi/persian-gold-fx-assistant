"""Evaluate only phase25_demo.pdf against its fixed reference."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ('اطلاعیه آموزشی\nعیار طلا نشان دهنده میزان خلوص طلا است\n'
             'اجرت ساخت هزینه کار سازنده است')
TABLE = [['Karat', 'Purity'], ['18', '75%'], ['14', '58.3%']]


def distance(a, b):
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1] + 1, previous[j] + 1, previous[j-1] + (x != y)))
        previous = row
    return previous[-1]


def score(text, table):
    ref = ' '.join(REFERENCE.split())
    got = ' '.join(text.split())
    if len(table) != 3 or any(not isinstance(r, list) or len(r) != 2 for r in table):
        raise ValueError('Expected a 3 x 2 table including header')
    hits = sum(x == y for a, b in zip(TABLE, table) for x, y in zip(a, b))
    return {'cer': distance(ref, got) / len(ref),
            'wer': distance(ref.split(), got.split()) / len(ref.split()),
            'cell_accuracy': hits / 6, 'correct_cells': hits, 'total_cells': 6}


if __name__ == '__main__':
    folder = ROOT / 'reports'
    pages = json.loads((folder / 'phase25_pdf_demo.json').read_text(encoding='utf-8-sig'))
    if [(p['page'], p['method']) for p in pages] != [(1, 'native'), (2, 'ocr_fas')] or not all(
        p['source'] == 'phase25_demo.pdf' and p['permission_status'] == 'synthetic_demo'
        and p['is_live'] is False for p in pages
    ):
        raise ValueError('Expected the two synthetic demo pages')
    table, = pages[0]['tables']
    result = score(pages[1]['text'], table)
    report = {'source': 'phase25_demo.pdf', 'scope': 'synthetic_demo',
              'ocr_page': 2, 'table_page': 1, 'normalization': 'collapse whitespace', **result}
    output = json.dumps(report, indent=2)
    (folder / 'phase25_pdf_quality.json').write_text(output + '\n', encoding='utf-8')
    print(output)
