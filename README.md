# paper-skill

**An empirically distilled, multi-dimensional AI Agent Skill suite for writing, structuring, and auditing high-impact SCI Q1–Q2 review articles in Epidemiology, Biostatistics, and Public Health (EPB).**

Compatible with **OpenAI Codex** (`$CODEX_HOME/skills/`), **Claude Code** (`.claude/skills/`), **Antigravity**, and **Cursor**.

---

## 1. Empirical Foundation (Zero Generic Fluff)

Unlike generic writing prompts, every rule, structural budget, phrasebank, visual rubric, and diagnostic threshold in `paper-skill` is empirically distilled from a verified corpus of recent top-tier open-access reviews:

| Corpus Metric | Verified Value |
| :--- | :--- |
| **Source Corpus Size** | **258 verified PDFs** (100% converted to clean academic Markdown via `pymupdf4llm`, 0 failures) |
| **Total Volume** | **4,887 pages** · **2,271,561 body words** (excluding detected bibliographies) |
| **Publication Window** | **2024–2026** (2024: 141 · 2025: 98 · 2026: 19) |
| **Journal Quality** | **91.5% SCI Q1 (236)** · **8.5% SCI Q2 (22)** across **52 unique journals** (max 12 papers / 4.65% per journal) |
| **Flagship Journals Included** | *The Lancet Public Health*, *The Lancet Global Health*, *The Lancet Infectious Diseases*, *The Lancet Digital Health*, *BMJ*, *BMJ Global Health*, *PLOS Medicine*, *BMC Medicine*, *JAMA Network Open*, *International Journal of Epidemiology*, *American Journal of Epidemiology*, *European Journal of Epidemiology*, *Epidemiology*, *Statistics in Medicine*, *Statistical Methods in Medical Research*, *Biostatistics*, *Biometrics*, *Biometrika*, *Journal of Clinical Epidemiology*, *Research Synthesis Methods*, *Environmental Health Perspectives*, *Emerging Infectious Diseases*, *npj Digital Medicine*, *JMIR*, *Obesity Reviews*, and 27 more |
| **Deep Qualitative Distillation** | **7 domain dossiers** covering all 258 records with **167 DOI-verified exemplars** across 52 directly close-read manuscripts |
| **Sensitivity Transparency** | 15 source PDFs flagged as probable supplementary appendices are excluded from primary exemplars and tracked separately in sensitivity metrics (`n = 243` vs `n = 258`) |

### Key Empirical Benchmarks Mined from the Corpus
- **Macro Section Word Budget**: Abstract `3.5%` · Introduction `8.1%` · Methods `11.8%` · Results `35.5%` · Discussion `16.2%` · Limitations `3.6%` · Conclusions `3.1%`
- **Prose Register**: Median sentence length **22 words (IQR 16–30)** across 63,157 prose sentences · Hedging density **3.28 / 1,000 words** · Associational-to-causal verb ratio **2.26 : 1** (`1,577` vs `699` hits; `0.694` vs `0.308` / 1,000 words) · Transitions **2.17 / 1,000 words** · First-person `"we"` **6.18 / 1,000** in methodological reviews vs **1.82 / 1,000** in narrative reviews
- **Empirical AI-Slop Audit (across 2.27M words)**: `tapestry` (`0`), `game-changer` (`1`), `testament` (`1`), `groundbreaking` (`5`), `paradigm shift` (`8`), `delve` (`15`), `revolutionize` (`19`)
- **Visual Budget**: Median **2.5 figures (IQR 1–4; 27-word median caption)** and **1 table (IQR 0–2; 13-word median caption)** across **872 figure captions** and **466 table captions**
- **Top Limitation Axes**: Heterogeneity (`31.1%`) · LMIC/generalizability gap (`23.0%`) · Small sample/low certainty (`21.6%`) · Selection/publication bias (`18.9%`) · Language/database restriction (`17.6%`) · Measurement error (`12.2%`)

---

## 2. Modular 8-Dimension Skill Architecture

