import unittest
from src.evaluation.retrieval_demo import evaluate, metrics


class TestRetrievalDemo(unittest.TestCase):
    def test_multi(self):
        self.assertEqual(metrics(['x', 'b'], {'a', 'b'}), {'hit@1': 0, 'recall@3': .5, 'mrr@3': .5})

    def test_empty(self):
        self.assertEqual(metrics([], {'x'})['mrr@3'], 0)
        with self.assertRaises(ValueError):
            metrics([], set())

    def test_demo(self):
        rows = list(evaluate())
        self.assertEqual(len(rows), 12)
        fx = next(r for r in rows if r['case_id'] == 'demo-3' and r['method'] == 'fixed_size_overlap')
        self.assertNotIn('doc-gold-basics::fixed::1', fx['gold'])
        self.assertIn('doc-fx-notes::fixed::0', fx['gold'])
