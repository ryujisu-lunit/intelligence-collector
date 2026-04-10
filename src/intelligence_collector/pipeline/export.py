from __future__ import annotations

import json
import textwrap
from pathlib import Path

from intelligence_collector.models import Item, RunResult


def export_run(run: RunResult, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    _write_json(run, output_dir / "run.json")
    _write_markdown(run, output_dir / "digest.md")
    _write_pdf(run, output_dir / "digest.pdf")


def _write_json(run: RunResult, path: Path) -> None:
    payload = {
        "run_id": run.run_id,
        "query": run.query,
        "generated_at": run.generated_at.isoformat(),
        "papers": [_item_to_dict(item) for item in run.papers],
        "news": [_item_to_dict(item) for item in run.news],
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def _write_markdown(run: RunResult, path: Path) -> None:
    lines = [
        "# Intelligence Collector Digest",
        "",
        f"- Run ID: `{run.run_id}`",
        f"- Generated at: `{run.generated_at.isoformat(timespec='minutes')}`",
        f"- Query: `{run.query}`",
        "",
        "## Papers",
        "",
    ]
    if run.papers:
        for item in run.papers:
            lines.extend(_paper_markdown(item))
    else:
        lines.extend(["No paper results found.", ""])

    lines.extend(["## News", ""])
    if run.news:
        for item in run.news:
            lines.extend(_news_markdown(item))
    else:
        lines.extend(["No news results found.", ""])

    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def _paper_markdown(item: Item) -> list[str]:
    authors = ", ".join(item.authors) if item.authors else "Unknown"
    return [
        f"### {item.title}",
        f"- Source: {item.source_name}",
        f"- Published: {item.published_at.date().isoformat()}",
        f"- Authors: {authors}",
        f"- Link: {item.url}",
        f"- Why this matters: {item.why_it_matters}",
        f"- Summary: {item.summary}",
        "",
    ]


def _news_markdown(item: Item) -> list[str]:
    return [
        f"### {item.title}",
        f"- Source: {item.source_name}",
        f"- Published: {item.published_at.date().isoformat()}",
        f"- Link: {item.url}",
        f"- Summary: {item.summary}",
        f"- Why this matters: {item.why_it_matters}",
        "",
    ]


def _item_to_dict(item: Item) -> dict[str, object]:
    return {
        "item_type": item.item_type,
        "source_name": item.source_name,
        "title": item.title,
        "url": item.url,
        "published_at": item.published_at.isoformat(),
        "authors": item.authors,
        "abstract_or_snippet": item.abstract_or_snippet,
        "source_id": item.source_id,
        "summary": item.summary,
        "why_it_matters": item.why_it_matters,
        "canonical_key": item.canonical_key,
    }


def _write_pdf(run: RunResult, path: Path) -> None:
    lines = [
        "Intelligence Collector Digest",
        f"Run ID: {run.run_id}",
        f"Generated at: {run.generated_at.isoformat(timespec='minutes')}",
        f"Query: {run.query}",
        "",
        "PAPERS",
        "",
    ]
    for item in run.papers:
        lines.extend(_wrap_text(item.title))
        lines.extend(_wrap_text(f"Source: {item.source_name} | Published: {item.published_at.date().isoformat()}"))
        lines.extend(_wrap_text(f"Why this matters: {item.why_it_matters}"))
        lines.extend(_wrap_text(f"Summary: {item.summary}"))
        lines.append("")

    lines.extend(["NEWS", ""])
    for item in run.news:
        lines.extend(_wrap_text(item.title))
        lines.extend(_wrap_text(f"Source: {item.source_name} | Published: {item.published_at.date().isoformat()}"))
        lines.extend(_wrap_text(f"Summary: {item.summary}"))
        lines.extend(_wrap_text(f"Why this matters: {item.why_it_matters}"))
        lines.append("")

    _write_simple_pdf(path, lines)


def _wrap_text(text: str, width: int = 92) -> list[str]:
    return textwrap.wrap(text, width=width) or [""]


def _write_simple_pdf(path: Path, lines: list[str]) -> None:
    pages: list[list[str]] = []
    page_buffer: list[str] = []
    for line in lines:
        page_buffer.append(line)
        if len(page_buffer) >= 42:
            pages.append(page_buffer)
            page_buffer = []
    if page_buffer:
        pages.append(page_buffer)

    objects: list[bytes] = []

    def add_object(data: bytes) -> int:
        objects.append(data)
        return len(objects)

    font_id = add_object(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    page_ids: list[int] = []
    for page_lines in pages:
        content = _pdf_text_stream(page_lines)
        content_id = add_object(
            f"<< /Length {len(content)} >>\nstream\n".encode("latin-1")
            + content
            + b"\nendstream"
        )
        page_id = add_object(
            (
                "<< /Type /Page /Parent PAGES_ID 0 R /MediaBox [0 0 612 792] "
                f"/Resources << /Font << /F1 {font_id} 0 R >> >> "
                f"/Contents {content_id} 0 R >>"
            ).encode("latin-1")
        )
        page_ids.append(page_id)

    kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
    pages_obj_id = add_object(
        f"<< /Type /Pages /Count {len(page_ids)} /Kids [{kids}] >>".encode("latin-1")
    )
    for page_id in page_ids:
        objects[page_id - 1] = objects[page_id - 1].replace(
            b"PAGES_ID", str(pages_obj_id).encode("latin-1")
        )

    catalog_id = add_object(f"<< /Type /Catalog /Pages {pages_obj_id} 0 R >>".encode("latin-1"))

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{index} 0 obj\n".encode("latin-1"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")

    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("latin-1"))
    pdf.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF"
        ).encode("latin-1")
    )
    path.write_bytes(pdf)


def _pdf_text_stream(lines: list[str]) -> bytes:
    y = 760
    chunks = [b"BT\n/F1 11 Tf\n"]
    for index, line in enumerate(lines):
        escaped = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        if index == 0:
            chunks.append(f"50 {y} Td ({escaped}) Tj\n".encode("latin-1", errors="replace"))
        else:
            chunks.append(f"0 -16 Td ({escaped}) Tj\n".encode("latin-1", errors="replace"))
    chunks.append(b"ET")
    return b"".join(chunks)
