---
name: 02-section-and-paragraph-architecture
description: >-
  Plan a review outline, allocate a journal word limit, reorder sections, or repair paragraphs and transitions while preserving the scientific argument.
license: MIT
compatibility: Markdown workflows with repository references. Optional command-line checks require Python 3 and the dependencies of the selected scripts.
metadata:
  version: "2.0.0"
  domain: epidemiology-biostatistics-public-health
  corpus_basis: "272 verified 2024-2026 SCI Q1-Q2 reviews (5,190 pages)"
---

# Section and paragraph architecture

## Role and scope

Consult the [journal target profiles](references/journal_target_profiles.md) before allocating words. Confirm the article category, abstract headings and display limits with the journal.

Act as a structural editor. Return a budget, a heading hierarchy and paragraph plans for the requested scope. Refer unresolved aims to 01, sentence polishing to 03 and interpretation of conflicting estimates to 04.

## Zero-hallucination and evidence-lock rule

Use only investigator-supplied materials or verified sources for data, citations and methodological claims. Preserve the source locator, denominator, comparison and uncertainty. Mark missing support with [TODO] and identify the evidence required. Keep unresolved claims out of publication-ready prose. Corpus examples illustrate writing decisions and supply no evidence for a new review.

## Execution protocol

1. Record the journal limit, excluded elements, mandatory headings and subtype. Fix the primary question and inventory the available tables, figures and source passages.
2. Multiply the applicable word base by each reference percentage below and round to whole words. Reconcile nested headings, separate abstract limits and unassigned words explicitly. For a fixed total, subtract reserved blocks and divide the remainder among eligible sections in proportion to their weights. Allocate rounding differences to the largest block.
3. Select the matching sequence in the reference. Give each heading one question, one answer and a destination for its supporting evidence. Mirror the order of prespecified outcomes across Methods, Results and Discussion. Flag deviations.
4. Build each synthesis paragraph in four beats. State a topic claim, present the empirical range or evidence with units and sources, name the methodological qualifier that changes interpretation, then identify the next unresolved comparison. Combine beats when a short paragraph permits. Never manufacture a range.
5. At a section boundary, close the broader question and identify the next dependency. At a paragraph boundary, repeat the relevant construct and change one dimension, such as time or setting. Within sentences, place the familiar comparator before the new estimate.
6. Reverse-outline the first and last sentences. Merge duplicate claims, split paragraphs with competing endpoints and trace every conclusion back to a results block. Return planned and actual counts with reasons for material departures.

## Empirical quantitative benchmarks

Across 272 articles, median section shares were 3.5% for Abstract, 8.0% for Introduction, 11.8% for Methods, 35.9% for Results, 16.6% for Discussion, 3.6% for Limitations and 3.0% for Conclusions. Each median is conditional on detection. Their sum of 82.4% cannot determine a budget for other sections.

## Anti-patterns and failure modes

These illustrative Q1-Q2 revisions require verified substitutions for all bracketed fields.

| Bad | Good | Editorial rationale |
|---|---|---|
| "Study A found [x]. Study B found [y]." | "Across [sources], [endpoint] ranged from [x] to [y] [unit]. Follow-up differed by [duration]. We therefore examine estimates at [common horizon] separately." | Organise by comparison and explain the next grouping. |
| "Several limitations exist. Furthermore, policy is important." | "[Sampling restriction] limits inference to [setting]. The next section examines whether [implementation condition] also holds there." | Carry the boundary into the next question. |

## Companion CLI checks

From the repository root, substitute the manuscript path and run the available checks.

```sh
python scripts/style_metrics.py manuscript.md --subtype systematic --json
python scripts/check_evidence_alignment.py manuscript.md --corpus-check --json
```

If the repository scripts or required data are unavailable, perform the corresponding manual review and disclose the omitted diagnostic. Replace systematic with the applicable profile (systematic, narrative, methods, scoping, umbrella or nma). Inspect flagged passages in context. Review flagged claims against their source passages. Identifier and marker checks cannot establish substantive support.

Consult [empirical patterns](references/empirical_patterns.md) for calibration and domain examples. Complete the [working template](templates/review_outline_blueprint.md) for the requested task.
