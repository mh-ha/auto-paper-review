# Auto Paper Review Workflow

> Target: reusable scientific paper review and PDF highlighting workflow

## 1. Purpose

This repository provides a reusable workflow for paragraph-level scientific paper review, Obsidian-ready Markdown notes, figure extraction, and plan-based PDF highlighting.

The workflow has two layers:

- Generic workflow files live in this repository.
- Paper-specific PDFs, reviews, figures, and highlight plans live in a user-created `papers/` directory, which is ignored by git by default.

## 2. Repository Files

- `prompt.md`: prompt for generating paragraph-structured review notes.
- `docs/highlight_scheme.md`: color scheme and tagging rules.
- `docs/obsidian_paper_highlights.css`: legacy CSS fallback for HTML/class highlight output.
- `scripts/highlight_pdf.py`: PyMuPDF helper for PDF text dumps, tagged review dumps, and JSON-plan highlight application.
- `scripts/tagged_to_obsidian.py`: converts `{{color:text}}` tags to Paper Highlights plugin syntax, inline HTML, or CSS-class spans.
- `scripts/extract_pdf_figures.py`: extracts figure crops from a JSON plan.
- `scripts/validate_obsidian_review.py`: validates Obsidian return links, glossary links, and leftover raw markup.

Do not commit paper PDFs, private reviews, or generated highlighted PDFs unless you intentionally create a public example.

## 3. Environment

Run commands from this repository root:

```bash
cd /path/to/auto-paper-review
```

Python requirements:

- Python 3.10+
- PyMuPDF importable as `fitz`

Quick check:

```bash
python3 - <<'PY'
import fitz
print(fitz.__doc__.splitlines()[0])
PY
```

The helper scripts use 1-indexed PDF page numbers in command-line options and JSON plans.

## 4. Paper Folder Layout

Create one priority-prefixed short slug folder per paper:

```text
papers/
└── 1_paper_slug/
    ├── paper.pdf
    ├── paper.txt
    ├── paper_review_plugin.md
    ├── paper_review_ko_plugin.md
    ├── figure_extract_plan.json
    ├── figures/
    │   ├── fig1.png
    │   └── fig2.png
    ├── highlight_plan_p1-N.json
    └── paper_highlighted.pdf
```

Recommended final artifacts:

- English review: `paper_review_plugin.md`
- Korean explanatory review, when needed: `paper_review_ko_plugin.md`
- Highlight plan: `highlight_plan_p1-N.json`
- Highlighted PDF: `paper_highlighted.pdf`

## 5. Review Generation Rules

1. Put the source PDF and extracted full text in the paper folder.
2. Use `prompt.md` to generate a temporary clean review.
3. Preserve paragraph order and original section hierarchy.
4. Preserve equations, variables, notation, evidence, caveats, and conceptual distinctions.
5. Preserve claim strength.
   - Do not turn `may`, `possibly`, `we propose`, `evidence suggests`, or `candidate` into stronger claims.
   - Search for invented summary labels and compare them against the source before finalizing.
6. Add glossary entries and Obsidian return links for terms that may not be obvious to the target reader.
7. Keep glossary explanations source-compatible.
8. Run a notation audit before treating the review as complete.
   - Build a source-derived notation ledger from equations, captions, methods text, and local mathematical roles.
   - Explain every nontrivial symbol at or immediately below its first substantive introduction.
   - For indexed variables, explain both the base quantity and the index role.
   - Do not rely on a later appendix notation list as the first explanation.
9. Validate all return links and glossary anchors after plugin conversion.
10. Extract and insert figures before moving to PDF highlighting, unless figures are explicitly deferred.

## 6. Style Rules

English review:

- Use compact technical bullets.
- Prefer front-loaded `concept/key: explanation` bullets for dense scientific content.
- Use labels for mechanisms, variables, equations, results, evidence, caveats, model regimes, and interpretations.
- Avoid prose-like bullets when a role label before the colon improves scanning.
- The reader should be able to scan the left side of bullets and recover the paragraph map: `Setup`, `Mechanism`, `Notation`, `Prediction`, `Evidence`, `Caveat`, `Implication`.

Korean explanatory review:

- Use 개조식 noun-phrase bullets, not prose sentences.
- Preserve the English technical term and add a Korean gloss on first or useful occurrence.
- Avoid finite Korean endings such as `된다`, `되었다`, `한다`, `하였다`, `있다`, `없다`, `이다`, `아니다`, `시사한다`, `주장된다`, `설명한다`, `작동한다`, `결정된다`.
- Prefer noun-phrase endings such as `가능성`, `구성`, `시사`, `설명`, `제안`, `관여`, `이동`, `억제`, `역할`, `필요`.

Both languages:

- Compress clear relations with symbols when source-grounded meaning is unambiguous.
- Use `→` for causal, sequential, or computational flow.
- Use `<`, `>`, `≤`, `≥`, `≈`, and `∝` for paper-supported magnitude, threshold, approximation, and proportionality relations.
- Do not use symbols to hide unexplained notation, omit a necessary caveat, or strengthen the paper's claim.

