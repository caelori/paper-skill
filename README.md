# paper-skill (v2.0)

**An empirically distilled, 9-dimension AI Agent Skill suite and publication-grade scientific plotting toolkit for writing, designing, and auditing high-impact SCI Q1–Q2 review articles in Epidemiology, Biostatistics, and Public Health (EPB).**

Compatible with **OpenAI Codex** (`$CODEX_HOME/skills/`), **Claude Code** (`.claude/skills/` & `.claude-plugin/plugin.json`), **Antigravity**, and **Cursor**.

---

## 1. Empirical Foundation (Zero Generic Fluff)

Every writing rule, word-budget allocation, register threshold, journal profile, color palette audit, and figure geometry specification in `paper-skill` is empirically distilled from **272 verified 2024–2026 pure main-article SCI Q1–Q2 reviews** (with **0 supplementary-only PDFs**):

| Corpus Metric | Verified v2.0 Value |
| :--- | :--- |
| **Pure Main-Article PDFs** | **272 verified PDFs** (100% converted to clean academic Markdown via `pymupdf4llm`, 0 failures, **0 probable supplements**) |
| **Total Volume** | **5,190 pages** · **2,557,991 body words** (+ 870,621 reference words) |
| **Publication Window** | **2024–2026** (2024: 156 · 2025: 96 · 2026: 20) |
| **Journal Quality & Diversity** | **90.8% SCI Q1 (247)** · **9.2% SCI Q2 (25)** across **53 unique journals** (strict per-journal caps, no single journal dominates) |
| **Flagship Venues Covered** | *The Lancet Public Health*, *The Lancet Global Health*, *The Lancet Infectious Diseases*, *The Lancet Digital Health*, *BMJ*, *BMJ Global Health*, *PLOS Medicine*, *BMC Medicine*, *JAMA Network Open*, *International Journal of Epidemiology*, *American Journal of Epidemiology*, *European Journal of Epidemiology*, *Epidemiology*, *Statistics in Medicine*, *Statistical Methods in Medical Research*, *Biostatistics*, *Biometrics*, *Biometrika*, *Journal of Clinical Epidemiology*, *Research Synthesis Methods*, *Environmental Health Perspectives*, *Emerging Infectious Diseases*, *npj Digital Medicine*, *JMIR*, *Obesity Reviews*, and 28 more |
| **Deep Qualitative Distillation** | **7 domain dossiers** accounting for all **272 corpus records**, grounded in 52 directly close-read manuscripts and **167 DOI-verified exemplars** |
| **Direct PDF Graphic Telemetry** | **272/272 PDFs** mined via PyMuPDF across 8 publisher families, **722 qualifying raster placements**, vector strokes, font metrics & dichromacy/grayscale CVD audits |

### Key Empirical Benchmarks Mined from the 272-Paper Corpus
- **Section Word Budgets**: Abstract `3.5%` · Introduction `8.0%` · Methods `11.8%` · Results `35.9%` · Discussion `16.6%` · Limitations `3.6%` · Conclusions `3.0%`
- **Academic Register**: Median sentence length **22 words (IQR 15–30)** across 71,960 prose sentences · Hedging **3.39 / 1,000 words** · Associational-to-causal verb ratio **2.30 : 1** (`1,730` vs `751` hits) · Transitions **2.13 / 1,000 words** · First-person `"we"` **6.10 / 1,000** in methodological reviews vs **1.88 / 1,000** in narrative reviews
- **Empirical Anti-AI-Slop Audit (2.56M words)**: `tapestry` (`0`), `game-changer` (`1`), `testament` (`1`), `groundbreaking` (`5`), `paradigm shift` (`8`), `delve` (`17`), `revolutionize` (`19`)
- **Published Figure & Typography Telemetry**: Median **3 figures (IQR 1–4; 28-word caption)** & **1 table (IQR 0–2; 12-word caption)** · Median raster width **144.54 mm** (56.0% double-column) · Aspect ratio (H/W) **0.684** · Effective resolution **300 DPI** · Vector strokes **0.25–0.50 pt** · Figure-region typography **8.0 pt** vs body **9.8 pt** · Empirical CVD audit found protanopia clashes on 11 BMJ sampled pages (`5.60 Delta E`) and grayscale vulnerabilities across all 8 publisher families—motivating mandatory CVD-safe palettes + redundant encoding in Skill 09.

---

## 2. Modular 9-Dimension Skill & Tooling Architecture

