# Architecture & Distillation Contract (`caelori/paper-skill`)

## 1. Mission & Design Philosophy
`paper-skill` is an **empirically grounded, multi-dimensional academic review writing Skill suite** distilled from **258 verified 2024–2026 SCI Q1–Q2 review articles** (4,887 pages across 52 top journals in Epidemiology, Biostatistics, and Public Health).

Core architectural invariants:
1. **Zero Hallucination & Evidence Locking**: Every exemplar, metric, rule, and template MUST trace directly to verified `corpus_id` (`EPB-001`..`EPB-258`) + `DOI` in `distillation/corpus_manifest.json` or quantitative outputs in `distillation/corpus_quantitative_metrics.json`. Missing empirical evidence must be marked `[TODO]`, never fabricated.
2. **Progressive Disclosure Modular Skills**: Root router `SKILL.md` dispatches to 8 orthogonal sub-skills under `skills/01-*`..`skills/08-*`. Each sub-skill keeps `SKILL.md` concise and executable, pushing heavy quantitative tables and verbatim corpus exemplars into `references/` and fillable blueprints into `templates/`.
3. **Executable Diagnostics**: Prose guidelines are backed by deterministic Python CLI checkers (`scripts/style_metrics.py`, `scripts/check_evidence_alignment.py`, `scripts/check_figures_tables.py`, `scripts/verify_skills_repo.py`).
4. **Quota-Resilient Multi-Model Execution**: Execution is driven by `gpt-6.3-astra` (Codex) with an explicit 5-hour rolling quota monitor & wakeup state machine (`scripts/codex_quota_orchestrator.py`). When Codex 5h quota drops below threshold, pending tasks automatically route to `deepseek-v4-pro`, tag provenance as `NEEDS_STRICT_AUDIT`, require strict schema + evidence verification, and losslessly hand back to `gpt-6.3-astra` upon quota reset.

## 2. Dataflow Pipeline

```text
258 Verified Q1-Q2 PDFs (e:\EPB paper\01_*..07_*)
   │
   ▼ [scripts/pdf_to_md_batch.py — pymupdf4llm + academic post-processor]
258 Structured Markdown Files (e:\EPB paper\08_Markdown_Corpus\...)
   + distillation/per_paper_structure.jsonl (headings, abstract, captions, methods, limitations, body stats)
   │
   ├──► [scripts/corpus_mining.py — 100% deterministic corpus-wide mining]
   │      └─► distillation/corpus_quantitative_metrics.json & .md
   │
   └──► [7-Domain Deep Qualitative Distillation — Codex gpt-6.3-astra Swarm / Audited DeepSeek Fallback]
          └─► distillation/domains/01_*.json/.md .. 07_*.json/.md
                 │
                 ▼ [8-Dimension Skill Synthesis — Codex gpt-6.3-astra Swarm]
          SKILL.md (Router) + skills/01-* .. skills/08-* + diagnostic scripts
                 │
                 ▼ [Chief Architect QA + verify_skills_repo.py + codex_review]
          Verified Git Push -> https://github.com/caelori/paper-skill
```

## 3. Standard Sub-Skill Contract
Every folder `skills/<NN-slug>/` MUST contain:
- `SKILL.md`: YAML frontmatter (`name`, `description`), scope & triggers, numbered execution protocol, empirical standards (with numbers from `corpus_quantitative_metrics.json`), anti-patterns, evidence-lock rules, and pointers to `references/` + `templates/`.
- `references/empirical_patterns.md`: Hard corpus statistics + 6–10 verified verbatim/structured exemplars citing `[EPB-XXX | Journal, Year | DOI]`.
- `templates/`: At least one concrete fillable Markdown template or audit checklist ready for manuscript drafting.

## 4. Domain Distillation Dossier Schema (`distillation/domains/<domain>.json`)
Each domain dossier covers all 6+ writing dimensions empirically distilled from that domain's 35–38 papers:
- `domain`, `paper_count`, `provenance` (`gpt-6.3-astra` or `deepseek-v4-pro`), `audit_status` (`VERIFIED` | `NEEDS_STRICT_AUDIT`), `audited_by`
- `corpus_ids_analyzed`: list of `EPB-XXX`
- `dimensions`:
  1. `topic_entry_and_gap_framing` (problem-framing patterns, review subtypes, gap-building moves, exemplars with `corpus_id` + `doi`)
  2. `section_and_paragraph_architecture` (macro blueprints, section ratios, paragraph move sequences, exemplars)
  3. `surface_language_and_register` (hedging formulas, causal vs associational verbs, transition moves, anti-patterns, exemplars)
  4. `argumentation_and_evidence_synthesis` (pooling/SWiM patterns, heterogeneity handling, RoB/GRADE calibration, exemplars)
  5. `interpretation_boundaries_and_limitations` (mechanism explanation ladders, boundary templates, future-agenda phrasing, exemplars)
  6. `figure_table_and_visual_synergy` (recurring figure/table archetypes, caption anatomy, text-visual choreography, exemplars)
  7. `domain_specific_methodological_rigor` (biostat/epi methods, estimands, reporting checklists specific to this domain, exemplars)

## 5. Codex 5h Quota & DeepSeek Lossless Handoff State Schema (`state/pipeline_state.json`)
Atomic checkpoint updated after every unit of work:
- `schema_version`, `updated_at`, `active_engine` (`codex` | `deepseek` | `sleeping_for_reset`)
- `codex_quota`: `five_hour_remaining_pct`, `seven_day_remaining_pct`, `resets_at_utc`, `last_checked_utc`, `threshold_pct`
- `tasks`: list of `{task_id, phase, status, assigned_engine, provenance, audit_status, output_paths, retries, updated_at, notes}`
- `handoff_events`: timestamped audit trail of every Codex→DeepSeek fallback, strict audit result, and DeepSeek→Codex lossless handoff.
