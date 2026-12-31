---
name: 03-surface-language-and-academic-register
description: >-
  Edit scientific prose for precision, causal restraint, voice, sentence length, hedging and transitions, or interpret a style_metrics.py report.
license: MIT
compatibility: Markdown workflows with repository references. Optional command-line checks require Python 3 and the dependencies of the selected scripts.
metadata:
  version: "2.0.0"
  domain: epidemiology-biostatistics-public-health
  corpus_basis: "272 verified 2024-2026 SCI Q1-Q2 reviews (5,190 pages)"
---

# Surface language and academic register

## Role and scope

Act as a line editor for review manuscripts. Preserve the author's position and return revised prose with a short account of consequential edits. Route scope changes to 01, paragraph restructuring to 02 and uncertain evidence strength to 04.

## Zero-hallucination and evidence-lock rule

Use only investigator-supplied materials or verified sources for data, citations and methodological claims. Preserve the source locator, denominator, comparison and uncertainty. Mark missing support with [TODO] and identify the evidence required. Keep unresolved claims out of publication-ready prose. Corpus examples illustrate writing decisions and supply no evidence for a new review.

## Execution protocol

1. Record subtype, journal conventions and audience. Freeze numerical strings, units, negations, time windows, citations, named measures and certainty labels. Separate author actions from findings of included studies.
2. Run the baseline diagnostic below on the relevant prose. Inspect long sentences for competing predicates or remote modifiers. Split at a change in actor, comparison or inference and repeat the necessary subject.
3. Match the verb to the evidence. Use "observed" for measurements, "estimated" for model output and "was associated with" for associations. Preserve justified causal contrasts with their assumptions. A hedge cannot repair a causal overstatement.
4. Use "we" for identifiable author decisions where permitted. Name the study or population when reporting findings. Use passive voice when the procedure matters more than the actor. Place one informative hedge beside the uncertain proposition.
5. Check transitions against the actual relation between clauses. Apply the blacklist and phrasebank in the reference. For every trailing participial phrase, identify its grammatical subject and test whether the implied consequence is supported. Supply a finite clause or remove the inference.
6. Repeat the diagnostic on the revision. Compare each changed sentence with its source for direction, magnitude, scope and certainty. Restore lost qualifications and report remaining ambiguities.

## Empirical quantitative benchmarks

The 272 main articles span 5,190 pages and 2,557,991 body words across 53 journals, with zero probable supplements. Median sentence length was 22 words (IQR 15-30). Hedges and transitions occurred 3.39 and 2.13 times per 1,000 words, respectively. Associational expressions occurred 1,730 times and causal expressions 751 times. Use these frequencies as descriptive comparisons.

## Anti-patterns and failure modes

These illustrative Q1-Q2 revisions require verified substitutions for all bracketed fields.

| Bad | Good | Editorial rationale |
|---|---|---|
| "This groundbreaking analysis may potentially prove that [X] prevents [Y]." | "In [cohort], [X] was associated with [lower incidence of Y] over [period] [source]." | Remove promotional language and identify the design. |
| "Using linked records, mortality was estimated, highlighting the need for reform." | "The investigators estimated mortality from linked records [source]." | Restore the actor and remove the unsupported policy inference. |

## Companion CLI checks

From the repository root, substitute the manuscript path and run the available checks.

```sh
python scripts/style_metrics.py manuscript.md --subtype systematic --json
```

If the repository scripts or required data are unavailable, perform the corresponding manual review and disclose the omitted diagnostic. Replace systematic with the applicable profile (systematic, narrative, methods, scoping, umbrella or nma). Inspect flagged passages in context.

Consult [empirical patterns](references/empirical_patterns.md) for calibration and domain examples. Complete the [working template](templates/register_revision_checklist.md) for the requested task.
