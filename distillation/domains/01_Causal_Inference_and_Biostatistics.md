# Causal Inference and Biostatistics

An intervention history, an identifying argument and an estimator answer different questions. The breastfeeding example in EPB-001 makes the first distinction concrete. The external controls in EPB-022 show what must be justified before additional observations can improve precision. Only eight of 35 records have a detected methods section, so the sequence of inferential decisions is a more useful drafting guide than a fixed section length.

## Corpus and evidence base

| Records | Papers | Median body words | Quartiles | Publication years |
|---|---:|---:|---|---|
| Full and primary corpus | 35 | 8,249 | Q1 (32), Q2 (3) | 2024 (19), 2025 (12), 2026 (4) |

Eight primary papers were selected for close reading across journals and article types. No records were flagged as probable supplements.

**Primary journals.** Statistics in Medicine (9), Statistical Methods in Medical Research (6), American Journal of Epidemiology (6), Biometrical Journal (3), Biostatistics (2).

**Detected article types.** methodological tutorial or framework (34), scoping review (1).

**Reporting and appraisal terms.** PRISMA (3), CONSORT (1), PRISMA-ScR (1).

**Method terms.** DAG (20), Bayesian (15), g-computation / g-formula (14), sensitivity analysis (13), propensity score (12), instrumental variable / Mendelian randomization (11).

**Section shares in primary papers.** intro 9.84% (n = 31), methods 30.27% (n = 8), results 7.09% (n = 8), discussion 10.17% (n = 22).

Counts describe digest classifications and textual mentions. They do not establish study design, guideline compliance or implementation. Section percentages are medians conditional on heading detection and do not sum to a prescribed allocation.

The following sentence frames are adaptations. The numbered references identify the close readings in the final table.

## 1. Question and gap

The gap can concern the definition of adherence (EPB-001), the combination of two procedures (EPB-012) or the strength of an identifying restriction (EPB-030). A useful final introductory sentence names which of these problems remains open.

Begin with the intervention a decision maker would choose, including duration and adherence, before adapting it to recorded exposure. Locate uncertainty at a specific step in the transition from counterfactual quantity to observed data. Introduce a new estimator through a failure of an existing workflow under a named data structure. Distinguish the ability to detect confounding from the stronger conditions needed to remove it.

> Under sustained [strategy], what would [outcome] be by [time] in [population]?

**Editorial check.** Avoid starting with an algorithm and inferring its causal question retrospectively.

**Evidence.** EPB-001 ? EPB-012 ? EPB-030

## 2. Section and paragraph structure

EPB-022 moves from parameter to identification to estimation. EPB-005 inserts a representation step because the reader must first recognise the same child across rows. A tutorial needs this additional paragraph whenever reshaping changes how dependence is modelled.

Anchor notation in one recurring data example and retain its time indices through estimation. Give the target parameter, identification argument and estimator separate textual locations. Place data layout before implementation when the same longitudinal record admits multiple representations. Close a derivation by translating the resulting functional into operations on observed records.

> For participant [i] at visit [t], let [L] denote information available before [A].

**Editorial check.** Avoid embedding identification conditions in software instructions.

**Evidence.** EPB-022 ? EPB-005 ? EPB-001

## 3. Language and register

The definition in EPB-005 can be stated categorically because it specifies a mathematical relation. The comparison in EPB-010 requires a qualifier because stability was observed across particular simulated settings.

Reserve identification verbs for claims supported by assumptions and estimation verbs for sample operations. Define a technical adjective by a mathematical condition before using it as advice. Qualify comparative claims by the performance measure and scenario. Signal a change in assumptions explicitly when moving between alternative causal graphs.

> Here, [compatibility] means that [models] arise from [joint specification].

**Editorial check.** Avoid describing simulation results as proofs.

**Evidence.** EPB-005 ? EPB-010 ? EPB-033

## 4. Argument and evidence

EPB-010 fixes simulation precision before comparing methods. EPB-012 explains why fitting a model at each visit costs precision. Together they distinguish uncertainty in a simulation summary from uncertainty in an estimated treatment effect.

Build a comparison across data mechanisms, sample sizes and estimators while holding the estimand fixed. Report point estimation and uncertainty calibration separately, including empirical coverage. Justify simulation replication counts by precision for a specified diagnostic. Explain differences in interval width through differences in model restrictions before ranking estimators.

