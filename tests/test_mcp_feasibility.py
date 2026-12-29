"""Offline checks only; no service access."""
import asyncio
import csv
from unittest.mock import AsyncMock

from src.mcp_client import feasibility as probe


def test_report(tmp_path, monkeypatch):
    path = tmp_path / 'checks.csv'
    monkeypatch.setattr(probe, 'REPORT', path)
    mock = AsyncMock(side_effect=[['demo'], TimeoutError('private'), []])
    monkeypatch.setattr(probe, 'discover', mock)
    assert [asyncio.run(probe.main()) for _ in range(3)] == [0, 1, 1]
    with path.open(encoding='utf-8', newline='') as file:
        rows = list(csv.DictReader(file))
    assert [r['status'] for r in rows[::2]] == ['DISCOVERED', 'CHECK_ERROR', 'EMPTY_LIST']
    assert len(rows) == 6
    assert all(r['status'] == 'NOT_CHECKED' for r in rows[1::2])
    assert 'private' not in path.read_text(encoding='utf-8')
