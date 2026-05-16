#!/usr/bin/env python3
"""Paragraph-guided PDF highlighting helper.

This script is intentionally a tool, not a fully automatic highlighter. The
review is paragraph-by-paragraph, but its wording can differ from the PDF. The
workflow is therefore:

1. dump-pdf: extract PDF text blocks with page/block IDs and rectangles.
2. dump-review: extract review paragraph IDs and their color-tagged spans.
3. apply-plan: apply a human/agent-created JSON plan to exact PDF text or blocks.

Grey is not derived automatically from review text. It is applied only when the
plan explicitly marks important PDF wording as grey.
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import fitz


COLOR_MAP = {
    "yellow": (1.0, 0.98, 0.68),
    "grey": (0.9, 0.9, 0.9),
    "blue": (0.72, 0.84, 1.0),
    "orange": (1.0, 0.82, 0.62),
    "purple": (0.86, 0.76, 1.0),
    "red": (1.0, 0.7, 0.7),
}
COLOR_PRIORITY = {
    "red": 0,
    "purple": 1,
    "blue": 2,
    "orange": 3,
    "yellow": 4,
    "grey": 5,
}
DEFAULT_OPACITY = 0.35

TAG_RE = re.compile(r"\{\{(yellow|grey|blue|orange|purple|red):([^{}]+)\}\}")
HEADING_RE = re.compile(r"^### \{\{yellow:([^}]+)\}\}")
APPENDIX_BOUNDARY_RE = re.compile(r"^(?:---|## \{\{yellow:[A-Z]\. )")
LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
WIKILINK_RE = re.compile(r"\[\[#\^[^|]+\|([^\]]+)\]\]")
INLINE_CODE_RE = re.compile(r"`([^`]+)`")
MATH_RE = re.compile(r"\${1,2}([^$]+)\${1,2}")


@dataclass
class PdfBlock:
    page: int
    block: int
    bbox: list[float]
    text: str


@dataclass
class ReviewParagraph:
    paragraph_id: str
    title: str
    start_line: int
    end_line: int
    tagged_spans: list[dict[str, Any]]
    plain_text: str


def parse_pages(value: str | None, page_count: int) -> list[int]:
    if not value:
        return list(range(page_count))
    pages: set[int] = set()
    for chunk in value.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            start_s, end_s = chunk.split("-", 1)
            pages.update(range(int(start_s) - 1, int(end_s)))
        else:
            pages.add(int(chunk) - 1)
    invalid = [idx + 1 for idx in pages if idx < 0 or idx >= page_count]
    if invalid:
        raise ValueError(f"page out of range: {invalid}; PDF has {page_count} pages")
    return sorted(pages)


def clean_review_text(text: str) -> str:
    text = TAG_RE.sub(r"\2", text)
    text = WIKILINK_RE.sub(r"\1", text)
    text = LINK_RE.sub(r"\1", text)
    text = INLINE_CODE_RE.sub(r"\1", text)
    text = MATH_RE.sub(r"\1", text)
    text = re.sub(r"^\s*[-*>#]+\s*", "", text)
    text = re.sub(r"^\s*\^return-\S+\s*$", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def compact_pdf_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def dump_pdf(args: argparse.Namespace) -> None:
    doc = fitz.open(args.pdf)
    pages = parse_pages(args.pages, doc.page_count)
    blocks: list[PdfBlock] = []
    for page_index in pages:
        page = doc[page_index]
        for block in page.get_text("blocks", sort=True):
            x0, y0, x1, y1, text, block_no, block_type = block[:7]
            if block_type != 0:
                continue
            text = compact_pdf_text(text)
            if not text:
                continue
            blocks.append(
                PdfBlock(
                    page=page_index + 1,
                    block=int(block_no),
                    bbox=[round(x0, 2), round(y0, 2), round(x1, 2), round(y1, 2)],
                    text=text,
                )
            )
    doc.close()
    write_json_or_markdown(args.out, [asdict(block) for block in blocks], args.format)


def parse_review_paragraphs(review_path: Path, include_glossary: bool) -> list[ReviewParagraph]:
    lines = review_path.read_text(encoding="utf-8").splitlines()
    paragraphs: list[ReviewParagraph] = []
    current: dict[str, Any] | None = None

    def finish(end_line: int) -> None:
        nonlocal current
        if not current:
            return
        body_lines = current["body"]
        tagged_spans: list[dict[str, Any]] = []
        for offset, line in enumerate(body_lines, current["start_line"] + 1):
            for match in TAG_RE.finditer(line):
                tagged_spans.append(
                    {
                        "color": match.group(1),
                        "review_text": clean_review_text(match.group(2)),
                        "line": offset,
                    }
                )
        plain_text = " ".join(clean_review_text(line) for line in body_lines)
        plain_text = re.sub(r"\s+", " ", plain_text).strip()
        paragraphs.append(
            ReviewParagraph(
                paragraph_id=current["paragraph_id"],
                title=current["title"],
                start_line=current["start_line"],
                end_line=end_line,
                tagged_spans=tagged_spans,
                plain_text=plain_text,
            )
        )
        current = None

    for line_no, line in enumerate(lines, 1):
        if not include_glossary and (
            line.startswith("## {{yellow:13. Glossary}}") or APPENDIX_BOUNDARY_RE.match(line)
        ):
            finish(line_no - 1)
            break
        match = HEADING_RE.match(line)
        if match:
            finish(line_no - 1)
            title = match.group(1)
            id_match = re.match(r"^([A-Za-z]?(?:\d+(?:\.\d+)*-\d+|\d+-\d+|[A-Za-z]-\d+))\.\s+", title)
            paragraph_id = id_match.group(1) if id_match else title.split(".", 1)[0].strip()
            current = {
                "paragraph_id": paragraph_id,
                "title": title,
                "start_line": line_no,
                "body": [],
            }
            continue
        if current is not None:
            if line.startswith("## "):
                continue
            if line.startswith("^return-"):
                continue
            current["body"].append(line)
    else:
        finish(len(lines))

    return paragraphs


def dump_review(args: argparse.Namespace) -> None:
    paragraphs = parse_review_paragraphs(args.review, include_glossary=args.include_glossary)
    write_json_or_markdown(args.out, [asdict(paragraph) for paragraph in paragraphs], args.format)


def write_json_or_markdown(path: Path, records: list[dict[str, Any]], fmt: str) -> None:
    if fmt == "json":
        path.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    lines: list[str] = []
    for record in records:
        if "paragraph_id" in record:
            lines.append(f"### {record['paragraph_id']}. {record['title']}")
            lines.append(f"- lines: {record['start_line']}-{record['end_line']}")
            if record["tagged_spans"]:
                lines.append("- tagged spans:")
                for span in record["tagged_spans"]:
                    lines.append(f"    - {span['color']}: {span['review_text']}")
            lines.append(f"- text: {record['plain_text']}")
        else:
            lines.append(f"### p{record['page']} block {record['block']}")
            lines.append(f"- bbox: {record['bbox']}")
            lines.append(record["text"])
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def add_highlight(page: fitz.Page, rect: fitz.Rect, color: str, content: str, opacity: float) -> None:
    annot = page.add_highlight_annot(rect)
    annot.set_colors(stroke=COLOR_MAP[color])
    annot.set_opacity(opacity)
    annot.set_info(content=content)
    annot.update()


def search_rects(page: fitz.Page, text: str) -> list[fitz.Rect]:
    flags = fitz.TEXT_DEHYPHENATE | fitz.TEXT_PRESERVE_LIGATURES
    hits = page.search_for(text, flags=flags)
    if hits:
        return hits
    relaxed = re.sub(r"\s+", " ", text).strip()
    if relaxed != text:
        hits = page.search_for(relaxed, flags=flags)
    return hits


def block_rect(page: fitz.Page, block_no: int) -> fitz.Rect | None:
    for block in page.get_text("blocks", sort=True):
        x0, y0, x1, y1, _text, current_no, block_type = block[:7]
        if block_type == 0 and int(current_no) == block_no:
            return fitz.Rect(x0, y0, x1, y1)
    return None


def apply_plan(args: argparse.Namespace) -> None:
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    entries = plan.get("highlights", plan if isinstance(plan, list) else [])
    if not isinstance(entries, list):
        raise ValueError("plan must be a list or an object with a 'highlights' list")

    doc = fitz.open(args.pdf)
    manifest: dict[str, Any] = {
        "pdf": str(args.pdf),
        "output": str(args.out),
        "opacity": args.opacity,
        "include_grey": not args.no_grey,
        "hits": [],
        "misses": [],
        "skipped": [],
    }
    occupied: dict[int, list[fitz.Rect]] = {}

    def priority(entry: dict[str, Any]) -> int:
        return COLOR_PRIORITY.get(entry.get("color"), 99)

    for entry in sorted(entries, key=priority):
        color = entry["color"]
        if color not in COLOR_MAP:
            raise ValueError(f"unknown color: {color}")
        if color == "grey" and args.no_grey:
            skipped = dict(entry)
            skipped["reason"] = "grey disabled by --no-grey"
            manifest["skipped"].append(skipped)
            continue
        page_no = int(entry["page"])
        page = doc[page_no - 1]
        content = entry.get("note") or entry.get("paragraph_id") or entry.get("text", "")
        rects: list[fitz.Rect] = []
        if "block" in entry:
            rect = block_rect(page, int(entry["block"]))
            if rect is not None:
                rects = [rect]
        elif "rect" in entry:
            rects = [fitz.Rect(entry["rect"])]
        elif "text" in entry:
            rects = search_rects(page, entry["text"])
            occurrence = entry.get("occurrence")
            if occurrence is not None and rects:
                idx = int(occurrence) - 1
                rects = [rects[idx]] if 0 <= idx < len(rects) else []
        if not rects:
            manifest["misses"].append(entry)
            continue
        accepted_rects: list[fitz.Rect] = []
        page_occupied = occupied.setdefault(page_no, [])
        for rect in rects:
            if any(rect.intersects(existing) for existing in page_occupied):
                skipped = dict(entry)
                skipped["reason"] = "overlaps higher-priority highlight"
                skipped["rect"] = [round(v, 2) for v in rect]
                manifest["skipped"].append(skipped)
                continue
            accepted_rects.append(rect)
            page_occupied.append(rect)
        if not accepted_rects:
            continue
        for rect in accepted_rects:
            add_highlight(page, rect, color, content, args.opacity)
        hit = dict(entry)
        hit["rects"] = [[round(v, 2) for v in rect] for rect in accepted_rects]
        manifest["hits"].append(hit)

    doc.save(args.out, garbage=4, deflate=True)
    doc.close()
    args.manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"wrote {args.out}: {len(manifest['hits'])} hits, "
        f"{len(manifest['misses'])} misses, {len(manifest['skipped'])} skipped"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    dump_pdf_parser = sub.add_parser("dump-pdf", help="extract PDF text blocks")
    dump_pdf_parser.add_argument("--pdf", type=Path, required=True)
    dump_pdf_parser.add_argument("--pages", help="1-indexed page list/ranges, e.g. 1-2,5")
    dump_pdf_parser.add_argument("--out", type=Path, required=True)
    dump_pdf_parser.add_argument("--format", choices=["json", "md"], default="md")
    dump_pdf_parser.set_defaults(func=dump_pdf)

    dump_review_parser = sub.add_parser("dump-review", help="extract review paragraph records")
    dump_review_parser.add_argument("--review", type=Path, required=True)
    dump_review_parser.add_argument("--out", type=Path, required=True)
    dump_review_parser.add_argument("--format", choices=["json", "md"], default="md")
    dump_review_parser.add_argument("--include-glossary", action="store_true")
    dump_review_parser.set_defaults(func=dump_review)

    apply_parser = sub.add_parser("apply-plan", help="apply a reviewed highlight JSON plan")
    apply_parser.add_argument("--pdf", type=Path, required=True)
    apply_parser.add_argument("--plan", type=Path, required=True)
    apply_parser.add_argument("--out", type=Path, required=True)
    apply_parser.add_argument("--manifest", type=Path, required=True)
    apply_parser.add_argument("--opacity", type=float, default=DEFAULT_OPACITY)
    apply_parser.add_argument("--no-grey", action="store_true")
    apply_parser.set_defaults(func=apply_plan)

    return parser


def main() -> None:
    args = build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
