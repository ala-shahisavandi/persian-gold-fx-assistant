"""Offline Phase 0 rate extraction. Synthetic examples, never live quotes."""
import csv
import json
import re
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
UNITS = {'تومان': 'IRT', 'ریال': 'IRR'}


def parse_price(raw: str) -> Decimal:
    """Accept positive amounts with optional validated thousands groups."""
    s = raw.strip().replace('٬', ',').replace('٫', '.')
    if not re.fullmatch(r'(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?', s):
        raise ValueError('Invalid amount')
    value = Decimal(s.replace(',', ''))
    if value <= 0:
        raise ValueError('Nonpositive amount')
    return value


def extract(item: dict, now: datetime, max_age: timedelta) -> dict:
    """Parse one scoped price element. Timestamps must carry offsets."""
    tags = BeautifulSoup(item['html'], 'html.parser').select('.price')
    values = [tag.get_text(' ', strip=True) for tag in tags]
    row = {k: item[k] for k in ('instrument', 'currency', 'unit', 'source_url',
                                'retrieved_at', 'source_time', 'html')}
    row.update(source='synthetic_fixture', value='', value_irr='', parse_status='missing')
    if len(values) > 1:
        row['parse_status'] = 'ambiguous'
        return row
    if not values or not values[0] or not item['unit'] or not item['currency']:
        return row
    if item['currency'] not in UNITS:
        row['parse_status'] = 'ambiguous'
        return row
    try:
        value = parse_price(values[0])
    except ValueError:
        row['parse_status'] = 'invalid'
        return row
    row['value'] = str(value)
    row['value_irr'] = str(value * 10 if item['currency'] == 'تومان' else value)
    if not item['source_time'] or not item['retrieved_at']:
        row['parse_status'] = 'unknown_time'
        return row
    try:
        published = datetime.fromisoformat(item['source_time'])
        retrieved = datetime.fromisoformat(item['retrieved_at'])
        if not published <= retrieved <= now:
            raise ValueError('Inconsistent timestamps')
        row['parse_status'] = 'stale' if now - published > max_age else 'ok'
    except (TypeError, ValueError):
        row['parse_status'] = 'invalid_time'
    return row


def main() -> None:
    fixture = ROOT / 'data/fixtures/phase0_rates_demo.json'
    data = json.loads(fixture.read_text(encoding='utf-8'))
    now = datetime.fromisoformat(data['as_of'])
    age = timedelta(minutes=data['max_age_minutes'])
    rows = [extract({**data['defaults'], **case}, now, age) for case in data['cases']]
    for row in rows:
        row.update(as_of=data['as_of'], max_age_minutes=data['max_age_minutes'])
    path = ROOT / 'reports/phase-0-rate-extraction.csv'
    path.parent.mkdir(exist_ok=True)
    with path.open('w', newline='', encoding='utf-8-sig') as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print('Synthetic rows:', len(rows))
    print('Saved:', path)


if __name__ == '__main__':
    main()
