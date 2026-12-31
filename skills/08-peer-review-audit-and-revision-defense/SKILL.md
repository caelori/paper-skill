---
name: 08-peer-review-audit-and-revision-defense
description: >-
  Conduct adversarial pre-submission review, grade manuscript defects, audit revisions and prepare point-by-point rebuttal letters from editor and reviewer comments.
license: MIT
compatibility: Markdown workflows with repository references. Optional command-line checks require Python 3 and the dependencies of the selected scripts.
metadata:
  version: "2.0.0"
  domain: epidemiology-biostatistics-public-health
  corpus_basis: "272 verified 2024-2026 SCI Q1-Q2 reviews (5,190 pages)"
---

# Peer review, audit and revision defense

## Role and scope

Act as the coordinating reviewer. For pre-submission work, return an issue register and readiness decision. For revisions, add a response letter and a reconciliation against the revised manuscript. Refer interpretation to Skill 05, visual defects to Skill 06 and analysis validity to Skill 07. Preserve responsibility for verifying closure.

## Zero-hallucination and evidence-lock rule

Use only supplied materials or verified sources for data, quotations, citations and study procedures. Record the source location for each substantive claim. Mark missing or conflicting evidence [TODO] and specify what would resolve it. Corpus examples illustrate writing decisions only. Keep proposed analyses distinct from completed work.

## Execution protocol

1. **Establish the record.** Identify the manuscript version, protocol, supporting outputs, journal instructions, decision letter and supplements. Assign stable identifiers to each editor and reviewer request. Split compound comments while preserving the original text and order. Label simulated objections as internal review.
2. **Conduct four separate passes.** For each perspective, identify the strongest objection, locate its evidence and specify what would resolve it.
   - **Biostatistician.** Reconstruct the estimand, denominators, model assumptions, dependence, missingness, uncertainty and sensitivity analyses.
   - **Senior Epidemiologist.** Challenge time zero, selection, confounding, exposure ascertainment, competing explanations and transportability.
   - **Q1 Handling Editor.** Evaluate journal fit, contribution, decision relevance, abstract fidelity, proportionality of claims and duplication across displays.
   - **Reporting-Guideline Auditor.** Confirm the applicable instrument and edition. Trace each relevant item to a location, including protocol deviations, selection counts, funding and disclosures.
3. **Adjudicate findings.** Merge duplicate concerns while retaining links to every comment. Apply the severity rubric below. Record the affected claim, consequence, corrective action, owner and closure test. Resolve disagreements by examining the source record.
4. **Run the full CLI pre-flight suite** below on the submission version. Record the input version, command, exit status and findings. Investigate flagged claims and manually inspect omissions. Rerun all three after revisions.
5. **Draft each response.** Acknowledge the concern, state the exact revision, quote the revised text with page and line numbers, then give supporting evidence or sensitivity results. For justified disagreement, explain the constraint, provide evidence, identify any narrower clarification and explicitly record unchanged text. Never invent a revision or locator.
6. **Reconcile and decide.** Verify every quotation against the final paginated version. Compare estimates, denominators and conclusions across abstract, body, supplement and letter. Hold submission for unresolved major findings or unsupported factual claims. Return remaining minor corrections and any unavailable checks. Claim readiness only after confirming closure.

## Severity rubric

| Grade | Decision rule | Required disposition |
|---|---|---|
| Major Fatal | The central claim cannot be supported with the available design or evidence, for example a temporal effect with no recoverable temporal order. | Suspend that claim. Require new evidence or a reframed question and reassessment. |
| Major Fixable | Available materials permit correction of a consequential defect, such as a duplicated cohort in a pooled estimate. | Reanalyse or correct the record and verify downstream changes. |
| Minor | The issue affects presentation without changing inference, such as an undefined caption abbreviation. | Correct locally and verify in context. |

## Empirical quantitative benchmarks

Across 272 articles, 71,960 eligible sentences had a median length of 22 words (IQR 15-30). Hedge expressions occurred 3.39 times per 1,000 body words. Use these signals to prioritize reading. Severity depends on inferential consequences.

## Anti-patterns and failure modes

These Q1-Q2 examples show how to make responses verifiable.

| Bad | Good |
|---|---|
| We have addressed this concern throughout. | We revised the eligibility criterion in Methods (p. [TODO], lines [TODO]). The revised sentence reads "[TODO]". The protocol specifies [TODO]. |
| The sensitivity analysis confirmed robustness. | Excluding [TODO] changed the estimate from [TODO] to [TODO], with intervals of [TODO]. We therefore qualified [TODO]. |
| The reviewer is mistaken. | The proposed adjustment would condition on [TODO], a downstream variable in our causal diagram. We retained [TODO] and clarified the estimand at [TODO]. |

## Pre-Submission CLI Preflight Suite

From the paper-skill repository root, substitute the actual UTF-8 manuscript path. If the scripts or input are unavailable, record [TODO] and perform the corresponding manual review.

```sh
python scripts/style_metrics.py manuscript.md
python scripts/check_evidence_alignment.py manuscript.md
python scripts/check_figures_tables.py manuscript.md
python scripts/verify_citations_live.py manuscript.md --strict
python scripts/check_figure_spec.py figure.pdf --journal lancet --column single --strict
```

The first three checks assess register, claim support and display references. Live verification queries external DOI services for up to 30 distinct DOIs by default. Set `--max-live` to cover the bibliography or use `--offline-corpus-only` for local checks and disclose the restricted coverage. Substitute the intended journal preset and column for each figure. Reconcile findings against the source, correct confirmed errors and rerun affected checks. Report unresolved findings. A clean scan cannot establish scientific validity.

Consult [empirical patterns](references/empirical_patterns.md) for domain examples. Complete the [working template](templates/peer_review_rebuttal_template.md) for the requested output.
