from unittest import TestCase
from src.evaluation.pdf_quality import REFERENCE, TABLE, distance, score


class QualityTests(TestCase):
    def test_windows(self):
        result = score(REFERENCE.replace('\n', '\r\n'), TABLE)
        self.assertEqual((result['cer'], result['wer'], result['cell_accuracy']), (0, 0, 1))

    def test_errors(self):
        self.assertEqual(distance('abc', 'ac'), 1)
        self.assertEqual(distance('abc', 'abcd'), 1)
        table = [row[:] for row in TABLE]
        table[1][1] = '76%'
        result = score(REFERENCE.replace('عیار', 'عیاد'), table)
        self.assertEqual(result['wer'], 1 / len(REFERENCE.split()))
        self.assertEqual(result['correct_cells'], 5)

    def test_missing_row(self):
        with self.assertRaises(ValueError):
            score(REFERENCE, TABLE[:-1])
