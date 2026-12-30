"""Offline extraction for the bundled synthetic PDF only."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

import pymupdf

ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT / 'data/fixtures/phase25_demo.pdf'
OUTPUT = ROOT / 'reports/phase25_pdf_demo.json'


def normalize(text: str) -> str:
    return text.translate(str.maketrans('يك', 'یک')).strip()


def scan(page: pymupdf.Page) -> str:
    with tempfile.TemporaryDirectory() as folder:
        image = Path(folder) / 'page.png'
        page.get_pixmap(dpi=288).save(str(image))
        command = [os.environ.get('TESSERACT_EXE', 'tesseract'), str(image),
                   'stdout', '-l', 'fas', '--psm', '6']
        result = subprocess.run(command, stdout=subprocess.PIPE, check=True, timeout=90)
        return result.stdout.decode('utf-8')


def extract() -> list[dict]:
    rows = []
    with pymupdf.open(str(PDF)) as doc:
        for page in doc:
            text = page.get_text().strip()
            method = 'native' if text else 'ocr_fas'
            tables = [table.extract() for table in page.find_tables().tables] if text else []
            text = normalize(text or scan(page))
            if not text:
                raise ValueError(f'Empty page {page.number + 1}')
            rows.append(dict(source=PDF.name, page=page.number + 1, method=method,
                             text=text, tables=tables, permission_status='synthetic_demo',
                             is_live=False))
    return rows


if __name__ == '__main__':
    pages = extract()
    OUTPUT.parent.mkdir(exist_ok=True, parents=True)
    OUTPUT.write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding='utf-8')
    for item in pages:
        print(item['page'], item['method'], 'tables:', len(item['tables']))
    print(OUTPUT)
