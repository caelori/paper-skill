# Epidemiological Methods and Study Design

Ask who enters the denominator and when that denominator changes. In EPB-037, survival changes the composition of the groups being compared. In EPB-042, register expansion changes which cases become visible. In EPB-050, weighting changes whose effect receives emphasis. These are distinct mechanisms with a common implication for writing. Define the comparison before interpreting its magnitude.

## Corpus and evidence base

| Records | Papers | Median body words | Quartiles | Publication years |
|---|---:|---:|---|---|
| Full and primary corpus | 38 | 6,723.0 | Q1 (36), Q2 (2) | 2024 (20), 2025 (13), 2026 (5) |

Eight primary papers were selected for close reading across journals and article types. No records were flagged as probable supplements.

**Primary journals.** Statistical Methods in Medical Research (6), BMC Medical Research Methodology (5), American Journal of Epidemiology (3), Emerging Infectious Diseases (2), The Lancet Digital Health (2).

**Detected article types.** narrative or commission review (17), systematic review meta analysis (10), methodological tutorial or framework (8), scoping review (2), network meta analysis (1).

**Reporting and appraisal terms.** PRISMA (10), NOS (2), ROBINS-I (1), TRIPOD (1), CONSORT (1), STARD (1).

**Method terms.** random-effects (8), Bayesian (8), sensitivity analysis (7), survival / Cox / competing risks (6), g-computation / g-formula (5), I-squared / I2 (3).

**Section shares in primary papers.** intro 8.10% (n = 31), methods 12.49% (n = 16), results 29.41% (n = 15), discussion 13.56% (n = 24).

Counts describe digest classifications and textual mentions. They do not establish study design, guideline compliance or implementation. Section percentages are medians conditional on heading detection and do not sum to a prescribed allocation.

The following sentence frames are adaptations. The numbered references identify the close readings in the final table.

## 1. Question and gap

EPB-042 enlarges the clinical setting under review. EPB-054 instead asks whether two previously described trends can be linked. The distinction determines whether eligibility must change by care setting or by measurements available over time.

Open with the decision that depends on a measurement, such as case ascertainment for surveillance. Show how a familiar comparison changes when its denominator evolves during follow-up. Specify the missing link between two existing evidence streams before claiming novelty. Explain why a variable treated as ancillary can still introduce consequential misclassification.

> For [purpose], the register must capture [case definition] during [period].

**Editorial check.** Avoid equating registry size with complete coverage.

**Evidence.** EPB-042 ? EPB-054 ? EPB-066 ? EPB-037

## 2. Section and paragraph structure

The natural paragraph unit in EPB-049 is an interval between encounters. In EPB-050 it is a choice of weighting unit. Each paragraph can begin with that choice, describe its implementation and end with the inference it permits.

Structure a design paper around the order of decisions from population definition to measurement to analysis. For clustered data, define the unit receiving weight before comparing estimators. In longitudinal qualitative work, describe how earlier interviews inform subsequent data collection. Organise validation results by reference source so readers can reconstruct each denominator.

> We distinguished [unit]-average and [unit]-average effects before specifying weights.

**Editorial check.** Avoid burying sampling units in variance formulas.

**Evidence.** EPB-050 ? EPB-049 ? EPB-042

## 3. Language and register

The phrase defining a hazard in EPB-037 identifies who remains under observation. The measurement examples in EPB-066 identify what respondents were actually asked. Both supply information that a variable label alone loses.

Define a rate with its time origin and eligible risk set in the same sentence. Use ascertainment verbs for register entries and reserve disease onset for justified clinical dates. Name the exact attribute elicited by an item and explain why the response options matter. Qualify comparisons by the population represented and the diagnostic rule applied.

> At [time], the hazard describes events among those still [at risk].

**Editorial check.** Avoid switching between incidence and prevalence as synonyms.

**Evidence.** EPB-037 ? EPB-066 ? EPB-054

## 4. Argument and evidence

The partition in EPB-054 reconciles exactly because papers reporting both outcomes form their own category. EPB-042 uses the same accounting principle for sources of validation evidence.

Partition trend evidence into prevalence, incidence and studies measuring both. Interpret validation metrics according to the intended use of the coding algorithm. Compare estimator efficiency only after establishing the population each weighting scheme represents. Use simulations with a known target to test whether standard errors support nominal coverage.

