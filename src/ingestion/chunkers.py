"""Phase 2 chunkers: fixed-size with overlap vs structure-aware.

Educational / synthetic sources only unless permission_status says otherwise.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Iterator

CHUNKER_FIXED = "fixed_size_overlap"
CHUNKER_STRUCT = "structure_aware"
CHUNKER_VERSION = "1.0.0"


@dataclass
class Document:
    document_id: str
    source_id: str
    source_uri: str
    source_title: str
    source_type: str
    publisher: str | None
    permission_status: str
    language: str
    retrieved_at: str
    published_at: str | None
    text: str
    synthetic: bool
    is_live: bool
    page_number: int | None = None
    ocr_method: str | None = None
    ocr_quality: str | None = None


def document_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _base_meta(doc: Document, chunker_name: str) -> dict[str, Any]:
    return {
        "document_id": doc.document_id,
        "source_id": doc.source_id,
        "source_uri": doc.source_uri,
        "source_title": doc.source_title,
        "source_type": doc.source_type,
        "publisher": doc.publisher,
        "permission_status": doc.permission_status,
        "language": doc.language,
        "retrieved_at": doc.retrieved_at,
        "published_at": doc.published_at,
        "document_hash": document_hash(doc.text),
        "chunker_name": chunker_name,
        "chunker_version": CHUNKER_VERSION,
        "page_number": doc.page_number,
        "ocr_method": doc.ocr_method,
        "ocr_quality": doc.ocr_quality,
        "synthetic": doc.synthetic,
        "is_live": doc.is_live,
    }


def fixed_size_chunks(
    doc: Document,
    size: int = 280,
    overlap: int = 60,
) -> list[dict[str, Any]]:
    """Character windows with overlap. Simple, reproducible baseline."""
    if size <= 0:
        raise ValueError("size must be positive")
    if overlap < 0 or overlap >= size:
        raise ValueError("overlap must be >= 0 and < size")

    text = doc.text.strip()
    if not text:
        return []

    chunks: list[dict[str, Any]] = []
    start = 0
    idx = 0
    n = len(text)
    while start < n:
        end = min(start + size, n)
        # prefer breaking on whitespace when not at end
        if end < n:
            window = text[start:end]
            cut = window.rfind(" ")
            if cut > size // 3:
                end = start + cut
        piece = text[start:end].strip()
        if piece:
            meta = _base_meta(doc, CHUNKER_FIXED)
            cid = f"{doc.document_id}::fixed::{idx}"
            chunks.append(
                {
                    **meta,
                    "chunk_id": cid,
                    "section_path": "body",
                    "chunk_index": idx,
                    "chunk_size_chars": len(piece),
                    "overlap_chars": 0 if idx == 0 else overlap,
                    "char_start": start,
                    "char_end": end,
                    "content_kind": "prose",
                    "table_id": None,
                    "table_caption": None,
                    "table_headers": None,
                    "text": piece,
                }
            )
            idx += 1
        if end >= n:
            break
        start = max(end - overlap, start + 1)
    return chunks


_HEADING = re.compile(r"^(#{1,6})\s+(.+)$", re.MULTILINE)
_TABLE_LINE = re.compile(r"^\|.+\|$", re.MULTILINE)


def structure_aware_chunks(
    doc: Document,
    max_chars: int = 400,
    oversized_fallback_size: int = 280,
) -> list[dict[str, Any]]:
    """Split on markdown headings; keep tables as units; fallback for long sections."""
    text = doc.text.replace("\r\n", "\n").strip()
    if not text:
        return []

    # Find heading spans
    matches = list(_HEADING.finditer(text))
    sections: list[tuple[str, str]] = []
    if not matches:
        sections.append(("body", text))
    else:
        # preface before first heading
        if matches[0].start() > 0:
            pref = text[: matches[0].start()].strip()
            if pref:
                sections.append(("preface", pref))
        for i, m in enumerate(matches):
            title = m.group(2).strip()
            level = len(m.group(1))
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            body = text[start:end].strip()
            path = f"h{level}:{title}"
            if body:
                sections.append((path, body))
            else:
                sections.append((path, title))

    chunks: list[dict[str, Any]] = []
    idx = 0
    for path, body in sections:
        # detect table blocks
        lines = body.split("\n")
        blocks: list[tuple[str, str]] = []
        buf: list[str] = []
        table_buf: list[str] = []
        kind = "prose"

        def flush_prose():
            nonlocal buf
            if buf:
                blocks.append(("prose", "\n".join(buf).strip()))
                buf = []

        def flush_table():
            nonlocal table_buf
            if table_buf:
                blocks.append(("table", "\n".join(table_buf).strip()))
                table_buf = []

        for line in lines:
            if line.strip().startswith("|") and line.strip().endswith("|"):
                flush_prose()
                table_buf.append(line)
            else:
                flush_table()
                buf.append(line)
        flush_prose()
        flush_table()

        for content_kind, block in blocks:
            if not block:
                continue
            headers = None
            table_id = None
            caption = None
            if content_kind == "table":
                table_id = f"{doc.document_id}-table-{idx}"
                header_line = block.split("\n")[0]
                headers = [c.strip() for c in header_line.strip("|").split("|")]
                caption = path

            units = [block]
            if len(block) > max_chars:
                # oversized-section fallback: fixed windows inside section
                units = []
                start = 0
                while start < len(block):
                    end = min(start + oversized_fallback_size, len(block))
                    units.append(block[start:end].strip())
                    if end >= len(block):
                        break
                    start = end

            for unit in units:
                if not unit:
                    continue
                meta = _base_meta(doc, CHUNKER_STRUCT)
                cid = f"{doc.document_id}::struct::{idx}"
                chunks.append(
                    {
                        **meta,
                        "chunk_id": cid,
                        "section_path": path,
                        "chunk_index": idx,
                        "chunk_size_chars": len(unit),
                        "overlap_chars": 0,
                        "char_start": None,
                        "char_end": None,
                        "content_kind": content_kind,
                        "table_id": table_id,
                        "table_caption": caption if content_kind == "table" else None,
                        "table_headers": headers,
                        "text": unit,
                    }
                )
                idx += 1
    return chunks


def chunk_stats(chunks: list[dict[str, Any]]) -> dict[str, Any]:
    sizes = [c["chunk_size_chars"] for c in chunks]
    if not sizes:
        return {"count": 0}
    return {
        "count": len(sizes),
        "min": min(sizes),
        "max": max(sizes),
        "mean": round(sum(sizes) / len(sizes), 1),
        "total_chars": sum(sizes),
    }
