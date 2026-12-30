import unittest

from src.evaluation import pdf_retrieval as r
from src.ingestion import pdf_chunking as p


class TestPdfRetrieval(unittest.TestCase):
    def setUp(self):
        import json
        self.chunks = p.build(json.loads((p.ROOT / p.REPORT).read_bytes()), p.EXPECTED,
                              '2026-12-30T00:00:00Z')
        self.cases = r.load(r.CASES)

    def rows(self):
        return list(r.evaluate(self.chunks, self.cases))

    def test_pairs(self):
        rows = self.rows()
        self.assertEqual(len(rows), 12)
        self.assertEqual(len({(x['method'], x['case_id']) for x in rows}), 12)

    def test_page_is_not_chunk(self):
        rows = [x for x in self.rows() if x['case_id'] == 'pdf-3']
        self.assertEqual([(x['page_hit1'], x['hit@1']) for x in rows], [(1, 0), (1, 1)])

    def test_normalize(self):
        self.assertEqual(r.normalize('Karat ۱۸ ١٤ ي ك'), 'karat 18 14 ی ک')

    def test_live(self):
        self.chunks[0]['is_live'] = True
        self.assertRaises(ValueError, self.rows)

    def test_stale(self):
        self.cases[0]['page'] = 99
        self.assertRaises(ValueError, self.rows)

    def test_zero_score(self):
        self.cases[0]['query'] = 'zzzzunknown'
        self.assertEqual(self.rows()[0]['ranked'], '')
