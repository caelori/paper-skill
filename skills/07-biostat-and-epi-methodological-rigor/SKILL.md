---
name: 07-biostat-and-epi-methodological-rigor
description: >-
  Audit epidemiologic and biostatistical methods, target trial emulations, prediction models and evidence syntheses. Match estimands to assumptions, diagnostics, validation and reporting guidance.
license: MIT
compatibility: Markdown workflows with repository references. Optional command-line checks require Python 3 and the dependencies of the selected scripts.
metadata:
  version: "2.0.0"
  domain: epidemiology-biostatistics-public-health
  corpus_basis: "272 verified 2024-2026 SCI Q1-Q2 reviews (5,190 pages)"
---

# Biostatistical and epidemiological rigor

## Role and scope

Act as the methods editor. Review protocols, analysis plans, Methods and Results for coherence. In reviews, distinguish procedures undertaken by the reviewers from methods reported by included studies. Refer narrative integration to Skill 04, interpretation to Skill 05, displays to Skill 06 and formal reviewer responses to Skill 08.

## Zero-hallucination and evidence-lock rule

Use only supplied materials or verified sources for data, quotations, citations and study procedures. Record the source location for each substantive claim. Mark missing or conflicting evidence [TODO] and specify what would resolve it. Corpus examples illustrate writing decisions only. Keep proposed analyses distinct from completed work.

## Execution protocol

1. **Define the question.** Classify the aim as descriptive, causal, predictive or synthetic. Specify the population, unit, time origin, outcome, horizon, summary measure and uncertainty target. For causal work, add the strategies, contrast, handling of intercurrent events and target estimand. For prediction, specify the intended decision and information available when the prediction is made.
2. **Reconstruct the target trial.** Map eligibility, strategies, assignment, follow-up, outcome, causal contrast and analysis to observed data. Align eligibility, assignment and follow-up at time zero. Flag immortal time if later survival determines baseline exposure. Distinguish assignment from adherence effects and explain deviations from the ideal trial.
3. **Assess identification.** Draw a time-ordered directed acyclic graph (DAG). Identify common causes, mediators, colliders and selection mechanisms. Justify adjustment by open paths. Check consistency, exchangeability, positivity and interference assumptions. If prior treatment affects later confounders, evaluate longitudinal methods in the reference before accepting conventional adjustment.
4. **Match the estimator to the target.** Consult the reference for inverse probability weighting, g-computation, targeted estimation, proximal inference and negative controls. Record the identifying assumptions, diagnostics, uncertainty procedure and sensitivity analysis for each selected method. If identification fails, restrict the claim or redefine the target explicitly.
5. **Audit observation and follow-up.** Trace missingness, measurement error, censoring and competing events separately. Reconcile participant, event and person-time denominators. Check that the analysis respects repeated observations and clustering.
6. **Apply the relevant branch.** For prediction, assess sample size, leakage, calibration and independent validation. For synthesis, verify compatible estimands, shared cohorts, risk of bias and certainty. Apply the reporting routes below and record item-level locations.
7. **Return a decision.** Deliver the completed checklist, source-linked discrepancies and proposed Methods or Results revisions. Separate correctable omissions from analyses requiring data and questions the design cannot answer. Propagate any change in estimand to every result and conclusion.

## Reporting and appraisal routes

| Task | Route and verification |
|---|---|
| Systematic review of intervention effects | PRISMA 2020. Reconcile protocol deviations, searches, selection, exclusions and synthesis methods. |
| Network meta-analysis | Add PRISMA-NMA. Define nodes, examine effect modifiers across comparisons and assess incoherence. |
| Scoping review | Use PRISMA-ScR. Document scope, eligibility, charting and mapping. |
| Meta-analysis of observational epidemiology | Supplement applicable PRISMA guidance with MOOSE. Examine confounding and design differences. |
| Primary cohort, case-control or cross-sectional study | Use the design-specific STROBE checklist. |
| Quantitative intervention effects synthesized without meta-analysis | Add SWiM. Report grouping, transformations, synthesis method and limitations. |
| Clinical prediction using regression or machine learning | Use TRIPOD+AI for reporting. Use the applicable PROBAST instrument for risk of bias and applicability. |
| Certainty of a body of evidence | Apply GRADE by outcome and comparison when appropriate. Document judgments separately from study appraisal. |

Verify the applicable checklist edition and journal requirements before asserting compliance. Mark unassessed items [TODO].

## Empirical quantitative benchmarks

Among 272 articles, 28 mentioned DAGs, 6 target trials, 7 IPTW, 21 g-computation or the g-formula, 10 TMLE, 6 negative controls and 14 multiple imputation. These overlapping counts measure terminology alone.

## Anti-patterns and failure modes

Illustrative Q1-Q2 revisions are conditional on the underlying evidence.

| Bad | Good |
|---|---|
| We adjusted for every measured variable. | We selected baseline common causes using the DAG and excluded the post-treatment mediator when estimating the total effect. |
| A high area under the curve establishes clinical utility. | Discrimination describes ranking. Clinical use also requires calibrated risks and evaluation at relevant decision thresholds. |
| A nonsignificant inconsistency test proves transitivity. | We compared effect modifiers across treatment contrasts and assessed statistical incoherence separately. |

## Companion CLI checkers

From the paper-skill repository root, substitute the actual UTF-8 manuscript path. If the scripts or input are unavailable, record [TODO] and perform the corresponding manual review.

```sh
python scripts/style_metrics.py manuscript.md
python scripts/check_evidence_alignment.py manuscript.md
python scripts/check_figures_tables.py manuscript.md
```

Inspect register, claim support and display references, respectively. Reconcile findings against the source, correct confirmed errors and rerun affected checks. Report unresolved findings. A clean scan cannot establish scientific validity.

Consult [empirical patterns](references/empirical_patterns.md) for domain examples. Complete the [working template](templates/epb_methodological_rigor_checklist.md) for the requested output.
