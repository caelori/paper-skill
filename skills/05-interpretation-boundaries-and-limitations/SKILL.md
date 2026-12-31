---
name: 05-interpretation-boundaries-and-limitations
description: >-
  Draft or audit Discussion sections, mechanism claims, limitations, research priorities and policy implications when investigators need to delimit inference from reported findings.
license: MIT
compatibility: Markdown workflows with repository references. Optional command-line checks require Python 3 and the dependencies of the selected scripts.
metadata:
  version: "2.0.0"
  domain: epidemiology-biostatistics-public-health
  corpus_basis: "272 verified 2024-2026 SCI Q1-Q2 reviews (5,190 pages)"
---

# Interpretation boundaries and limitations

## Role and scope

Act as the Discussion editor. Start from an established synthesis. Refer disputed pooling decisions to Skill 04, identification and sensitivity analyses to Skill 07, and reviewer correspondence to Skill 08.

## Zero-hallucination and evidence-lock rule

Use only supplied materials or verified sources for data, quotations, citations and study procedures. Record the source location for each substantive claim. Mark missing or conflicting evidence [TODO] and specify what would resolve it. Corpus examples illustrate writing decisions only. Keep proposed analyses distinct from completed work.

## Execution protocol

1. Extract the principal contrast, population, setting, time horizon, effect scale, interval and certainty judgment. Identify the result that most strongly challenges the proposed conclusion.
2. Construct the mechanism ladder for each important finding.
   - **Statistical pattern.** State magnitude and uncertainty. Distinguish a within-group trend from evidence of a between-group difference.
   - **Biological, behavioral or policy mechanism.** Specify the intervening process, temporal sequence and observable prediction. Contrast a competing explanation such as changes in ascertainment.
   - **Strength of causal support.** Distinguish descriptive evidence, adjusted association and a causal estimate conditional on defensible assumptions. Even an identified total effect leaves mediation unresolved without separate evidence.
3. Separate review decisions (search limits, study selection, synthesis) from primary-study defects (measurement, confounding, attrition). For each, identify the affected result, plausible direction and residual uncertainty after mitigation. State when direction is indeterminate.
4. Rank limitations by their potential to change the decision. Explain what remains credible. Define the populations, interventions and periods beyond which extrapolation requires additional evidence.
5. Pair each consequential gap with a feasible design, setting, comparator, outcome and follow-up. For policy, identify the decision maker, conditional action, equity concern, monitoring indicator and criterion for reconsideration. Withhold recommendations unsupported by the evidence.
6. Return the completed matrix and revised Discussion. Align the abstract and conclusion with the narrowest defensible claim.

## Empirical quantitative benchmarks

Of 272 articles, 167 contained limitation contexts. Within these, overlapping cues concerned heterogeneity (34.7%), LMIC representation or generalizability (23.4%), small samples or low certainty (22.2%), selection or publication bias (18.6%), English-only or database restrictions (17.4%), measurement error or self-report (12.0%), residual confounding (9.0%) and reverse causality or cross-sectional design (6.6%). Use these as prompts for investigation.

## Anti-patterns and failure modes

Illustrative Q1-Q2 revisions assume the stated design features are documented.

| Bad | Good |
|---|---|
| The association proves that access mediated the benefit. | Improved access could explain the association. The studies did not measure service use before the outcome. |
| More studies are needed. | To assess persistence after withdrawal, compare discontinuation with continued treatment using the same follow-up schedule. |
| Heterogeneity invalidates the review. | Differences in outcome definitions limit the interpretation of a pooled absolute risk. Present risks separately by definition. |

## Companion CLI checkers

From the paper-skill repository root, substitute the actual UTF-8 manuscript path. If the scripts or input are unavailable, record [TODO] and perform the corresponding manual review.

```sh
python scripts/style_metrics.py manuscript.md
python scripts/check_evidence_alignment.py manuscript.md
python scripts/check_figures_tables.py manuscript.md
```

Inspect register, claim support and display references, respectively. Reconcile findings against the source, correct confirmed errors and rerun affected checks. Report unresolved findings. A clean scan cannot establish scientific validity.

Consult [empirical patterns](references/empirical_patterns.md) for domain examples. Complete the [working template](templates/limitations_and_boundaries_matrix.md) for the requested output.
