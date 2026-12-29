"""Phase 0 offline ingestion. No live access or discovery of external URLs."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
BASE = 'https://demo.invalid/'
PAGES = {
    BASE: '<a href="/gold">طلا</a><a href="/gold">تکراری</a><a href="/skip">دیگر</a>',
    BASE + 'gold': '<article><h1>طلای ۱۸ عیار</h1><p>۱۸ سهم از ۲۴ سهم آن طلاست.</p></article>',
}


def crawl(pages: dict[str, str], allowed: set[str]) -> list[dict[str, str]]:
    """Read only explicitly listed in-memory fixtures; timestamp local reads."""
    index = BeautifulSoup(pages[BASE], 'html.parser')
    visited = set()
    records = []
    for link in index.select('a[href]'):
        url = urljoin(BASE, str(link['href']))
        if url not in allowed or url in visited:
            continue
        visited.add(url)
        html = pages[url]
        fetched = datetime.now(timezone.utc).isoformat()
        soup = BeautifulSoup(html, 'html.parser')
        title = soup.select_one('article h1')
        text = ' '.join(p.get_text(' ', strip=True) for p in soup.select('article p')).strip()
        if not title or not title.get_text(strip=True) or not text:
            raise ValueError(f'Incomplete article: {url}')
        records.append({
            'source': 'synthetic_fixture', 'canonical_url': url,
            'retrieved_at': fetched, 'content_type': 'text/html',
            'content_hash': hashlib.sha256(html.encode('utf-8')).hexdigest(),
            'title': title.get_text(' ', strip=True), 'text': text,
        })
    return records


def main() -> None:
    records = crawl(PAGES, {BASE + 'gold'})
    output = ROOT / 'data/fixtures/demo_articles.jsonl'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in records),
                      encoding='utf-8')
    print('Articles saved:', len(records))
    print('Saved:', output)


if __name__ == '__main__':
    main()
