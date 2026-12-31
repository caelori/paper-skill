---
name: 06-figure-table-and-visual-synergy
description: >-
  Plan or revise manuscript figures, tables, captions and in-text references when evidence needs a clear visual comparison, a traceable denominator or an accessible display.
license: MIT
compatibility: Markdown workflows with repository references. Optional command-line checks require Python 3 and the dependencies of the selected scripts.
metadata:
  version: "2.0.0"
  domain: epidemiology-biostatistics-public-health
  corpus_basis: "272 verified 2024-2026 SCI Q1-Q2 reviews (5,190 pages)"
---

# Figure, table and visual synergy

## Role and scope

Act as the scientific graphics editor. Select displays and reconcile them with the prose. Refer synthesis decisions to Skill 04, inferential boundaries to Skill 05 and model or diagnostic validity to Skill 07.

## Zero-hallucination and evidence-lock rule

Use only supplied materials or verified sources for data, quotations, citations and study procedures. Record the source location for each substantive claim. Mark missing or conflicting evidence [TODO] and specify what would resolve it. Corpus examples illustrate writing decisions only. Keep proposed analyses distinct from completed work.

## Execution protocol

1. Inventory each claim, source table or analysis output, denominator and comparison. Assign one primary purpose to each display. Prefer a table for exact lookup and a figure for shape, sequence or contrast. Remove duplicate displays unless they answer distinct questions.
2. Allocate main-text space to evidence needed to judge the central claim. Place supporting detail in explicitly cited supplements, subject to journal limits. Select an archetype using the reference table.
3. Specify axes, transformations, units, reference category, uncertainty and panel order. Distinguish missing observations from zero. Pair color with symbols or labels and write alternative text conveying the comparison and principal exception.
4. Build a self-contained caption in this order. Give a descriptive title, explain encodings and units, define the sample and timeframe, expand abbreviations, then state the statistical method and interval meaning. For a schematic, identify assumed relations and omit inapplicable statistical fields.
5. Cite displays in order of first mention within each series. In prose, synthesize the dominant pattern and any consequential outlier. Quote only decision-critical values. Leave row-level retrieval to the table.
6. Return a planning sheet, captions, callout sentences and discrepancy list. Compare every plotted value and denominator against its source. Run the visual checker after renumbering and manually inspect panel letters, supplementary labels and first mentions.

## Empirical quantitative benchmarks

Across 272 articles, the median was 3 figures (IQR 1-4) and 1 table (IQR 0-2). Median captions contained 28 words for figures and 12 for tables, including labels. Retain essential definitions even when captions exceed the median.

## Anti-patterns and failure modes

Illustrative Q1-Q2 revisions require verification against the display.

| Bad | Good |
|---|---|
| Figure 1. Results. | Figure 1. Risk ratios for [TODO] by follow-up period. Squares represent study estimates and horizontal lines indicate 95% confidence intervals. |
| Table 1 shows the values for each cohort in turn. | Estimates were similar across cohorts except in the cohort with the shortest follow-up (Table 1). |
| Empty map regions indicate no cases. | Hatching identifies regions without surveillance data. A separate category denotes zero reported cases. |

## Companion CLI checkers

From the paper-skill repository root, substitute the actual UTF-8 manuscript path. If the scripts or input are unavailable, record [TODO] and perform the corresponding manual review.

```sh
python scripts/style_metrics.py manuscript.md
python scripts/check_evidence_alignment.py manuscript.md
python scripts/check_figures_tables.py manuscript.md
```

Inspect register, claim support and display references, respectively. Reconcile findings against the source, correct confirmed errors and rerun affected checks. Report unresolved findings. A clean scan cannot establish scientific validity.

Consult [empirical patterns](references/empirical_patterns.md) for domain examples. Complete the [working template](templates/visual_planning_sheet.md) for the requested output.

## Handoff to Skill 09

Skill 06 governs visual information architecture, caption writing and non-redundant prose-figure synthesis. Specify the comparison, denominators, uncertainty, panel order and the inference reserved for the text.

Send the approved display plan, source estimates and target venue to [Skill 09](../09-scientific-plotting-and-visual-design/SKILL.md) for physical journal dimensions, color vision deficiency (CVD)-safe palettes, typography, Python or R plotting code and quality assurance with `scripts/check_figure_spec.py`. Reconcile the exported labels and intervals with the caption and prose after resizing.
