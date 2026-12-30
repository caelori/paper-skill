# Biostatistical and epidemiological rigor | Empirical patterns

The quantitative source is `distillation/corpus_quantitative_metrics.json`. All 258 indexed files contribute, including 15 probable supplements. Detection frequencies describe this collection and impose no editorial thresholds.

## Methodological signals

The entries below count files with body mentions, including captions and tables. Overlapping labels and rare mentions preclude estimates of adherence.

| Topic | Files of 258 | Audit implication |
|---|---|---|
| Propensity score / IPTW / target trial | 19 / 6 / 6 | Check which population the weights represent. |
| DAG / negative control | 27 / 5 | Reconstruct paths and control assumptions. |
| G-computation / TMLE | 21 / 10 | Identify the intervention and nuisance models. |
| Multiple imputation / survival, Cox or competing risks | 13 / 19 | Separate missing measurements from incomplete follow-up. |
| Random-effects / meta-regression / prediction interval | 52 / 30 / 8 | Determine whether pooling has a meaningful target. |
| PRISMA / PRISMA-NMA / PRISMA-ScR | 79 / 1 / 19 | Verify the review design and extension. |
| MOOSE / STROBE / SWiM / GRADE | 2 / 3 / 1 / 11 | Separate reporting from certainty assessment. |
| TRIPOD / PROBAST | 4 / 1 | The TRIPOD count does not distinguish TRIPOD+AI. |

## Technical decision guide

The following checks operationalize the methodological questions raised by the dossiers. They are conditional recommendations, independent of method frequency.

### Causal contrasts and longitudinal data

Write the target as a contrast of outcomes under two well-defined strategies in a specified population at a common horizon. For a risk difference, subtract the comparator risk from the intervention risk and report percentage points. State whether each person or cluster receives equal weight. Distinguish the assumptions needed to translate an ideal trial into a feasible target trial from those needed to emulate that trial with records.

For each time point, order treatment, covariates, censoring and outcome observations. Conditioning on a common effect of treatment and frailty can induce an association between them. If an intermediate variable predicts later treatment and outcome and responds to earlier treatment, simple adjustment can block part of the total effect. Evaluate sequential exchangeability and support within treatment histories.

| Approach | What to reconstruct | Failure signal and response |
|---|---|---|
| Inverse probability of treatment weighting (IPTW) | Define target population, treatment probabilities, numerator and denominator of stabilized weights. For longitudinal regimens accumulate conditional probabilities over visits and account for informative censoring where justified. | Inspect overlap, weight tails, effective sample size and weighted balance at relevant times. Report truncation sensitivity. Structural nonpositivity may require a narrower target. |
| Parametric g-computation | Model outcomes and, where needed, time-varying covariate transitions. Simulate each strategy and average over the target distribution. | Compare simulated natural-course quantities with observations. Examine extrapolation and alternative model forms. Propagate uncertainty through the entire procedure. |
| Targeted maximum likelihood estimation (TMLE) | Identify the target parameter, initial outcome regression, treatment and censoring models, targeting update and variance estimator. Document cross-fitting when used. | Check extreme probabilities, fold independence and influence diagnostics. Double robustness under appropriate nuisance-model conditions cannot repair unmeasured confounding. |
| Negative controls | Specify an exposure without a causal path to the outcome or an outcome unaffected by exposure, with relevant shared bias pathways. | Interpret an unexpected association against alternative pathways and precision. A null result cannot establish exchangeability. |
| Proximal causal inference | Distinguish treatment-inducing and outcome-inducing proxies. State conditional independence assumptions, the bridge equation, existence and relevant completeness conditions. | Examine weak proxy information and sensitivity to bridge specification. If identification lacks justification, withhold a point-identification claim. |

### Missingness, measurement and survival

- **Multiple imputation.** Tabulate missingness by variable, time and group. Justify the assumed mechanism. Include outcomes, analysis variables and informative auxiliary measures while preserving interactions, nonlinearities and clustering. Document the number of imputations, convergence and Monte Carlo error. Combine estimates and within- and between-imputation variance using Rubin's rules where applicable. Examine departures from missing at random using justified shifts or tipping points.
- **Measurement error.** Define the latent quantity, proxy, reference assessment and validation sample. Examine differential error by outcome or exposure. Justify regression calibration or quantitative bias analysis and propagate validation uncertainty. Avoid assuming attenuation.
- **Survival and competing risks.** Record entry, delayed entry, time scale, censoring and risk sets. Check proportional hazards and consider time-specific contrasts or restricted mean survival time when appropriate. For absolute event probability with competing events, examine cumulative incidence using Aalen-Johansen estimation where appropriate. Distinguish cause-specific hazards from Fine-Gray subdistribution hazards. Treating competing deaths as ordinary censoring in one minus Kaplan-Meier can overestimate observed-world risk.

### Clinical prediction and artificial intelligence

