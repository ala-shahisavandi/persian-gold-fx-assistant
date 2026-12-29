import hashlib
import unittest

from src.ingestion.crawl_sources import BASE, PAGES, crawl

URL = BASE + 'gold'


class CrawlTests(unittest.TestCase):
    def test_metadata_and_duplicates(self):
        row, = crawl(PAGES, {URL})
        self.assertEqual(row['canonical_url'], URL)
        self.assertEqual(row['title'], 'طلای ۱۸ عیار')
        self.assertEqual(row['source'], 'synthetic_fixture')
        self.assertEqual(row['content_hash'], hashlib.sha256(PAGES[URL].encode()).hexdigest())

    def test_deny_by_default(self):
        self.assertEqual(crawl(PAGES, set()), [])

    def test_missing_body(self):
        with self.assertRaisesRegex(ValueError, 'Incomplete article'):
            crawl({**PAGES, URL: '<article><h1>Title</h1></article>'}, {URL})
