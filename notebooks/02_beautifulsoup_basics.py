"""Parse a local teaching fixture; never fetch live market data."""
import json
from pathlib import Path

from bs4 import BeautifulSoup

HTML = '''<!DOCTYPE html>
<html lang="fa"><head><title>بازار آموزشی</title></head><body>
<div class="product" id="gold-18"><h2>طلای ۱۸ عیار</h2><span class="price">12,345,000</span><span class="currency">تومان</span><span class="unit">گرم</span></div>
<div class="product" id="gold-24"><h2>طلای ۲۴ عیار</h2><span class="price">16,460,000</span><span class="currency">تومان</span><span class="unit">گرم</span></div>
<div class="product" id="usd"><h2>دلار آمریکا</h2><span class="price">100,000</span><span class="currency">تومان</span><span class="unit">دلار</span></div>
<div class="product" id="eur"><h2>یورو</h2><span class="price">110,000</span><span class="currency">تومان</span><span class="unit">یورو</span></div>
</body></html>'''


def main() -> None:
    # Step 3: create the parser after defining HTML.
    soup = BeautifulSoup(HTML, 'html.parser')
    print(soup.prettify())
    records = []
    for product in soup.select('div.product'):
        record = {'id': product['id']}
        for key, selector in [('name', 'h2'), ('price_raw', '.price'),
                              ('currency', '.currency'), ('unit', '.unit')]:
            tag = product.select_one(selector)
            if tag is None or not tag.get_text(strip=True):
                raise ValueError(f'Missing {key} for {record["id"]}')
            record[key] = tag.get_text(strip=True)
        record['price'] = int(record['price_raw'].replace(',', ''))
        records.append(record)
    output = Path(__file__).resolve().parents[1] / 'data' / 'fixtures' / 'demo_products.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = {'source': 'synthetic_demo', 'is_live': False, 'products': records}
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Products found:', len(records))
    print('Saved:', output)


if __name__ == '__main__':
    main()
