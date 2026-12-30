# Argumentation and evidence synthesis across seven domains

The primary estimates in distillation/corpus_quantitative_metrics.json cover 258 files across 52 journals, including 15 probable supplements. Inferred profiles include empirical and methodological articles. Treat frequencies as descriptive evidence and the proposed drafting procedures as editorial guidance.

## Methodological signals

| Term in methodology.all | Files with mentions | Interpretation to check |
|---|---:|---|
| Random-effects | 52 | Distribution of underlying effects |
| Fixed-effects | 19 | Target and weighting assumptions |
| I-squared | 29 | Relative inconsistency |
| Tau-squared | 9 | Variance scale |
| Prediction interval | 8 | Applicability to another setting |
| Meta-regression | 30 | Support for modifier analysis |
| Sensitivity analysis | 53 | Dependence on analytic choices |
| SWiM | 1 | Reporting of unpooled intervention effects |
| GRADE | 11 | Outcome-specific certainty |

Mentions can refer to previous work. The counts cannot demonstrate adherence. Across the dossiers, comparability depends on the target of simulation, the denominator of surveillance, the shape of an exposure response or the mechanism of service uptake. Check those features before interpreting statistical dispersion.

## Appraisal and certainty guide

Use the documented tool version and protocol. The counts below refer to lexical families and do not verify any particular version.

| Evidence | Appraisal instrument | Files mentioning family | Consequence to examine |
|---|---|---:|---|
| Randomised intervention result | RoB 2 | 10 | Deviations, missing outcomes and selective reporting for the intended effect |
| Nonrandomised intervention result | ROBINS-I | 8 | Confounding and selection relative to the target trial |
| Cohort or case-control study where specified | Newcastle-Ottawa Scale (NOS) | 11 | Selection, comparability and ascertainment. Preserve domain judgments |
| Diagnostic accuracy | QUADAS-2 | 3 | Patient spectrum, index test, reference standard, flow and timing |
| Prediction model | PROBAST | 1 | Participants, predictors, outcome and analysis, including overfitting |
| Systematic review of interventions | AMSTAR 2 | 6 for AMSTAR | Critical weaknesses and confidence in review methods |

For each outcome, compare the interval with an explicit decision threshold. Keep the direction and magnitude in the sentence. For a supported intervention effect, use "reduces [outcome]" at high certainty, "probably reduces" at moderate certainty, "may reduce" at low certainty, and "the evidence is very uncertain about the effect on [outcome]" at very low certainty. For associations, retain associational wording at every level. Use "little or no difference" only when the evidence supports a clinically small effect. If no formal assessment exists, state that explicitly and describe the limitations without assigning a grade.

## Verified examples and editorial applications

The observations below reproduce the excerpt_or_observation fields from the corresponding dimension in distillation/domains/01 through 07. They are dossier observations, not quotations from the original articles. Each application interprets the preceding observation.

### Causal inference | Primary example

[EPB-010 | Statistics in Medicine, 2025 | DOI: 10.1002/sim.70272]

> A ceiling of 0.5 percentage points on Monte Carlo standard error at 95% coverage motivates 2,000 replicates per setting.

Link simulation precision to the replication count. This supports computational precision within settings, leaving transportability open.

### Epidemiological design | Primary example

[EPB-054 | The Lancet Public Health, 2024 | DOI: 10.1016/s2468-2667(24)00120-8]

> The synthesis partitions 27 papers into 13 reporting prevalence change, ten incidence change and four both.

Preserve the joint category so that studies reporting both endpoints do not inflate the total.

### Evidence synthesis | Primary example

[EPB-094 | npj Digital Medicine, 2024 | DOI: 10.1038/s41746-024-01106-8]

> The diagnostic review specifies a bivariate random-effects model and additional subgroup analyses.

Keep paired diagnostic measures together and distinguish the primary model from subgroup exploration.

### Infectious disease | Primary example

[EPB-147 | Emerging Infectious Diseases, 2024 | DOI: 10.3201/eid3009.240150]

> More than 3,030 contacts were exposed, but only 180 were classified as susceptible.

Choose the denominator that matches susceptibility before interpreting a transmission proportion.

### Chronic disease | Primary example

[EPB-175 | International Journal of Behavioral Nutrition and Physical Activity, 2024 | DOI: 10.1186/s12966-024-01593-8]

> The atrial fibrillation curve was U-shaped despite a reported linear summary, and the assessment combined ROBINS-I with GRADE.

Inspect curvature before interpreting a constant increment. Separate the study appraisal from certainty in the summary.

### Environmental health | Primary example

[EPB-197 | Environmental Health Perspectives, 2025 | DOI: 10.1289/ehp15672]

> Three modelled products are compared for California in 2010 and 2018.

Hold geography fixed when comparing products and examine whether discrepancies change by event year.

### Public health systems | Primary example

[EPB-244 | npj Digital Medicine, 2024 | DOI: 10.1038/s41746-024-01177-7]

> Narrative synthesis identifies navigable interfaces, material support and education as distinct strategies.

Group strategies by the barrier addressed. A taxonomy alone cannot rank effectiveness.

### Evidence synthesis | Additional example

[EPB-100 | American Journal of Epidemiology, 2024 | DOI: 10.1093/aje/kwae232]

> The primer directs descriptive synthesis to the outcome level when reporting prevents meta-analysis.

Decide whether to pool outcome by outcome. Failure for one endpoint need not preclude analysis of another.

### Environmental health | Additional example

[EPB-202 | Environmental Health, 2024 | DOI: 10.1186/s12940-024-01111-0]

> Eleven studies reported correlations, and the review separately considers effects on epidemiological estimates.

Keep agreement statistics separate from evidence about bias in fitted health associations.