```text
paper-skill/
├── SKILL.md                                           # Root orchestrator & progressive-disclosure router
├── README.md                                          # Project overview (this file)
├── QUICKSTART.md                                      # 5-minute installation & usage guide
├── ARCHITECTURE.md                                    # System contract, schemas & pipeline invariants
├── skills/
│   ├── 01-topic-entry-and-gap-framing/                # Problematization, review subtype selection, PICO/PECO/PCC
│   ├── 02-section-and-paragraph-architecture/         # Word budgets, macro outlines & 4-beat paragraph flow
│   ├── 03-surface-language-and-academic-register/     # Q1-Q2 register, hedging, causal verb discipline, anti-AI-slop
│   ├── 04-argumentation-and-evidence-synthesis/       # Claim-evidence locking, meta-analysis vs SWiM, RoB & GRADE
│   ├── 05-interpretation-boundaries-and-limitations/  # Mechanism ladders, external validity & boundary templates
│   ├── 06-figure-table-and-visual-synergy/            # PRISMA/DAG/forest/table choreography & self-contained captions
│   ├── 07-biostat-and-epi-methodological-rigor/       # TTE, DAGs, IPTW/TMLE/g-formula, MI, TRIPOD+AI, PRISMA 2020
│   └── 08-peer-review-audit-and-revision-defense/     # 4-persona pre-submission audit & point-by-point rebuttal
├── distillation/
│   ├── corpus_manifest.json / .csv                    # Verified 258-paper source registry
│   ├── distillation_index.jsonl                       # Per-paper metadata & domain distillation focus
│   ├── journal_whitelist_q1_q2.json                   # 70 OpenAlex-verified SCI Q1-Q2 journals
│   ├── taxonomy_rules.json                            # 7-domain thematic classification rules
│   ├── pdf_to_md_report.json                          # 258/258 PDF-to-Markdown conversion report
│   ├── per_paper_structure.jsonl                      # Per-paper headings, excerpts, captions & method tags
│   ├── corpus_quantitative_metrics.json / .md         # Full corpus quantitative benchmarks
│   ├── domains/                                       # 7 domain qualitative distillation dossiers (.json + .md)
│   └── audit_log.json                                 # Provenance & strict QA verification log
├── scripts/
│   ├── codex_quota_orchestrator.py                    # Codex 5h quota monitor + wakeup + DeepSeek fallback + lossless handoff
│   ├── watch_codex_quota.ps1                          # Windows PowerShell 5.1 background quota watchdog
│   ├── pdf_to_md_batch.py                             # Batch academic PDF -> Markdown converter (pymupdf4llm)
│   ├── corpus_mining.py                               # Deterministic 258-paper quantitative corpus miner
│   ├── style_metrics.py                               # Manuscript register & anti-AI-slop CLI checker
│   ├── check_evidence_alignment.py                    # Claim-evidence locking & DOI/citation auditor
│   ├── check_figures_tables.py                        # Figure/table numbering, cross-ref & caption checker
│   └── verify_skills_repo.py                          # Full repo integrity, English & DOI verification gate
└── state/
    └── pipeline_state.json                            # Atomic checkpoint state for quota-resilient runs
```

Every sub-skill directory contains:
- `SKILL.md` — Concise, executable agent instructions with YAML frontmatter, step-by-step protocol, empirical targets, and anti-patterns.
- `references/empirical_patterns.md` — Hard corpus tables and DOI-verified exemplars from our 258 Q1–Q2 reviews.
- `templates/` — Ready-to-use Markdown blueprints, matrices, and checklists.

---

## 3. Executable Manuscript Checkers & Quota Orchestrator

All scripts use **Python 3.11 standard library only** (except `pdf_to_md_batch.py`, which uses `pymupdf` / `pymupdf4llm`):

```bash
# 1. Audit manuscript register, sentence length, hedging, causal verbs & AI-slop
python scripts/style_metrics.py path/to/draft.md --subtype systematic

# 2. Audit claim-evidence alignment, uncited quantitative assertions & DOI validity
python scripts/check_evidence_alignment.py path/to/draft.md --corpus-check

# 3. Audit figure/table numbering, cross-references & caption self-containment
python scripts/check_figures_tables.py path/to/draft.md

# 4. Validate the entire paper-skill repository (frontmatter, English-only, 100% DOI match)
python scripts/verify_skills_repo.py --require-skills
```

### Codex 5-Hour Quota Monitor, DeepSeek Fallback & Lossless Handoff
For long-running autonomous distillation or writing pipelines:
- [`scripts/codex_quota_orchestrator.py`](scripts/codex_quota_orchestrator.py) monitors Codex's 5-hour rolling window, detects quota thresholds / HTTP 429 rate limits, automatically routes pending tasks to **DeepSeek (`deepseek-v4-pro`)**, subjects every DeepSeek artifact to a **mandatory deterministic + hash-bound strict audit gate**, sleeps cleanly until the 5-hour reset timestamp, and **losslessly hands back** both the audit queue and remaining tasks to **Codex (`gpt-6.3-astra`)**.
- On Windows, launch or inspect via [`scripts/watch_codex_quota.ps1`](scripts/watch_codex_quota.ps1):
  ```powershell
  powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\watch_codex_quota.ps1 -Status
  powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\watch_codex_quota.ps1 -SelfTest
  powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\watch_codex_quota.ps1 -Daemon -PollSeconds 180
  ```

---

## 4. Quick Installation

See [`QUICKSTART.md`](QUICKSTART.md) for step-by-step setup across **Codex**, **Claude Code**, **Antigravity**, and **Cursor**.
