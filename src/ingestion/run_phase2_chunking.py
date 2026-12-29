"""Build Phase 2 documents, run both chunkers, validate schema, write JSONL + reports."""
from __future__ import annotations

import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from src.ingestion.chunkers import (
    CHUNKER_FIXED,
    CHUNKER_STRUCT,
    Document,
    chunk_stats,
    fixed_size_chunks,
    structure_aware_chunks,
)

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
OUT_DIR = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
SCHEMA_PATH = ROOT / "schemas" / "CHUNK_METADATA_SCHEMA.json"

RETRIEVED = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_docs() -> list[Document]:
    docs = []
    mapping = [
        (
            "phase2_doc_gold_basics.md",
            "doc-gold-basics",
            "src-synthetic-gold",
            "markdown",
            "مفاهیم پایه طلا",
            None,
            None,
        ),
        (
            "phase2_doc_fx_notes.md",
            "doc-fx-notes",
            "src-synthetic-fx",
            "markdown",
            "یادداشت نرخ ارز",
            None,
            None,
        ),
        (
            "phase2_doc_ocr_scan.txt",
            "doc-ocr-scan",
            "src-synthetic-ocr",
            "image_ocr",
            "اطلاعیه آموزشی عیار و اجرت (OCR)",
            "manual_transcript",
            "medium",
        ),
    ]
    for fname, doc_id, source_id, stype, title, ocr_m, ocr_q in mapping:
        path = RAW / fname
        text = path.read_text(encoding="utf-8")
        docs.append(
            Document(
                document_id=doc_id,
                source_id=source_id,
                source_uri=f"file://data/raw/{fname}",
                source_title=title,
                source_type=stype,
                publisher="synthetic_demo",
                permission_status="synthetic_demo",
                language="fa",
                retrieved_at=RETRIEVED,
                published_at=None,
                text=text,
                synthetic=True,
                is_live=False,
                page_number=1 if stype == "image_ocr" else None,
                ocr_method=ocr_m,
                ocr_quality=ocr_q,
            )
        )
    return docs


def validate_chunks(chunks: list[dict]) -> list[str]:
    """Lightweight required-field validation (jsonschema optional if installed)."""
    required = [
        "chunk_id",
        "document_id",
        "source_id",
        "source_uri",
        "source_title",
        "source_type",
        "publisher",
        "permission_status",
        "language",
        "retrieved_at",
        "document_hash",
        "section_path",
        "chunk_index",
        "chunker_name",
        "chunker_version",
        "chunk_size_chars",
        "overlap_chars",
        "text",
        "synthetic",
        "is_live",
    ]
    errors = []
    try:
        import jsonschema

        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        for i, ch in enumerate(chunks):
            try:
                jsonschema.validate(ch, schema)
            except jsonschema.ValidationError as e:
                errors.append(f"chunk[{i}] {ch.get('chunk_id')}: {e.message}")
        return errors
    except ImportError:
        for i, ch in enumerate(chunks):
            for k in required:
                if k not in ch:
                    errors.append(f"chunk[{i}] missing {k}")
            if not ch.get("text"):
                errors.append(f"chunk[{i}] empty text")
        return errors


def lexical_retrieve(chunks: list[dict], query: str, k: int = 2) -> list[dict]:
    q_terms = set(re.findall(r"\w+", query, flags=re.UNICODE))
    scored = []
    for ch in chunks:
        t_terms = set(re.findall(r"\w+", ch["text"], flags=re.UNICODE))
        if not q_terms:
            continue
        score = len(q_terms & t_terms) / len(q_terms)
        scored.append((score, ch))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [{"score": s, **c} for s, c in scored[:k]]


def main() -> None:
    docs = load_docs()
    fixed: list[dict] = []
    struct: list[dict] = []
    for d in docs:
        fixed.extend(fixed_size_chunks(d, size=280, overlap=60))
        struct.extend(structure_aware_chunks(d, max_chars=400, oversized_fallback_size=280))

    err_f = validate_chunks(fixed)
    err_s = validate_chunks(struct)
    if err_f or err_s:
        raise SystemExit(f"validation errors fixed={err_f[:3]} struct={err_s[:3]}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)

    all_chunks = fixed + struct
    out_all = OUT_DIR / "chunks.jsonl"
    out_sample = OUT_DIR / "chunks.sample.jsonl"
    with out_all.open("w", encoding="utf-8") as f:
        for ch in all_chunks:
            f.write(json.dumps(ch, ensure_ascii=False) + "\n")
    with out_sample.open("w", encoding="utf-8") as f:
        for ch in all_chunks[:8]:
            f.write(json.dumps(ch, ensure_ascii=False) + "\n")

    # retrieval mini-eval (same 4 synthetic questions style)
    queries = [
        ("عیار طلا چیست", "عیار"),
        ("اجرت ساخت چیست", "اجرت"),
        ("نرخ ارز چه نسبتی است", "نرخ ارز"),
        ("تازگی قیمت", "زمان"),
    ]
    rows = []
    for method, chunks in [(CHUNKER_FIXED, fixed), (CHUNKER_STRUCT, struct)]:
        for q, needle in queries:
            hits = lexical_retrieve(chunks, q, k=2)
            top = hits[0] if hits else None
            rows.append(
                {
                    "chunker": method,
                    "query": q,
                    "top_chunk_id": top["chunk_id"] if top else "",
                    "top_score": round(top["score"], 4) if top else 0,
                    "top_has_needle": bool(top and needle in top["text"]),
                    "section_path": top.get("section_path", "") if top else "",
                }
            )

    ret_csv = REPORTS / "phase-2-retrieval.csv"
    with ret_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    stats = {
        "fixed": chunk_stats(fixed),
        "structure": chunk_stats(struct),
        "documents": len(docs),
        "validation_errors": 0,
        "retrieved_at": RETRIEVED,
    }
    (REPORTS / "phase-2-chunk-stats.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print("docs", len(docs))
    print("fixed", stats["fixed"])
    print("structure", stats["structure"])
    print("wrote", out_all)
    print("wrote", out_sample)
    print("wrote", ret_csv)


if __name__ == "__main__":
    main()
