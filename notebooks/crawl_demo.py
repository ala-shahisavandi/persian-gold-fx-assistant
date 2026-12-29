"""Offline crawling exercise: only the demo server on this computer."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

PAGES = {
    '/': '<a href="/gold">طلا</a><a href="/gold">تکراری</a><a href="/other">خارج از فهرست</a>',
    '/gold': '<article><h1>طلای ۱۸ عیار</h1><p>۱۸ سهم از ۲۴ سهم آن طلاست.</p></article>',
}


class DemoHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path not in PAGES:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(PAGES[self.path].encode('utf-8'))


def fetch(session: requests.Session, url: str) -> BeautifulSoup:
    response = session.get(url, timeout=5, allow_redirects=False)
    response.raise_for_status()
    if response.status_code != 200:
        raise ValueError('Expected HTTP 200')
    return BeautifulSoup(response.text, 'html.parser')


def crawl(base: str) -> None:
    allowed = {urljoin(base, '/gold')}
    visited: set[str] = set()
    with requests.Session() as session:
        session.trust_env = False  # Keep this local exercise off external proxies.
        index = fetch(session, base)
        for link in index.select('a[href]'):
            url = urljoin(base, str(link['href']))
            if url not in allowed or url in visited:
                continue
            visited.add(url)
            page = fetch(session, url)
            title = page.select_one('article h1')
            body = page.select_one('article p')
            if title is None or body is None:
                raise ValueError('Missing article title or paragraph')
            print(title.get_text(strip=True))
            print(body.get_text(strip=True))
        print('Articles fetched:', len(visited))


if __name__ == '__main__':
    with HTTPServer(('127.0.0.1', 0), DemoHandler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            crawl(f'http://127.0.0.1:{server.server_port}/')
        finally:
            server.shutdown()
