#!/usr/bin/env python3
"""Validate generated Obsidian paper-review links and leftover markup."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("review", type=Path)
    args = parser.parse_args()

    text = args.review.read_text(encoding="utf-8")
    html_ids = set(re.findall(r'id="([^"]+)"', text))
    native_ids = set(re.findall(r"\^([A-Za-z0-9_.-]+)", text))
    ids = html_ids | native_ids
    glossary = set(re.findall(r"^###\s+(?:[A-Z]-\d+\.\s+)?(g-[^\s]+)", text, flags=re.MULTILINE))
    headings = {
        re.sub(r"<[^>]+>", "", heading).strip()
        for heading in re.findall(r"^#{1,6}\s+(.+)$", text, flags=re.MULTILINE)
    }
    md_hrefs = [href.lstrip("^") for href in re.findall(r"\]\(#([^)]+)\)", text)]
    html_hrefs = re.findall(r'href="#([^"]+)"', text)
    html_internal_link_hrefs = re.findall(r'<a\b[^>]*class="[^"]*\binternal-link\b[^"]*"[^>]*href="#([^"]+)"', text)
    native_hrefs = [f"return-{m}" for m in re.findall(r"\[\[#\^return-([A-Za-z0-9_.-]+)\|[^\]]+\]\]", text)]
    heading_hrefs = re.findall(r"\[\[#([^\]^|][^|]+)\|[^\]]+\]\]", text)
    hrefs = md_hrefs + html_hrefs + native_hrefs + heading_hrefs

    missing: list[str] = []
    for href in hrefs:
        if href.startswith("return-") and href not in ids:
            missing.append(href)
        elif href.startswith("g-") and href not in glossary:
            missing.append(href)
        elif not href.startswith("return-") and not href.startswith("g-") and href not in headings:
            missing.append(href)

    leftovers = {
        "raw_color_tags": len(re.findall(r"\{\{(?:yellow|blue|orange|purple|red):", text)),
        "raw_return_blocks": len(re.findall(r"^\^return-", text, flags=re.MULTILINE)),
        "link_label_html_spans": len(re.findall(r"\[[^\]]*<span\b", text)),
        "non_obsidian_html_internal_hrefs": len(html_hrefs) - len(html_internal_link_hrefs),
        "code_fences": text.count("```"),
    }

    print(f"review: {args.review}")
    print(f"return_ids: {len([i for i in ids if i.startswith('return-')])}")
    print(f"native_return_ids: {len([i for i in native_ids if i.startswith('return-')])}")
    print(f"html_return_ids: {len([i for i in html_ids if i.startswith('return-')])}")
    print(f"heading_return_hrefs: {len(heading_hrefs)}")
    print(f"heading_html_spans: {len(re.findall(r'^#{1,6}\s+.*<span\b', text, flags=re.MULTILINE))}")
    print(f"glossary_anchors: {len(glossary)}")
    print(f"hrefs: {len(hrefs)}")
    print(f"missing_targets: {len(missing)}")
    if missing:
        for target in sorted(set(missing)):
            print(f"missing: {target}")
    for key, value in leftovers.items():
        print(f"{key}: {value}")

    return 1 if missing or any(leftovers.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