> We chose [replications] to bound Monte Carlo error for [coverage target] by [tolerance].

**Editorial check.** Avoid ranking methods by point bias alone.

**Evidence.** EPB-010 ? EPB-012 ? EPB-022

## 5. Interpretation and limitations

In EPB-022 a small sample weakens a diagnostic. In EPB-033 an additional causal arrow defeats recovery. The first limitation calls for better evidence about a restriction, the second for a revised identification argument.

Name the weakest identifying restriction and the precise comparison it licenses. Separate empirical support for a restriction from the power of the diagnostic to detect its failure. Use a plausible alternative graph to show which conclusion would change. Identify when alignment with available data changes the intervention itself and requires a further inferential step.

> Comparison across [sources] requires [condition] within [covariate strata].

**Editorial check.** Avoid treating a null diagnostic as proof of exchangeability.

**Evidence.** EPB-022 ? EPB-033 ? EPB-001

## 6. Figures and tables

EPB-024 makes the line style part of the inferential argument. EPB-010 gives its graph a second purpose as a description of simulated data. A caption should tell readers which of these tasks the diagram performs.

Use a trial schematic to associate each transition with a distinct inferential task. Encode deterministic relations with a legend that distinguishes node type from edge type. Align the graph for a case study with the simulation mechanism and identify deliberate departures. For data-layout panels, preserve participant and visit identifiers so readers can trace one record.

> Figure [n] locates [assumption] at the transition from [trial] to [data].

**Editorial check.** Avoid drawing an unlabelled arrow between conceptual stages.

**Evidence.** EPB-001 ? EPB-024 ? EPB-010 ? EPB-005

## 7. Methodological safeguards

The reference group does different work in EPB-022 and EPB-030. External controls contribute outcome information in the former, whereas a population with degenerate exposure informs a bias restriction in the latter.

Specify the source population for every conditional expectation used in external borrowing. State what replaces a failed instrumental variable restriction and which reference group supplies information. Distinguish unobserved factual measurements from counterfactual outcomes when both are simulated. Evaluate nuisance fitting and interval estimation jointly, documenting whether training and evaluation records overlap.

> For controls at [covariate level], we compared [outcome mean] across [sources].

**Editorial check.** Avoid borrowing controls solely because eligibility criteria coincide.

**Evidence.** EPB-022 ? EPB-030 ? EPB-012 ? EPB-010

## Verified exemplars

| Corpus ID | Journal and year | Observation | DOI |
|---|---|---|---|
| EPB-001 | *Epidemiology* (2026) | Daily indicators over six months turn adherence to a breastfeeding recommendation into an explicit intervention history. | [10.1097/ede.0000000000001933](https://doi.org/10.1097/ede.0000000000001933) |
| EPB-005 | *Statistics in Medicine* (2025) | The childhood cohort supplies the records for a comparison of long and wide layouts before implementation. | [10.1002/sim.10274](https://doi.org/10.1002/sim.10274) |
| EPB-010 | *Statistics in Medicine* (2025) | The abstract qualifies similarity in average causal effect estimation with a separate stability judgment about TMLE. | [10.1002/sim.70272](https://doi.org/10.1002/sim.70272) |
| EPB-012 | *Statistical Methods in Medical Research* (2025) | The opening isolates an unresolved interface between longitudinal imputation and the G-formula. | [10.1177/09622802251316971](https://doi.org/10.1177/09622802251316971) |
| EPB-022 | *Biometrics* (2024) | The setting contains a target-parameter subsection before causal identification and estimation by model family. | [10.1093/biomtc/ujae095](https://doi.org/10.1093/biomtc/ujae095) |
| EPB-024 | *American Journal of Epidemiology* (2024) | Double outlines mark determined children and double lines mark deterministic arcs. | [10.1093/aje/kwae153](https://doi.org/10.1093/aje/kwae153) |
| EPB-030 | *Biometrika* (2024) | The authors distinguish assumptions for detecting bias from those required to identify an effect. | [10.1093/biomet/asae064](https://doi.org/10.1093/biomet/asae064) |
| EPB-033 | *Biostatistics* (2024) | The conditional statement about viral load and missed visits marks precisely when recovery fails. | [10.1093/biostatistics/kxae044](https://doi.org/10.1093/biostatistics/kxae044) |

The companion dossier provides the full set of sentence frames, editorial cautions, paper-specific reading prompts and source locations.
