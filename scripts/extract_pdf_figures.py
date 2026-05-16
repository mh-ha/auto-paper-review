#!/usr/bin/env python3
"""Extract PDF figure crops from a reusable JSON plan.

Plan format:
{
  "figures": [
    {
      "id": "fig1",
      "page": 2,
      "rect": [40, 490, 345, 735],
      "out": "figures/fig1.png",
      "caption": "Figure 1. ...",
      "insert_after": "## {{yellow:Section heading}}"
    }
  ]
}

Coordinates are PDF points in 1-indexed page coordinates. Use `dump-pdf` from
highlight_pdf.py or a PDF viewer to estimate rectangles.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import fitz


def is_nonblank_png(path: Path) -> bool:
    doc = fitz.open(path)
    pix = doc[0].get_pixmap(alpha=False)
    samples = pix.samples
    doc.close()
    if not samples:
        return False
    first = samples[:3]
    return any(samples[i : i + 3] != first for i in range(0, len(samples), 3))


def extract(args: argparse.Namespace) -> None:
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    figures = plan.get("figures", plan if isinstance(plan, list) else [])
    if not isinstance(figures, list):
        raise ValueError("plan must be a list or an object with a 'figures' list")

    doc = fitz.open(args.pdf)
    base_dir = args.out_dir or args.plan.parent
    manifest: dict[str, Any] = {
        "pdf": str(args.pdf),
        "plan": str(args.plan),
        "base_dir": str(base_dir),
        "figures": [],
    }

    for item in figures:
        page_no = int(item["page"])
        rect = fitz.Rect(item["rect"])
        zoom = float(item.get("zoom", args.zoom))
        matrix = fitz.Matrix(zoom, zoom)
        page = doc[page_no - 1]
        pix = page.get_pixmap(matrix=matrix, clip=rect, alpha=False)

        out_path = base_dir / item["out"]
        out_path.parent.mkdir(parents=True, exist_ok=True)
        pix.save(out_path)

        record = dict(item)
        record["resolved_out"] = str(out_path)
        record["width"] = pix.width
        record["height"] = pix.height
        record["nonblank"] = is_nonblank_png(out_path)
        manifest["figures"].append(record)

    doc.close()
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    failures = [f for f in manifest["figures"] if not f["nonblank"]]
    print(f"wrote {len(manifest['figures'])} figures; nonblank failures: {len(failures)}")
    if failures:
        for failure in failures:
            print(failure["id"], failure["resolved_out"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, help="base directory for relative figure output paths")
    parser.add_argument("--zoom", type=float, default=2.0)
    args = parser.parse_args()
    extract(args)


if __name__ == "__main__":
    main()
