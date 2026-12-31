---
name: 04-argumentation-and-evidence-synthesis
description: >-
  Audit claim support, choose pooling or synthesis without meta-analysis, interrogate heterogeneity, and calibrate conclusions to risk of bias and certainty.
license: MIT
compatibility: Markdown workflows with repository references. Optional command-line checks require Python 3 and the dependencies of the selected scripts.
metadata:
  version: "2.0.0"
  domain: epidemiology-biostatistics-public-health
  corpus_basis: "272 verified 2024-2026 SCI Q1-Q2 reviews (5,190 pages)"
---

# Argumentation and evidence synthesis

## Role and scope

Act as an evidence synthesis methodologist. Return an outcome-specific claim matrix, synthesis rationale and defensible conclusion. Return undefined questions to 01, section order to 02 and wording alone to 03. Preserve the registered analysis plan and identify departures.

## Zero-hallucination and evidence-lock rule

Use only investigator-supplied materials or verified sources for data, citations and methodological claims. Preserve the source locator, denominator, comparison and uncertainty. Mark missing support with [TODO] and identify the evidence required. Keep unresolved claims out of publication-ready prose. Corpus examples illustrate writing decisions and supply no evidence for a new review.

## Execution protocol

1. Lock one atomic claim per outcome, comparison and horizon. Record the source locator, design, population, sample and event denominators, effect scale, reference direction, adjustment, estimate and interval. Link multiple reports of one cohort. Separate extracted observations, reproducible calculations and interpretation.
2. Test compatibility of estimands, outcomes, follow-up, populations and designs. Check units, transformations, standard errors and dependence from shared controls or repeated observations. Pool only compatible estimates with usable uncertainty and a justified dependence model. Document model assumptions, weighting and variance estimation. A random-effects model cannot repair incompatible targets.
3. If pooling fails for an outcome, document why. For intervention effects, follow Synthesis Without Meta-analysis (SWiM) reporting principles. Prespecify groups and ordering, explain metric conversions and study prioritisation, describe the synthesis method, display individual estimates and uncertainty, and discuss variation and limitations. Avoid counting statistically significant studies. Retain eligible quantitative subsets separately.
4. Apply the heterogeneity ladder below. For NMA, additionally assess network connectivity, transitivity and agreement of direct and indirect evidence where estimable. Report uncertainty in rankings.
5. Apply the design-specific appraisal guide in the reference. Link each material bias to the affected estimate, plausible direction or unknown direction, and consequences for interpretation. Distinguish study appraisal from outcome-level GRADE certainty.
6. For GRADE, document the starting rationale and judgments on risk of bias, inconsistency, indirectness, imprecision and publication bias. Record justified upgrades where applicable. Match language to magnitude and certainty using the reference. Do not assign a rating from a confidence interval alone.
7. Conduct a Devil's Advocate pass. Identify the strongest credible contrary result, missing population or alternative explanation. Compare its precision, directness and bias with the supporting evidence. Record whether the claim survives, narrows or is withdrawn. Propagate changes to the abstract, tables and conclusion.

### Heterogeneity ladder

Inspect estimate direction, magnitude and interval overlap first. Interpret $I^2$ as relative inconsistency with uncertainty, then $\tau^2$ as between-study variance on the analysis scale. Where justified, report a prediction interval for a true effect in a comparable setting and distinguish it from the confidence interval for the mean. Flag sparse evidence. Examine prespecified modifiers through interaction tests or adequately supported meta-regression. Label exploratory comparisons and avoid individual-level inference from study averages. Repeat analyses under plausible exclusions, alternative models and bias restrictions. Report what changes. Never infer homogeneity from low power.

## Empirical quantitative benchmarks

Among 272 articles, 61 mentioned random effects, 32 mentioned I-squared, 12 mentioned tau-squared, 10 mentioned prediction intervals and 61 mentioned sensitivity analysis. These lexical counts provide no threshold for pooling.

## Anti-patterns and failure modes

These illustrative Q1-Q2 revisions require verified substitutions for all bracketed fields.

| Bad | Good | Editorial rationale |
|---|---|---|
| "Most studies were significant, proving benefit." | "For [outcome], estimates ranged from [x] to [y] [scale]. We retained separate summaries because [definitions differed] [sources]." | Explain comparability and uncertainty. |
| "The intervention had no effect because the interval crossed the null." | "The interval included [meaningful benefit] and [meaningful harm] relative to [thresholds] [source]." | Use only thresholds actually spanned by the interval. |

## Companion CLI checks

From the repository root, substitute the manuscript path and run the available checks.

```sh
python scripts/check_evidence_alignment.py manuscript.md --corpus-check --json
```

If the repository scripts or required data are unavailable, perform the corresponding manual review and disclose the omitted diagnostic. Review flagged claims against their source passages. Identifier and marker checks cannot establish substantive support.

Consult [empirical patterns](references/empirical_patterns.md) for calibration and domain examples. Complete the [working template](templates/claim_evidence_matrix.md) for the requested task.
