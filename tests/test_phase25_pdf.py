import pytest

pytest.importorskip('pymupdf')
from src.ingestion import pdf_demo


def test_normalize():
    assert pdf_demo.normalize(' يك ') == 'یک'


def test_pdf_and_table(monkeypatch):
    monkeypatch.setattr(pdf_demo, 'scan', lambda page: 'نمونه')
    first, second = pdf_demo.extract()
    assert first['method'] == 'native'
    assert ['18', '75%'] in first['tables'][0]
    assert second['method'] == 'ocr_fas' and second['text'] == 'نمونه'
    assert not second['is_live']


def test_real_ocr():
    import os
    import shutil
    if not shutil.which(os.environ.get('TESSERACT_EXE', 'tesseract')):
        pytest.skip('Tesseract missing')
    text = pdf_demo.extract()[1]['text']
    assert 'خلوص' in text and 'اجرت' in text, text