> Of [n] cohorts, [a] measured prevalence alone, [b] incidence alone and [c] both.

**Editorial check.** Avoid counting dual-outcome cohorts twice in the study total.

**Evidence.** EPB-054 ? EPB-042 ? EPB-050 ? EPB-067

## 5. Interpretation and limitations

A register can capture more cases as it expands (EPB-042), while a platform can lose visible content as users link elsewhere (EPB-055). Either process can change a measured trend without a corresponding population change.

Trace a temporal artefact from a change in data capture to a specific apparent trend. Distinguish balance at allocation from comparability conditional on subsequent survival. Bound platform observations by the channels and periods actually sampled. When an assumption cannot be assessed internally, identify the validation sample required.

> Expansion of [source] during [period] could increase recorded [events] without a corresponding change in [underlying rate].

**Editorial check.** Avoid assuming baseline randomisation guarantees later risk-set balance.

**Evidence.** EPB-042 ? EPB-037 ? EPB-055

## 6. Figures and tables

The four-cluster display in EPB-050 establishes the units before estimation. The stratified table in EPB-037 lets readers reconstruct how marginal comparisons change as the risk set evolves.

Diagram clusters by period with separate labels for allocation and measurement. Use a small numerical table to expose the strata underlying a marginal hazard comparison. Pair each measurement recommendation with its rationale in adjacent cells. For trend summaries, identify the outcome and the eligible cohort design in the caption.

> Each cell gives [number observed] in cluster [j] during period [t].

**Editorial check.** Avoid using a participant timeline that conceals group assignment.

**Evidence.** EPB-050 ? EPB-037 ? EPB-066 ? EPB-054

## 7. Methodological safeguards

EPB-067 preserves observed relationships during a blinded simulation. EPB-049 permits revision of interview prompts between encounters. Reproducibility requires stating exactly what remained fixed and what the investigator was allowed to change.

State whether people or clusters contribute equally and how varying cluster size affects that choice. Specify which observed features a simulation preserves, which are regenerated and which remain concealed. Align the reference standard with the error rate the study can estimate. For repeated qualitative observations, define the unit of change and how accounts are ordered across waves.

> We assigned equal weight to [units], so [population] defines the average effect.

**Editorial check.** Avoid choosing weights solely by their standard errors.

**Evidence.** EPB-050 ? EPB-067 ? EPB-049 ? EPB-042

## Verified exemplars

| Corpus ID | Journal and year | Observation | DOI |
|---|---|---|---|
| EPB-037 | *International Journal of Epidemiology* (2026) | Dependence between treatment and frailty among survivors makes the risk set central to interpretation. | [10.1093/ije/dyag228](https://doi.org/10.1093/ije/dyag228) |
| EPB-042 | *European Journal of Epidemiology* (2025) | The review extends an inpatient validation question to diagnoses recorded in outpatient care. | [10.1007/s10654-025-01221-0](https://doi.org/10.1007/s10654-025-01221-0) |
| EPB-049 | *BMC Medical Research Methodology* (2025) | The interval between interviews becomes an opportunity to revise the guide in light of emerging material. | [10.1186/s12874-025-02736-6](https://doi.org/10.1186/s12874-025-02736-6) |
| EPB-050 | *Biometrical Journal* (2025) | The potential-outcomes section establishes the targets before the analysis of competing estimators. | [10.1002/bimj.70052](https://doi.org/10.1002/bimj.70052) |
| EPB-054 | *The Lancet Public Health* (2024) | The stated gap concerns connecting changes in risk factor prevalence to dementia rates. | [10.1016/s2468-2667(24)00120-8](https://doi.org/10.1016/s2468-2667(24)00120-8) |
| EPB-055 | *Journal of Medical Internet Research* (2024) | Links to external channels illustrate how moderation can shift the location of observable misinformation. | [10.2196/38786](https://doi.org/10.2196/38786) |
| EPB-066 | *American Journal of Epidemiology* (2024) | The primer identifies measurement problems even in studies where gender and sex are peripheral. | [10.1093/aje/kwae144](https://doi.org/10.1093/aje/kwae144) |
| EPB-067 | *Epidemiology* (2024) | Known simulation truth permits direct assessment of bias and interval coverage. | [10.1097/ede.0000000000001773](https://doi.org/10.1097/ede.0000000000001773) |

The companion dossier provides the full set of sentence frames, editorial cautions, paper-specific reading prompts and source locations.
