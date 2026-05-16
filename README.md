# Auto Paper Review

Reusable workflow for generating structured scientific paper reviews, Obsidian-ready highlight notes, PDF highlight plans, and figure crops.

The workflow was built for neuroscience papers, but the core pattern is general:

1. Generate paragraph-structured Markdown notes from a paper.
2. Preserve equations, notation, caveats, and source claim strength.
3. Convert optional color tags to Paper Highlights plugin syntax.
4. Build a human/agent-reviewed JSON plan for PDF highlights.
5. Apply highlights and extract figures with PyMuPDF helpers.

## Repository Layout

```text
auto-paper-review/
├── README.md
├── prompt.md
├── docs/
│   ├── AGENT_WORKFLOW.md
│   ├── highlight_scheme.md
│   └── obsidian_paper_highlights.css
├── scripts/
│   ├── extract_pdf_figures.py
│   ├── highlight_pdf.py
│   ├── tagged_to_obsidian.py
│   └── validate_obsidian_review.py
└── examples/
```

## Requirements

- Python 3.10+
- PyMuPDF

Install:

```bash
python3 -m pip install pymupdf
```

Quick check:

```bash
python3 - <<'PY'
import fitz
print(fitz.__doc__.splitlines()[0])
PY
```

## Basic Workflow

Create one folder per paper:

```text
papers/
└── 1_paper_slug/
    ├── paper.pdf
    ├── paper.txt
    ├── paper_review_plugin.md
    ├── paper_review_ko_plugin.md
    ├── figure_extract_plan.json
    ├── figures/
    ├── highlight_plan_p1-N.json
    └── paper_highlighted.pdf
```

Use `prompt.md` to draft a paragraph-structured review. Use `docs/AGENT_WORKFLOW.md` as the operating checklist.

## Tools

Dump PDF text blocks:

```bash
python3 scripts/highlight_pdf.py dump-pdf --pdf papers/1_paper_slug/paper.pdf --out papers/1_paper_slug/paper_blocks.md --format md
```

Dump tagged review spans:

```bash
python3 scripts/highlight_pdf.py dump-review --review papers/1_paper_slug/paper_review_tagged.md --out papers/1_paper_slug/review_spans.md --format md
```

Apply a highlight plan:

```bash
python3 scripts/highlight_pdf.py apply-plan --pdf papers/1_paper_slug/paper.pdf --plan papers/1_paper_slug/highlight_plan_p1-N.json --out papers/1_paper_slug/paper_highlighted.pdf
```

Convert tagged review syntax to Obsidian Paper Highlights syntax:

```bash
python3 scripts/tagged_to_obsidian.py --in papers/1_paper_slug/paper_review_tagged.md --out papers/1_paper_slug/paper_review_plugin.md --mode plugin
```

Validate an Obsidian review:

```bash
python3 scripts/validate_obsidian_review.py papers/1_paper_slug/paper_review_plugin.md
```

Extract figures from a JSON crop plan:

```bash
python3 scripts/extract_pdf_figures.py --pdf papers/1_paper_slug/paper.pdf --plan papers/1_paper_slug/figure_extract_plan.json --manifest papers/1_paper_slug/figure_manifest.json
```

## Notes

- This repository does not include paper PDFs or private paper reviews.
- The active Obsidian output format is Paper Highlights plugin syntax: `{!color text}`.
- The CSS snippet in `docs/obsidian_paper_highlights.css` is legacy fallback material.
- PDF highlighting is plan-guided, not fully automatic. Review every highlight plan before applying it.
