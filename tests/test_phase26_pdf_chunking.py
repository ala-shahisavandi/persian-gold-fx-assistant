import json
import tempfile
import unittest
from pathlib import Path
from shutil import copyfile

from src.ingestion import pdf_chunking as p


class TestPdfChunks(unittest.TestCase):
    def setUp(self):
        self.pages = json.loads((p.ROOT / p.REPORT).read_bytes())

    def build(self):
        return p.build(self.pages, p.EXPECTED, '2026-12-30T00:00:00Z')

    def test_table(self):
        heading, table, _ = self.build()
        self.assertNotIn('75%', heading['text'])
        self.assertEqual(table['table_headers'], ['Karat', 'Purity'])
        self.assertEqual(table['text'], 'Karat | Purity\n18 | 75%\n14 | 58.3%')

    def test_provenance(self):
        chunks = self.build()
        self.assertEqual([c['page_number'] for c in chunks], [1, 1, 2])
        self.assertTrue(all(c['synthetic'] and not c['is_live'] for c in chunks))
        self.assertEqual(chunks[2]['ocr_method'], 'ocr_fas')
        self.assertIsNone(chunks[2]['ocr_quality'])
        self.assertIn('اجرت ساخت', chunks[2]['text'])
        self.assertEqual(len({c['chunk_id'] for c in chunks}), 3)
        self.assertEqual(chunks, self.build())

    def test_missing_permission(self):
        del self.pages[0]['permission_status']
        self.assertRaises(ValueError, self.build)

    def test_live(self):
        self.pages[1]['is_live'] = True
        self.assertRaises(ValueError, self.build)

    def test_ambiguous_layout(self):
        self.pages[0]['text'] += '\n75%'
        self.assertRaises(ValueError, self.build)

    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path in (p.REPORT, p.PDF):
                (root / path).parent.mkdir(parents=True)
                copyfile(p.ROOT / path, root / path)
            stats = p.run(root)
            rows = (root / p.OUTPUT).read_text('utf-8').splitlines()
            self.assertEqual(len(rows), 3)
            self.assertEqual(json.loads(rows[2])['language'], 'fa')
            self.assertEqual(json.loads((root / p.STATS).read_bytes()), stats)
            self.assertFalse((root / 'data/processed/chunks.jsonl').exists())
