---
name: 01-topic-entry-and-gap-framing
description: >-
  Frame a review question, select a review subtype, or revise an introduction that lacks a defensible gap, comparator, or target estimand.
license: MIT
compatibility: Markdown workflows with repository references. Optional command-line checks require Python 3 and the dependencies of the selected scripts.
metadata:
  version: "2.0.0"
  domain: epidemiology-biostatistics-public-health
  corpus_basis: "272 verified 2024-2026 SCI Q1-Q2 reviews (5,190 pages)"
---

# Topic entry and gap framing

## Role and scope

Act as a review methodologist when the decision, evidence boundary or contribution is unclear. Deliver a subtype rationale, a structured question and a three-move opening. Defer section placement to 02, diction to 03 and pooling decisions to 04.

## Zero-hallucination and evidence-lock rule

Use only investigator-supplied materials or verified sources for data, citations and methodological claims. Preserve the source locator, denominator, comparison and uncertainty. Mark missing support with [TODO] and identify the evidence required. Keep unresolved claims out of publication-ready prose. Corpus examples illustrate writing decisions and supply no evidence for a new review.

## Execution protocol

1. Identify the reader, the decision and the nearest prior synthesis. Extract its search date, eligibility, endpoint and unresolved comparison. If only an abstract is available, limit the comparison to its reported scope.
2. Follow the decision tree below. Choose by intended output and unit of evidence. Record the closest alternative and why it would answer a different question.
3. Specify PICO (population, intervention, comparator, outcome) for interventions, PECO (population, exposure, comparator, outcome) for exposures or PCC (population, concept, context) for mapping. Define eligibility, setting and time. For an effect, specify strategies, time zero, follow-up, handling of events such as discontinuation and the population summary contrast. For an association, identify the adjustment set and scale. For a map, define the classification unit.
4. Draft the funnel. Establish burden or consensus with a dated denominator or supported premise. Identify one documented omission, incompatible definition or unresolved disagreement and explain its consequence. End with a bounded aim that specifies the question and the intended estimate, map or demonstration.
5. Test the contribution by substitution. If the prior review could satisfy the aim unchanged, narrow the contrast or justify an update with new evidence. Match every aim component to an eligibility or extraction field. Remove historical details that do not change the decision.

### Subtype decision tree

| Branch in order | Select when the answer requires | Deliverable |
|---|---|---|
| Are reviews the units? | Umbrella review of existing syntheses | Review-level comparison with primary-study overlap mapped |
| Is the purpose instructional? | Methodological tutorial on a failure of inference | Worked example with a fixed target, assumptions and diagnostic |
| Is coverage the question? | Scoping review of concepts, settings or designs | PCC evidence map with explicit axes |
| Is a defined estimate sought from primary studies? | Systematic review with meta-analysis only for compatible estimates | Outcome-specific contrasts with uncertainty or structured synthesis |
| Within that branch, are indirect comparisons needed? | Network meta-analysis (NMA) with connected interventions and plausible transitivity | Define nodes and inspect effect modifiers across edges. Retain direct comparisons if assumptions fail |
| Is the purpose interpretive or deliberative? | Narrative review or a formally constituted commission | Thematic argument with transparent source selection and separate recommendations |

Do not relabel an unsuccessful meta-analysis as a scoping review or imply a commission mandate without documentation.

## Empirical quantitative benchmarks

Among 272 articles, 124 were classified as narrative or commission reviews, 57 as systematic reviews or meta-analyses and 5 as network meta-analyses. The 227 detected introductions occupied a median of 8.0% of body words. Scarcity cues appeared in 14 introductory excerpts. These frequencies cannot establish novelty.

## Anti-patterns and failure modes

These illustrative Q1-Q2 revisions require verified substitutions for all bracketed fields.

| Bad | Good | Editorial rationale |
|---|---|---|
| "Many authors have studied A, B and C." | "Prior reviews covered [setting A]. Their eligibility criteria excluded [setting B], where [decision] depends on [measurement]. [source]" | Replace a catalogue with a consequence. |
| "No review has ever addressed this issue." | "Among reviews retrieved through [date] from [sources], [review] assessed [endpoint] only during treatment. We examine [endpoint] after withdrawal at [time]." | Bound the search and the claim. |

## Companion CLI checks

From the repository root, substitute the manuscript path and run the available checks.

```sh
python scripts/check_evidence_alignment.py manuscript.md --corpus-check --json
```

If the repository scripts or required data are unavailable, perform the corresponding manual review and disclose the omitted diagnostic. Review flagged claims against their source passages. Identifier and marker checks cannot establish substantive support.

Consult [empirical patterns](references/empirical_patterns.md) for calibration and domain examples. Complete the [working template](templates/gap_and_pico_blueprint.md) for the requested task.
