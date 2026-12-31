# Architecture & Distillation Contract (`caelori/paper-skill` v2.0)

## 1. Mission & Design Philosophy
`paper-skill` is an **empirically grounded, 9-dimension academic review writing and scientific plotting Skill suite** distilled from **272 verified 2024–2026 pure main-article SCI Q1–Q2 review articles** (5,190 pages, 2,557,991 body words across 53 top journals in Epidemiology, Biostatistics, and Public Health; **0 probable supplementary-only files**).

Core architectural invariants:
1. **Zero Hallucination & Evidence Locking**: Every exemplar, benchmark, rule, and template MUST trace directly to verified `corpus_id` (`EPB-001`..`EPB-272`) + `DOI` in `distillation/distillation_index.jsonl`, `distillation/corpus_quantitative_metrics.json`, or `distillation/visual_design_metrics.json`. Missing empirical evidence must be marked `[TODO]`, never fabricated.
2. **Progressive Disclosure Modular Skills**: Root router `SKILL.md` dispatches to **9 orthogonal sub-skills** under `skills/01-*`..`skills/09-*`. Skill 06 owns visual planning, captions, and non-redundant prose synthesis; Skill 09 owns graphic engineering, journal geometry (mm), CVD-safe palettes, typography, Python/R code generation, and pre-export visual QA.
3. **Executable Diagnostics & Evals**: Every writing, citation, and visual rule is backed by deterministic CLI auditors (`style_metrics.py`, `check_evidence_alignment.py`, `check_figures_tables.py`, `check_figure_spec.py`, `verify_citations_live.py`, `verify_skills_repo.py`) and an 8-benchmark automated regression suite (`evals/eval_suite.py`).
4. **Quota-Resilient Multi-Model Execution**: Driven by `gpt-6.3-astra` (Codex) with an explicit 5-hour rolling quota monitor & wakeup state machine (`scripts/codex_quota_orchestrator.py`). When Codex 5h quota drops below threshold, pending tasks route to `deepseek-v4-pro`, tag provenance as `PENDING_STRICT_AUDIT`, require deterministic + hash-bound review, and losslessly hand back to `gpt-6.3-astra` upon quota reset.

## 2. Dataflow Pipeline

```text
272 Verified Pure Main-Article Q1-Q2 PDFs (e:\EPB paper\01_*..07_*, 0 supplements)
   │
   ├──► [scripts/pdf_to_md_batch.py — pymupdf4llm + academic post-processor]
   │      └─► 272 Structured Markdown Files (08_Markdown_Corpus/) + per_paper_structure.jsonl
   │             └─► [scripts/corpus_mining.py] -> corpus_quantitative_metrics.json & .md
   │
   ├──► [scripts/visual_design_mining.py — direct PyMuPDF vector/raster/font/CVD telemetry]
   │      └─► distillation/visual_design_metrics.json & .md
   │
   └──► [7-Domain Deep Qualitative Distillation — Codex gpt-6.3-astra Swarm / Audited DeepSeek Fallback]
          └─► distillation/domains/01_*.json/.md .. 07_*.json/.md (167 DOI-verified exemplars)
                 │
                 ▼ [9-Dimension Skill Synthesis + Theme Libraries + Evals + Plugin Manifest]
          SKILL.md + skills/01-* .. skills/09-* + scripts/* + .claude-plugin/ + evals/
                 │
                 ▼ [Chief Architect QA + verify_skills_repo.py --require-skills + evals/eval_suite.py]
          Verified Git Push -> https://github.com/caelori/paper-skill
```

## 3. Standard Sub-Skill Contract
Every folder `skills/<NN-slug>/` MUST contain:
- `SKILL.md`: Standard YAML frontmatter (`name`, `description`, `license`, `compatibility`, `metadata`), scope & triggers, numbered execution protocol, empirical standards, anti-patterns, evidence-lock rules, and pointers to `references/` + `templates/`.
- `references/`: Hard corpus statistics + DOI-verified exemplars (`[EPB-XXX | Journal, Year | DOI: 10.xxxx/...]`).
- `templates/`: At least one concrete fillable Markdown blueprint, matrix, or spec sheet ready for drafting or figure engineering.

## 4. Domain Distillation Dossier Schema (`distillation/domains/<domain>.json`)
Each domain dossier covers all 7 writing & methodological dimensions empirically distilled from that domain's papers:
- `domain`, `title`, `paper_count`, `primary_non_supplement_count`, `provenance`, `audit_status`, `audited_by`
- `corpus_ids_analyzed`: complete list of `EPB-XXX` IDs summing to all 272 papers across domains 01–07
- `dimensions`: `topic_entry_and_gap_framing`, `section_and_paragraph_architecture`, `surface_language_and_register`, `argumentation_and_evidence_synthesis`, `interpretation_boundaries_and_limitations`, `figure_table_and_visual_synergy`, `domain_specific_methodological_rigor`.

## 5. Codex 5h Quota & DeepSeek Lossless Handoff State Schema (`state/pipeline_state.json`)
Atomic checkpoint updated via `.tmp` + `os.replace` after every unit of work:
- `schema_version`, `updated_at`, `active_engine` (`codex` | `deepseek` | `sleeping_for_reset`)
- `codex_quota`: `five_hour_remaining_pct`, `seven_day_remaining_pct`, `resets_at_utc`, `last_checked_utc`, `fallback_threshold_pct`, `recover_threshold_pct`
- `tasks`, `audit_queue`, and `handoff_events` with SHA-256 hash-bound audit verdicts.
