#!/usr/bin/env python3
"""Convert paper highlight tags to Obsidian-renderable highlight syntax.

Input tags:
    {{blue:text}}
    [{{orange:text}}](#anchor)

Output:
    plugin mode:
        {!blue text}
        {!orange text} [ᵍ](#anchor)

    inline mode:
        <span style="...">text</span>
        <span style="...">text</span>[ᵍ](#anchor)

    class mode:
        <span class="paper-hl paper-hl-blue">text</span>
        <span class="paper-hl paper-hl-orange">text</span>[ᵍ](#anchor)

Keep internal links outside colored spans. The default plugin mode requires the
Paper Highlights Obsidian plugin and supports math inside highlighted ranges.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


COLORS = "yellow|grey|blue|orange|purple|red"
TAG_RE = re.compile(r"\{\{(" + COLORS + r"):([^\n]*?)\}\}")
LINKED_TAG_RE = re.compile(r"\[\{\{(" + COLORS + r"):([^\n]*?)\}\}\]\(([^)]+)\)")
BLOCK_ID_RE = re.compile(r"^\^return-([A-Za-z0-9_.-]+)\s*$")
BLOCK_LINK_RE = re.compile(r"\[\[#\^return-([A-Za-z0-9_.-]+)\|([^\]]+)\]\]")

STYLE_MAP = {
    "yellow": "background: rgba(255, 250, 173, 0.55);",
    "grey": "background: rgba(230, 230, 230, 0.65);",
    "blue": "background: rgba(184, 214, 255, 0.55);",
    "orange": "background: rgba(255, 209, 158, 0.55);",
    "purple": "background: rgba(220, 194, 255, 0.55);",
    "red": "background: rgba(255, 179, 179, 0.55);",
}
BASE_STYLE = (
    "border-radius: 3px; padding: 0.05em 0.16em; "
    "box-decoration-break: clone; -webkit-box-decoration-break: clone;"
)


def style_for(color: str) -> str:
    return f"{STYLE_MAP[color]} {BASE_STYLE}"


def span(color: str, text: str, mode: str) -> str:
    if mode == "plugin":
        return f"{{!{color} {text}}}"
    if mode == "class":
        return f'<span class="paper-hl paper-hl-{color}">{text}</span>'
    return f'<span style="{style_for(color)}">{text}</span>'


def anchor(color: str, label: str, target: str, mode: str) -> str:
    marker = "ᵍ" if target.startswith("#g-") else "ᵎ"
    separator = " " if mode == "plugin" else ""
    return f"{span(color, label, mode)}{separator}[{marker}]({target})"


def heading_span(label: str, mode: str) -> str:
    match = re.match(r"^((?:\d+(?:\.\d+)*(?:-\d+)?|[A-Za-z](?:-\d+)?)\.\s+)(.+)$", label)
    if match:
        prefix, title = match.groups()
        return f"{prefix}{span('yellow', title, mode)}"
    return span("yellow", label, mode)


def return_alias(label: str) -> str:
    return re.split(r"\.\s+", label, 1)[0]


def figure_markdown(item: dict[str, object]) -> list[str]:
    out = str(item["out"])
    alt = str(item.get("alt") or item.get("id") or "")
    title = str(item.get("title") or "").strip()
    summary = str(item.get("summary") or "").strip()
    caption = str(item.get("note") or item.get("caption") or "").strip()
    link_style = str(item.get("link_style", "wikilink"))
    if link_style == "markdown":
        image = f"![{alt}]({out})"
    else:
        image = f"![[{out}]]"
    lines = ["", image]
    if title and summary:
        lines.append(f"{title}: {summary}")
    elif title:
        lines.append(title)
    elif summary:
        lines.append(summary)
    elif caption:
        lines.append(caption)
    subfigures = item.get("subfigures") or []
    if isinstance(subfigures, list) and subfigures:
        lines.append("")
        for subfigure in subfigures:
            if isinstance(subfigure, str):
                lines.append(f"- {subfigure}")
                continue
            if not isinstance(subfigure, dict):
                continue
            label = str(subfigure.get("label", "")).strip()
            text = str(subfigure.get("text", "")).strip()
            if label and text:
                lines.append(f"- {label}: {text}")
            elif text:
                lines.append(f"- {text}")
    return lines


def insert_figures(text: str, figure_plan: Path | None) -> str:
    if figure_plan is None:
        return text
    plan = json.loads(figure_plan.read_text(encoding="utf-8"))
    figures = plan.get("figures", plan if isinstance(plan, list) else [])
    by_marker: dict[str, list[dict[str, object]]] = {}
    for item in figures:
        marker = item.get("insert_after")
        if not marker:
            continue
        by_marker.setdefault(str(marker), []).append(item)

    lines: list[str] = []
    inserted: set[str] = set()
    for line in text.splitlines():
        lines.append(line)
        for marker, items in by_marker.items():
            if marker in line and marker not in inserted:
                for item in items:
                    lines.extend(figure_markdown(item))
                inserted.add(marker)

    missing = [marker for marker in by_marker if marker not in inserted]
    if missing:
        raise ValueError(f"figure insert_after marker not found: {missing}")
    return "\n".join(lines) + "\n"


def place_native_return_blocks(text: str) -> str:
    lines = text.splitlines()
    out: list[str] = []
    pending: str | None = None
    for line in lines:
        match = BLOCK_ID_RE.match(line.strip())
        if match:
            pending = f"^return-{match.group(1)}"
            continue
        if pending and line.strip() and not line.lstrip().startswith("#") and not line.startswith("![["):
            out.append(f"{line} {pending}")
            pending = None
            continue
        out.append(line)
    if pending:
        out.append(pending)
    return "\n".join(out) + "\n"


def convert_text(text: str, mode: str, figure_plan: Path | None = None) -> str:
    text = insert_figures(text, figure_plan)
    text = place_native_return_blocks(text)
    text = BLOCK_LINK_RE.sub(lambda m: f"[[#^return-{m.group(1)}|{return_alias(m.group(2))}]]", text)

    def replace_plain_glossary_link(match: re.Match[str]) -> str:
        label, target = match.groups()
        return f"{span('orange', label, mode)}[ᵍ](#{target})"

    text = re.sub(r"\[([^{}\]\n]+)\]\(#(g-[^)]+)\)", replace_plain_glossary_link, text)

    def replace_link(match: re.Match[str]) -> str:
        color, label, target = match.groups()
        return anchor(color, label, target, mode)

    text = LINKED_TAG_RE.sub(replace_link, text)

    def replace_tag(match: re.Match[str]) -> str:
        color, label = match.groups()
        return span(color, label, mode)

    converted_lines: list[str] = []
    for line in text.splitlines():
        if line.lstrip().startswith("#"):
            converted_lines.append(TAG_RE.sub(lambda m: heading_span(m.group(2), mode) if m.group(1) == "yellow" else m.group(2), line))
        else:
            converted_lines.append(TAG_RE.sub(replace_tag, line))
    out = "\n".join(converted_lines) + "\n"
    if mode == "class" and not out.startswith("---\n"):
        out = "---\ncssclasses:\n  - paper-review-highlights\n---\n\n" + out
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--in", dest="input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--figure-plan", type=Path, help="optional JSON plan with figure insertion metadata")
    parser.add_argument(
        "--mode",
        choices=["plugin", "inline", "class"],
        default="plugin",
        help="plugin writes {!color text}; inline writes style attributes; class requires the CSS snippet",
    )
    args = parser.parse_args()

    text = args.input.read_text(encoding="utf-8")
    args.out.write_text(convert_text(text, args.mode, args.figure_plan), encoding="utf-8")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