## 7. Obsidian Review Rules

- Final Markdown syntax uses Paper Highlights plugin syntax: `{!color text}`.
- Every final review must include `## 00. Quick Index` immediately after the title/source block.
- Quick Index entries should link to Obsidian block IDs such as `[[#^return-2-1|2. Methods]]`.
- Every final review heading must be numbered except the document title.
- Paper-body sections keep source-derived numbering: Abstract as `0`, then `1`, `2`, `3`, with subsections like `2.1`.
- Agent-added sections use appendix letters: `A.`, `B.`, `C.`.
- Glossary entries should use stable Obsidian block IDs:
  - In text: `{!orange term} [ᵍ](#^g-term-term)`
  - Glossary heading: `### B-1. g-term-term ^g-term-term`

Validate:

```bash
python3 scripts/validate_obsidian_review.py papers/1_paper_slug/paper_review_plugin.md
```

Korean prose-ending audit:

```bash
rg -n "(된다|되었다|한다|하였다|있다|없다|이다|아니다|시사한다|주장된다|설명한다|작동한다|결정된다)[.]?$" papers/*/*_review_ko_plugin.md
```

## 8. Tagged Review

Create a temporary tagged review only when needed to generate an Obsidian display copy or guide highlight planning.

Use explicit tags only for non-default colors:

```text
{{yellow:section title}}
{{blue:important explanation}}
{{orange:technical concept}}
{{purple:core thesis}}
{{red:limitation or caveat}}
```

Tagging rules:

- Use the most precise meaningful span.
- Do not tag full sentences or full bullets when a smaller term, phrase, equation, or short claim is enough.
- Red requires a context check: limitation, caveat, failure mode, unresolved issue, negative result, or skepticism point.
- Do not derive grey from untagged review text. Grey highlights are selected directly from the PDF wording in the JSON plan.
- The final Markdown artifact is `paper_review_plugin.md`; do not keep the tagged review as a final artifact unless needed for debugging.

Convert tagged review to plugin syntax:

```bash
python3 scripts/tagged_to_obsidian.py \
  --in papers/1_paper_slug/paper_review_tagged.md \
  --out papers/1_paper_slug/paper_review_plugin.md \
  --mode plugin
```

With figure insertion:

```bash
python3 scripts/tagged_to_obsidian.py \
  --in papers/1_paper_slug/paper_review_tagged.md \
  --out papers/1_paper_slug/paper_review_plugin.md \
  --mode plugin \
  --figure-plan papers/1_paper_slug/figure_extract_plan.json
```

## 9. Figure Extraction

Figure plan format:

```json
{
  "figures": [
    {
      "id": "fig1",
      "page": 2,
      "rect": [40, 490, 345, 735],
      "out": "figures/fig1.png",
      "caption": "Figure 1. ...",
      "insert_after": "### 1-1."
    }
  ]
}
```

Extract:

```bash
python3 scripts/extract_pdf_figures.py \
  --pdf papers/1_paper_slug/paper.pdf \
  --plan papers/1_paper_slug/figure_extract_plan.json \
  --manifest papers/1_paper_slug/figure_manifest.json \
  --out-dir papers/1_paper_slug
```

Inspect the manifest and confirm every crop is nonblank.

## 10. PDF Highlighting

Dump PDF blocks:

```bash
python3 scripts/highlight_pdf.py dump-pdf \
  --pdf papers/1_paper_slug/paper.pdf \
  --out papers/1_paper_slug/paper_blocks.md \
  --format md
```

Dump tagged review spans:

```bash
python3 scripts/highlight_pdf.py dump-review \
  --review papers/1_paper_slug/paper_review_tagged.md \
  --out papers/1_paper_slug/review_spans.md \
  --format md
```

Apply a reviewed highlight plan:

```bash
python3 scripts/highlight_pdf.py apply-plan \
  --pdf papers/1_paper_slug/paper.pdf \
  --plan papers/1_paper_slug/highlight_plan_p1-N.json \
  --out papers/1_paper_slug/paper_highlighted.pdf
```

PDF highlighting principles:

- The JSON plan is the source of truth.
- Search phrases must be exact source wording whenever possible.
- Use `occurrence` when the same phrase appears multiple times on a page.
- Do not highlight broken line-wrap fragments, partial words, or arbitrary chunks.
- Do not fill pages by quota. Annotation count and blank-run checks are diagnostics only.
- After applying a plan, inspect at least one early, middle, and late page.

## 11. Cleanup

Before committing:

- Keep source workflow files and public examples only.
- Do not commit `papers/`, paper PDFs, generated highlighted PDFs, private notes, `__pycache__/`, or `.DS_Store`.
- Delete temporary tagged reviews and dump files unless they are part of a curated public example.
