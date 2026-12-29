"""Phase 0: discover Divar tools only. Never call tools or connect to Gmail."""
import asyncio
import csv
import json
from datetime import UTC, datetime
from pathlib import Path

URL = 'https://divar-mcp.mmdju2.workers.dev/mcp'
REPORT = Path(__file__).resolve().parents[2] / 'reports' / 'phase-0-mcp-checks.csv'
FIELDS = ['checked_at_utc', 'service', 'endpoint', 'operation', 'status',
          'required_permissions', 'available_tools_json', 'notes']


async def discover() -> list[str]:
    """Initialize the documented endpoint and retrieve the first tool page."""
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    async with streamable_http_client(URL) as (reader, writer, _):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            page = await session.list_tools()
            return [tool.name for tool in page.tools]


def errors(exc: Exception) -> str:
    """Keep error types and HTTP codes only, never raw response bodies."""
    if isinstance(exc, ExceptionGroup):
        return '; '.join(errors(e) for e in exc.exceptions)
    code = getattr(getattr(exc, 'response', None), 'status_code', '')
    return f'{type(exc).__name__} {code}'.strip()


async def main() -> int:
    """Append a dated observation without replacing earlier checks."""
    stamp = datetime.now(UTC).isoformat(timespec='seconds')
    tools = ''
    try:
        async with asyncio.timeout(30):
            names = await discover()
        status = 'DISCOVERED' if names else 'EMPTY_LIST'
        tools = json.dumps(names, ensure_ascii=True)
        note = 'First page only; no listing search performed'
    except Exception as exc:
        status, note = 'CHECK_ERROR', errors(exc)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    if REPORT.exists() and REPORT.stat().st_size:
        with REPORT.open(encoding='utf-8-sig', newline='') as file:
            if next(csv.reader(file), None) != FIELDS:
                raise ValueError('Existing report has another schema; review before appending')
    with REPORT.open('a', encoding='utf-8', newline='') as file:
        writer = csv.writer(file)
        if not file.tell():
            writer.writerow(FIELDS)
        writer.writerow([stamp, 'Divar', URL, 'initialize + tools/list', status,
                         'Public read-only per README', tools, note])
        writer.writerow([stamp, 'Gmail', '', 'configuration review', 'NOT_CHECKED',
                         'Draft creation only; scopes unverified', '',
                         'No approved endpoint supplied; no request made'])
    print('Divar:', status, note, tools)
    print('Gmail: NOT_CHECKED')
    print('Report:', REPORT)
    return 0 if status == 'DISCOVERED' else 1


if __name__ == '__main__':
    raise SystemExit(asyncio.run(main()))