1. Define intended users, prediction time, horizon, outcome ascertainment and candidate predictor parameters, including nonlinear terms. Justify development size using outcome frequency, anticipated performance, shrinkage and precision. Justify validation size separately using precision for calibration and discrimination.
2. Keep records from each participant together. Perform imputation, scaling, feature selection and tuning inside resampling. Reserve independent temporal or geographic data for evaluation of the locked model. Report site differences and any recalibration separately.
3. Report discrimination, calibration plot, calibration intercept and slope, overall error and uncertainty at the relevant horizon. Examine subgroup precision. If clinical utility is claimed, compare net benefit against relevant strategies across justified thresholds. Verify model version, preprocessing and reproducibility.
4. Map TRIPOD+AI reporting items separately from PROBAST judgments concerning participants, predictors, outcome and analysis. Record any instrument adaptation.

### Evidence synthesis

Align population, outcome definition, follow-up and effect scale before pooling. Identify repeated cohorts and shared comparators. For random effects, state the variance estimator, interval method, between-study variance and rationale for any prediction interval. Examine clinical variation even when statistical heterogeneity appears small. In a network, assess connectivity and clinical transitivity before interpreting inconsistency diagnostics. If pooling is indefensible, present outcome-specific estimates and uncertainty with a transparent grouping rule. Avoid counting significant results as votes.

Use design-appropriate risk-of-bias tools, such as RoB 2 for randomized trials and ROBINS-I for nonrandomized intervention studies. Explain outcome-level GRADE judgments concerning risk of bias, inconsistency, indirectness, imprecision and publication bias. Document any changes to initial certainty.

Across domains, the recurring problem is a change in the unit of inference. External borrowing changes the source population, cluster weighting changes whose outcomes dominate, and repeated trials in umbrella reviews can give one cohort disproportionate influence.

## Evidence across seven domains

Each entry reproduces a verified dossier observation followed by an editorial application. The observations summarize papers and should not be quoted as article text.

### Domain 01 | Causal Inference and Biostatistics

[EPB-022 | Biometrics, 2024 | DOI: 10.1093/biomtc/ujae095]

Figure 3 compares control outcome means by source within bins of estimated study propensity. Compare conditional outcomes by source before defending external borrowing and state which restrictions remain untestable.

### Domain 02 | Epidemiological Methods and Study Design

[EPB-050 | Biometrical Journal, 2025 | DOI: 10.1002/bimj.70052]

Separate cluster-average and individual-average effects clarify the population implicit in weighting. Write the averaging unit beside the estimand before selecting weights.

### Domain 03 | Evidence Synthesis, Meta-Analysis and Reporting

[EPB-102 | BMC Medicine, 2024 | DOI: 10.1186/s12916-024-03260-y]

The authors document adaptations for scoping reviews and qualitative syntheses in an appendix. Require a record of modified items and reasons before comparing appraisal judgments.

### Domain 04 | Infectious Disease and Pandemic Epidemiology

[EPB-147 | Emerging Infectious Diseases, 2024 | DOI: 10.3201/eid3009.240150]

The synthesis reports attack rates of 0–6.25% separately from an effective reproduction estimate of 0.063. Keep the susceptible-contact denominator distinct from the number of secondary cases per index case.

### Domain 05 | Chronic Disease, NCD and Clinical Epidemiology

[EPB-184 | Trials, 2024 | DOI: 10.1186/s13063-024-08100-1]

Extraction covers period counts and lengths, crossovers, washout and blinding. Use the extraction fields to assess whether carryover could compromise within-person comparisons.

### Domain 06 | Environmental, Social and Occupational Health

[EPB-201 | International Journal of Epidemiology, 2024 | DOI: 10.1093/ije/dyae020]

The tutorial addresses lagged time-varying confounders and effect modification in conditional Poisson regression. Place the exposure lag and time-varying covariates on the same calendar before specifying adjustment.

### Domain 07 | Global Public Health, Policy, Systems and Digital Health

[EPB-253 | The Lancet Global Health, 2024 | DOI: 10.1016/s2214-109x(24)00118-9]

The authors adapt a five-step Arksey and O’Malley process and include government policies, strategies and plans. Record document eligibility and provenance separately from bibliographic search results.

### Domain 01 | Causal Inference and Biostatistics

[EPB-030 | Biometrika, 2024 | DOI: 10.1093/biomet/asae064]

The reference population strategy restricts the instrument?outcome association where exposure is degenerate. Distinguish missing observed measurements from counterfactual quantities inferred under identification assumptions.

### Domain 03 | Evidence Synthesis, Meta-Analysis and Reporting

[EPB-111 | npj Digital Medicine, 2024 | DOI: 10.1038/s41746-024-01172-y]

Corrected covered area assesses repeated randomised trials across included reviews. Use an overlap matrix to locate repeated trials before treating review summaries as independent.
