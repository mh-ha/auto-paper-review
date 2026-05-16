# PDF Highlight Scheme

> 대상: neuroscience paper review/highlight workflow | 작성일: 260508

## 1. Principle

- Highlight the smallest meaningful span, not whole sentences.
- Use the most precise meaningful unit for the intended color.
  - This may be a single technical term, a noun phrase, an equation label, a mechanistic phrase, or a short claim.
  - The span must be a valid English meaning unit. Preserve complete compound terms and noun phrases, e.g. `recurrent normalization`, `recurrent gain`, `effective time constant`, `derivative-like recurrent connectivity`, not isolated modifiers such as `recurrent`.
  - Do not use length as the primary rule.
  - Do not color a whole sentence or bullet when a smaller term/phrase carries the concept or message.
  - A longer clause is acceptable only when shortening it would lose the paper's actual claim.
- Do not manually tag normal explanatory text unless there is a concrete reason.
- Do not under-tag core scientific content. Precision means cutting the span down to the concept/message-bearing unit, not leaving important claims uncolored.
- For every substantive paragraph, actively ask whether it contains:
  - a paper-defining claim or conclusion (`purple`).
  - a mechanism, operational relation, model comparison, or empirical result (`blue`).
  - a technical concept, variable, cell type, brain area, or named phenomenon (`orange`).
  - a limitation, caveat, failure mode, confound, or negative result (`red`).
- A normal paragraph with real scientific content should usually contain at least one non-yellow tag. Dense method/model/result paragraphs often need two to four non-yellow tags, each clipped to the smallest useful span.
- Very short transition paragraphs may have no non-yellow tag, but this should be the exception.
- Avoid front-loaded coloring. Do not spend the tagging effort mostly on abstract/introduction/results and then leave discussion, limitations, methods, or prediction sections nearly plain.
- Perform a section-balance pass from the end of the paper backward. Each substantive top-level section and subsection should be checked independently for important claims, methods, caveats, and variables.
- Methods sections should not be colored as heavily as conceptual result sections, but important equations, variables, fitting procedures, model comparison criteria, preprocessing choices, and exclusion criteria still need precise tags.
- Equations and inline math can be highlighted.
  - If a math expression or equation is the precise meaning-bearing unit, tag it directly.
  - Examples: `{{blue:$R_j$ depends on $D_j$}}`, `{{blue:$R_j = \gamma D_j^n/(\sigma^n + \sum_k D_k^n)$}}`.
  - Do not avoid highlighting equations because older HTML/Obsidian rendering could not handle math reliably; the Paper Highlights plugin supports math-containing highlights.
- Do not derive `grey` from review text.
- Apply `grey` by reading the PDF itself and selecting important normal/background wording only when it helps the reader follow the paper's argument.
- Apply `grey` only to narrow-to-medium PDF wording spans; never use full-paragraph grey blocks behind other colors.
- Coverage metrics are diagnostics, not quotas. Never add highlights merely to fill a page, match a target count, or remove visually blank runs.
- Highlighting must be guided by the review's paragraph-level summary and by the source paragraph's meaning. The PDF plan should answer: "What wording helps recover the paper's core claim, mechanism, evidence, caveat, or transition?"
- Do not highlight broken PDF line fragments or partial words. If a word is split by line wrapping or hyphenation, choose a shorter stable phrase, a nearby complete concept phrase, or omit the span.
- PDF colors should use very light pastel tones with about 35% opacity.
- Do not allow overlapping highlights; if spans overlap, keep only the higher-priority color.
- Preserve the clean reading note as the untagged source.
- Add highlight tags only in a separate tagged review copy.

## 2. Colors

| Tag | Color | Use | Minimum unit |
|---|---|---|---|
| `yellow` | Yellow | Section, subsection, paragraph titles | Heading/title span |
| `grey` | Grey | Important normal/background PDF wording selected from the paper itself | Narrow-to-medium phrase |
| `blue` | Blue | Important phrase, operational detail, model relation, empirical result, or major explanation | Minimal phrase or explanatory clause |
| `orange` | Orange | Important concept or technical term; use sparingly | Concept/noun phrase |
| `purple` | Purple | Core thesis or paper-defining claim | Minimal claim phrase |
| `red` | Red | Limitation, negative effect, uncertainty, caveat, or suspicious point | Minimal caution phrase |

`red` is context-dependent. Do not mark a phrase red merely because it contains `not`, `without`, `disabled`, or another negative word. Use red only when the surrounding sentence makes the phrase a limitation, failure mode, caveat, missing piece, unresolved question, negative empirical/model result, or reason for skepticism. Conversely, a negative phrase such as `not possible to reconstruct the input drive` should be red when it expresses a real limitation of a model regime.

## 3. Priority

If a span could receive multiple colors, use this priority:

`red > purple > blue > orange > yellow > grey`

Examples:

- `normalization is a canonical neural computation` → `purple`, not `orange`
- `challenging to determine whether normalization is computed de novo` → `red`
- `normalization pool` → `orange`
- `summed activity of a pool of neurons` → `blue`
- If a technical term sits inside an important explanatory clause, prefer `blue` for the explanation instead of `orange` for the term.
- If a paragraph states a result such as `most fields prefer the gain-control model`, tag the result phrase blue or purple, not the whole bullet.
- If a paragraph introduces variables such as `$A_x$`, `$k_\theta$`, `$Wz^2$`, `$g$`, or `$\tau$`, tag the smallest variable/function relation when it is central to the argument.
- If the equation itself is the mechanism or result, tag the equation rather than only its verbal label.