```text
paper-skill/
├── .claude-plugin/plugin.json                         # 1-click Claude Code / Agent plugin manifest
├── SKILL.md                                           # Root orchestrator (epb-review-orchestrator)
├── README.md / QUICKSTART.md / ARCHITECTURE.md        # Documentation & system contracts
├── skills/
│   ├── 01-topic-entry-and-gap-framing/                # Problematization, review subtype tree, PICO/PECO/PCC & estimands
│   ├── 02-section-and-paragraph-architecture/         # Word budgets, 17-venue journal target profiles & 4-beat paragraphs
│   ├── 03-surface-language-and-academic-register/     # Q1-Q2 register, hedging, causal verb discipline & anti-AI-slop
│   ├── 04-argumentation-and-evidence-synthesis/       # Claim-evidence locking, meta-analysis vs SWiM, RoB & GRADE
│   ├── 05-interpretation-boundaries-and-limitations/  # Mechanism ladders, external validity & 8-axis limitations taxonomy
│   ├── 06-figure-table-and-visual-synergy/            # Visual architecture, self-contained captions & non-redundant prose
│   ├── 07-biostat-and-epi-methodological-rigor/       # TTE, DAGs, IPTW/TMLE/g-formula, MI, TRIPOD+AI & PRISMA 2020
│   ├── 08-peer-review-audit-and-revision-defense/     # 4-persona pre-submission audit & point-by-point rebuttal defense
│   └── 09-scientific-plotting-and-visual-design/      # Empirical visual specs, CVD palettes, 8 Python/R recipes & figure QA
├── distillation/
│   ├── corpus_manifest.json / .csv                    # Verified 272-paper pure main-article registry
│   ├── distillation_index.jsonl                       # Per-paper metadata & distillation focus (EPB-001..EPB-272)
│   ├── journal_whitelist_q1_q2.json / taxonomy_rules.json
│   ├── pdf_to_md_report.json / per_paper_structure.jsonl
│   ├── corpus_quantitative_metrics.json / .md         # 272-paper prose, structure & methods benchmarks
│   ├── visual_design_metrics.json / .md               # 272-PDF vector color, typography, stroke, DPI & CVD audit
│   ├── domains/                                       # 7 domain qualitative distillation dossiers (.json + .md)
│   └── audit_log.json                                 # Provenance & strict QA verification trail
├── scripts/
│   ├── epb_pub_theme.py                               # Publication matplotlib theme (9 journal presets, 7 CVD palettes)
│   ├── epb_pub_theme.R                                # Matching R ggplot2 theme, palettes & mm export helpers
│   ├── check_figure_spec.py                           # Automated PNG/PDF/SVG figure geometry, font, DPI & CVD auditor
│   ├── verify_citations_live.py                       # Stdlib live Crossref/OpenAlex + local corpus DOI verifier
│   ├── style_metrics.py                               # Manuscript register & anti-AI-slop CLI checker
│   ├── check_evidence_alignment.py                    # Claim-evidence alignment & DOI consistency auditor
│   ├── check_figures_tables.py                        # Figure/table numbering, cross-reference & caption checker
│   ├── verify_skills_repo.py                          # Full repo integrity, YAML, English-only & DOI verification gate
│   ├── codex_quota_orchestrator.py                    # Codex 5h quota monitor + wakeup + DeepSeek fallback + lossless handoff
│   ├── watch_codex_quota.ps1                          # Windows PowerShell 5.1 background quota watchdog
│   ├── pdf_to_md_batch.py                             # Batch academic PDF -> Markdown converter (pymupdf4llm)
│   ├── corpus_mining.py                               # Deterministic 272-paper prose/structure/methods miner
│   └── visual_design_mining.py                        # Direct PyMuPDF vector/color/font/DPI visual telemetry extractor
├── evals/
│   ├── eval_suite.py                                  # Automated 8-benchmark end-to-end regression suite
│   ├── README.md                                      # Eval suite usage guide
│   └── fixtures/                                      # Realistic good & flawed EPB review fixtures
└── state/
    └── pipeline_state.json                            # Atomic checkpoint state for quota-resilient runs
```

> **Note on raw PDFs & full Markdown texts**: To respect publisher/hybrid-OA redistribution licenses and keep the Git repository lightweight (`~5.5 MB`), raw PDFs and full converted Markdown files reside locally in the workspace (`08_Markdown_Corpus/`), while the repository ships 100% of the distilled knowledge, structural digests, empirical metrics, verified short exemplars, and the exact reproducible conversion & mining scripts (`scripts/pdf_to_md_batch.py`, `scripts/corpus_mining.py`, `scripts/visual_design_mining.py`).

---

## 3. Executable Quality Gates & Automated Benchmarks

```bash
# Run the complete 8-benchmark automated evaluation suite
python evals/eval_suite.py

# Validate the entire repository (9 skills, YAML, English-only, 100% DOI match, 12 scripts)
python scripts/verify_skills_repo.py --require-skills

# Audit a manuscript draft across register, evidence alignment, visuals & live DOIs
python scripts/style_metrics.py path/to/draft.md --subtype systematic
python scripts/check_evidence_alignment.py path/to/draft.md --corpus-check
python scripts/check_figures_tables.py path/to/draft.md
python scripts/verify_citations_live.py path/to/draft.md

# Audit any publication figure (PDF, PNG, TIFF, SVG) for width, DPI, fonts, clipping & CVD safety
python scripts/check_figure_spec.py path/to/figure1.pdf --journal lancet --column double
```

---

## 4. Codex 5-Hour Quota Monitor, DeepSeek Fallback & Lossless Handoff

[`scripts/codex_quota_orchestrator.py`](scripts/codex_quota_orchestrator.py) + [`scripts/watch_codex_quota.ps1`](scripts/watch_codex_quota.ps1) provide unattended overnight resilience:
- Monitors Codex's 5-hour rolling quota window and HTTP 429 rate-limit signals.
- Automatically routes pending tasks to **DeepSeek (`deepseek-v4-pro`)** when Codex quota drops below threshold.
- Enforces a **mandatory deterministic + SHA-256 hash-bound strict audit gate** on every DeepSeek output (JSON/Markdown validity, zero placeholders, 100% corpus ID and DOI match against `distillation_index.jsonl`).
- Sleeps cleanly until the 5-hour reset timestamp (`reset + 60s`), wakes up automatically, runs `gpt-6.3-astra` strict semantic review on queued DeepSeek outputs, and **losslessly resumes** remaining tasks on Codex.

See [`QUICKSTART.md`](QUICKSTART.md) for 5-minute installation and usage instructions across Codex, Claude Code, Antigravity, and Cursor.
