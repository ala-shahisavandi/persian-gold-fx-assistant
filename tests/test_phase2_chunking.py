"""Phase 2 chunking tests."""
from __future__ import annotations

import json
from pathlib import Path

from src.ingestion.chunkers import (
    CHUNKER_FIXED,
    CHUNKER_STRUCT,
    Document,
    fixed_size_chunks,
    structure_aware_chunks,
)
from src.ingestion.run_phase2_chunking import load_docs, validate_chunks

ROOT = Path(__file__).resolve().parents[1]


def _doc(text: str, doc_id: str = "d1") -> Document:
    return Document(
        document_id=doc_id,
        source_id="s1",
        source_uri="file://x",
        source_title="t",
        source_type="markdown",
        publisher="synthetic_demo",
        permission_status="synthetic_demo",
        language="fa",
        retrieved_at="2026-12-29T00:00:00Z",
        published_at=None,
        text=text,
        synthetic=True,
        is_live=False,
    )


def test_fixed_overlap_produces_chunks():
    text = "عیار طلا معیار خلوص است. " * 40
    chunks = fixed_size_chunks(_doc(text), size=100, overlap=20)
    assert len(chunks) >= 2
    assert all(c["chunker_name"] == CHUNKER_FIXED for c in chunks)
    assert chunks[0]["overlap_chars"] == 0
    assert chunks[1]["overlap_chars"] == 20


def test_structure_splits_on_heading():
    text = "# عنوان یک\n\nمتن بخش یک درباره عیار.\n\n## عنوان دو\n\nمتن بخش دو درباره اجرت.\n"
    chunks = structure_aware_chunks(_doc(text), max_chars=500)
    assert len(chunks) >= 2
    assert all(c["chunker_name"] == CHUNKER_STRUCT for c in chunks)
    paths = {c["section_path"] for c in chunks}
    assert any("عنوان" in p for p in paths)


def test_table_marked():
    text = "# جدول\n\n| عیار | خلوص |\n| ۱۸ | ۷۵ |\n"
    chunks = structure_aware_chunks(_doc(text))
    tables = [c for c in chunks if c.get("content_kind") == "table"]
    assert tables
    assert tables[0]["table_headers"] is not None


def test_validate_raw_docs():
    docs = load_docs()
    assert len(docs) == 3
    fixed = []
    struct = []
    for d in docs:
        fixed.extend(fixed_size_chunks(d))
        struct.extend(structure_aware_chunks(d))
    assert validate_chunks(fixed) == []
    assert validate_chunks(struct) == []
    assert all(c["synthetic"] is True for c in fixed + struct)
    assert all(c["is_live"] is False for c in fixed + struct)


def test_schema_file_exists():
    path = ROOT / "schemas" / "CHUNK_METADATA_SCHEMA.json"
    assert path.is_file()
    data = json.loads(path.read_text(encoding="utf-8"))
    assert "chunk_id" in data["required"]