## 4. Tag Syntax

Use double-brace span tags in the tagged review copy:

```text
{{purple:normalization is a canonical neural computation}}
{{orange:normalization pool}}
{{blue:summed activity of a pool of neurons}}
{{red:challenging to determine whether normalization is computed de novo}}
{{yellow:Normalization in the retina}}
```

Rules:

- The text inside the tag should be an exact phrase that appears in the PDF whenever possible.
- Keep tags short and search-friendly.
- Run a tag precision check before converting to Obsidian. Any long non-yellow tag must be justified by indivisible meaning; otherwise reduce it to the specific concept/message-bearing span.
- Avoid tagging punctuation unless needed for search.
- LaTeX braces inside math are allowed in tags, e.g. `{{blue:$R_j = \frac{D_j}{\sigma + S_j}$}}`.
- Do not overlap tags.
- Do not wrap all normal text in `{{grey:...}}`; leave it untagged.
- Grey PDF highlights must be chosen from the PDF wording, not inferred from untagged review text.
- Grey should cover only important normal/background content and must not overlap special colors.
- A successful PDF highlight pass is not defined by `misses: 0`. It must also pass a meaning audit:
  - Each highlight should be traceable to a review paragraph's core summary or to source wording needed to understand that summary.
  - Compare total annotations/page, grey annotations/page, and non-grey annotations/page only as a diagnostic for accidental sparsity or overload.
  - Do not force a paper to match `1_norm` density. `1_norm` is a reference for possible coverage, not a quota.
- Grey must not become the dominant visual language either.
  - Treat grey as contextual reading support, not the main analytic signal.
  - After applying the plan, semantic colors (`blue`, `orange`, `purple`, `red`) should usually be at least about one third of non-title annotations.
  - If grey exceeds about two thirds of all annotations, rebalance by converting genuinely important source-wording spans to semantic colors and pruning redundant grey.
  - A paper can have lower semantic density than `1_norm`, but it should not look like a grey wash with rare colored concepts.
- Density and balance must be interpreted through semantic usefulness.
  - If a substantive page looks sparse, inspect the review paragraph and the source text before adding anything.
  - Add only spans that carry a claim, mechanism, evidence, caveat, variable relation, or necessary background.
  - Do not fix sparsity by adding line chunks, arbitrary rectangles, or near-whole paragraphs.
- Annotation count is only a proxy. Always audit word-level coverage after rendering:
  - Estimate highlighted word coverage per body page.
  - Estimate semantic word share: words covered by `blue`, `orange`, `purple`, or `red` divided by all highlighted words.
- If a substantive page appears under-highlighted, inspect it manually and supplement only with meaning-bearing spans.
  - If semantic word share is below about one third, the PDF is still grey-dominant even if annotation counts look balanced.
  - Later discussion/prediction/limitation pages must receive the same semantic inspection as early pages; a late-page drop is a prompt to review important claims and caveats, not a quota to fill.
- Also audit visible blank runs, but treat them as prompts for semantic review, not regions to fill.
  - A long unhighlighted run is acceptable if it is connective, redundant, or bibliographic.
  - If it contains a mechanism, claim, concept, prediction, caveat, or important transition, highlight the smallest complete phrase that carries that meaning.
  - Do not use rect-based highlights for blank-run filling.
- After applying a PDF plan, inspect at least one early, middle, and late page. If the page looks mostly plain despite dense scientific content, add PDF-derived grey and exact source-wording colored spans before moving to the next paper.
- Do not make orange the dominant color; reserve orange for terms whose definition or identity matters.
- Prefer blue for important mechanistic/explanatory wording, not only isolated terms.
- Do not let purple/red disappear from applied papers. Even when the paper is mostly constructive, tag the main conclusion as purple and methodological caveats or model failures as red.
- After tagging, compute per-paper and per-section counts. As a rough audit, the number of non-yellow tags should usually be at least the number of substantive paragraph headings, and no substantive section should contain a long run of uncolored paragraphs unless those paragraphs are only bibliographic/transition material.
- If a phrase occurs multiple times and only one occurrence should be highlighted, add local context in the later highlight manifest/script rather than lengthening the tag excessively.

## 5. Workflow

1. Keep the clean review markdown unchanged.
2. Add span tags to a separate tagged review copy.
3. Later, run a PyMuPDF script that:
    - parses `{{color:text}}` tags,
    - does not derive grey from untagged review text,
    - applies grey only for PDF wording explicitly selected in the plan,
    - applies very light pastel colors with about 35% opacity,
    - prevents overlapping highlights by keeping only the higher-priority color,
    - searches the PDF for `text`,
    - applies the corresponding highlight annotation,
    - writes a separate highlighted PDF.

## 6. PyMuPDF Color Map

Suggested RGB values:

```yaml
yellow: [1.0, 0.98, 0.68]
grey: [0.9, 0.9, 0.9]
blue: [0.72, 0.84, 1.0]
orange: [1.0, 0.82, 0.62]
purple: [0.86, 0.76, 1.0]
red: [1.0, 0.7, 0.7]
opacity: 0.35
```
