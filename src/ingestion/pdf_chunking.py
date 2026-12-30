"""Phase 2.6: convert the two-page synthetic demo only, offline."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
PDF = Path('data/fixtures/phase25_demo.pdf')
REPORT = Path('reports/phase25_pdf_demo.json')
OUTPUT = Path('data/processed/phase26_pdf_chunks.jsonl')
STATS = Path('reports/phase26_pdf_chunk_stats.json')
EXPECTED = 'e8920cc422bb64b59c35ff661ad6e561b44f2a5d8207913bb9553db373068136'


def build(pages, digest, retrieved_at):
    if digest != EXPECTED or not isinstance(pages, list) or len(pages) != 2:
        raise ValueError('Expected the reviewed synthetic PDF and two pages')
    for n, (page, method) in enumerate(zip(pages, ('native', 'ocr_fas')), 1):
        if not (isinstance(page, dict) and page.get('source') == PDF.name
                and type(page.get('page')) is int and page['page'] == n
                and page.get('method') == method and page.get('is_live') is False
                and page.get('permission_status') == 'synthetic_demo'
                and isinstance(page.get('text'), str) and page['text'].strip()):
            raise ValueError(f'Invalid source, permission or content on page {n}')
    native, scan = pages
    tables = native.get('tables')
    if not isinstance(tables, list) or len(tables) != 1 or scan.get('tables') != []:
        raise ValueError('Expected one native table and no OCR tables')
    rows = tables[0]
    if not (isinstance(rows, list) and len(rows) == 3 and all(
            isinstance(row, list) and len(row) == 2 and all(
                isinstance(cell, str) and cell.strip() for cell in row) for row in rows)):
        raise ValueError('Expected a complete 3 x 2 table')
    lines = native['text'].strip().splitlines()
    cells = [cell for row in rows for cell in row]
    # Never globally replace numbers in prose. Only split this exact layout.
    if len(lines) != 7 or lines[1:] != cells or not lines[0].strip():
        raise ValueError('Ambiguous table boundary; review extraction before indexing')
    table = '\n'.join(' | '.join(row) for row in rows)
    ocr = '\n'.join(scan['text'].strip().splitlines())
    schema = json.loads((ROOT / 'schemas/CHUNK_METADATA_SCHEMA.json').read_text('utf-8'))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
    chunks = []
    for i, (number, kind, text) in enumerate(((1, 'heading', lines[0]),
                                             (1, 'table', table), (2, 'prose', ocr))):
        key = f'phase25-demo:p{number}:{kind}'
        chunk = dict(chunk_id=key, document_id='phase25-demo', source_id='phase25-demo',
                     source_uri=PDF.as_posix(), source_title=PDF.name, source_type='pdf',
                     publisher=None, permission_status='synthetic_demo', synthetic=True,
                     is_live=False, language='fa' if number == 2 else 'en',
                     retrieved_at=retrieved_at, document_hash=digest, page_number=number,
                     section_path=f'Page {number}/{kind}', content_kind=kind,
                     chunk_index=i, chunker_name='pdf_demo_layout', chunker_version='1.0',
                     chunk_size_chars=len(text), overlap_chars=0, text=text,
                     ocr_method='ocr_fas' if number == 2 else None, ocr_quality=None)
        if kind == 'table':
            chunk.update(table_id=key + ':1', table_headers=rows[0])
        validator.validate(chunk)
        chunks.append(chunk)
    return chunks


def run(root=ROOT):
    digest = hashlib.sha256((root / PDF).read_bytes()).hexdigest()
    raw = (root / REPORT).read_bytes()
    chunks = build(json.loads(raw), digest, datetime.now(timezone.utc).isoformat())
    stats = dict(chunks=len(chunks), pages=2, tables=1, ocr_pages=1, schema_errors=0,
                 input_report_sha256=hashlib.sha256(raw).hexdigest(), pdf_sha256=digest)
    (root / OUTPUT).parent.mkdir(parents=True, exist_ok=True)
    with (root / OUTPUT).open('w', encoding='utf-8', newline='\n') as out:
        for chunk in chunks:
            out.write(json.dumps(chunk, ensure_ascii=False) + '\n')
    (root / STATS).write_text(json.dumps(stats, indent=2) + '\n', encoding='utf-8')
    return stats


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
