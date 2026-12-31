# Quickstart Guide (`paper-skill` v2.0)

Get running in under 5 minutes across **OpenAI Codex**, **Claude Code**, **Antigravity**, or **Cursor**.

---

## 1. Clone the Repository

```bash
git clone https://github.com/caelori/paper-skill.git
cd paper-skill
```

---

## 2. Install into Your AI Coding Agent

### Option A — Claude Code Plugin (1-Click Discovery)
The repository includes [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json). Install it as a local plugin or copy into `.claude/skills/`:
```bash
mkdir -p .claude/skills/epb-paper-skill
cp -R SKILL.md skills scripts distillation evals .claude/skills/epb-paper-skill/
```

### Option B — OpenAI Codex (`$CODEX_HOME/skills/`)
```powershell
# PowerShell (Windows)
$dest = Join-Path $env:USERPROFILE ".codex\skills\epb-paper-skill"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item -Recurse -Force ".\SKILL.md",".\skills",".\scripts",".\distillation",".\evals" $dest
```
```bash
# macOS / Linux
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills/epb-paper-skill"
cp -R SKILL.md skills scripts distillation evals "${CODEX_HOME:-$HOME/.codex}/skills/epb-paper-skill/"
```

### Option C — Antigravity / Cursor
Copy `SKILL.md` and `skills/*` into `.gemini/config/skills/` or `.cursor/rules/`.

---

## 3. High-Impact Invocation Prompts

- **Topic Framing & Review Subtype**:
  > *"Use `epb-review-orchestrator` and `01-topic-entry-and-gap-framing` to select the optimal review subtype for ultra-processed foods and multimorbidity, write a 3-move gap funnel, and fill the PICO/PECO blueprint."*
- **Target-Venue Outline**:
  > *"Use `02-section-and-paragraph-architecture` and `journal_target_profiles.md` to build a 7,500-word outline tailored to The Lancet Public Health with 4-beat paragraph plans."*
- **Prose Polishing & Anti-AI-Slop**:
  > *"Use `03-surface-language-and-academic-register` to revise `draft.md`, then run `python scripts/style_metrics.py draft.md --subtype systematic` and fix every flagged cliché or overclaimed causal verb."*
- **Publication-Grade Scientific Plotting (Python or R)**:
  > *"Use `09-scientific-plotting-and-visual-design` and `scripts/epb_pub_theme.py` to generate a double-column Lancet random-effects forest plot with 95% prediction interval from `meta_results.csv`, export PDF + SVG + 600 DPI PNG, and audit it with `python scripts/check_figure_spec.py figure2.pdf --journal lancet --column double --strict`."*
- **Pre-Submission 4-Persona Audit**:
  > *"Use `08-peer-review-audit-and-revision-defense` to run the 4-persona audit on `manuscript.md` together with `style_metrics.py`, `check_evidence_alignment.py`, `check_figures_tables.py`, `verify_citations_live.py`, and `check_figure_spec.py`."*

---

## 4. Run the Automated Checkers & Benchmark Eval Suite

```bash
# End-to-end 8-benchmark verification suite
python evals/eval_suite.py

# Full repository integrity & DOI audit
python scripts/verify_skills_repo.py --require-skills

# Manuscript diagnostics (Python 3.11 stdlib only)
python scripts/style_metrics.py my_draft.md --subtype systematic
python scripts/check_evidence_alignment.py my_draft.md --corpus-check
python scripts/check_figures_tables.py my_draft.md
python scripts/verify_citations_live.py my_draft.md

# Publication figure demo & QA audit (requires matplotlib, numpy, Pillow, PyMuPDF/pdfplumber)
python scripts/epb_pub_theme.py --demo-out ./demo_figs
python scripts/check_figure_spec.py ./demo_figs/epb_demo_lancet.pdf --journal lancet --column double
python scripts/check_figure_spec.py ./demo_figs/epb_demo_lancet.png --journal lancet --column double
```

---

## 5. Run the Codex 5-Hour Quota Monitor & DeepSeek Lossless Handoff

```powershell
# Optional: enable automatic DeepSeek full-strength fallback when Codex 5h quota depletes
$env:DEEPSEEK_API_KEY = "sk-..."

# Run offline 5-transition self-test
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\watch_codex_quota.ps1 -SelfTest

# Inspect live status or launch overnight watchdog daemon
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\watch_codex_quota.ps1 -Status
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\watch_codex_quota.ps1 -Daemon -PollSeconds 180 -FallbackThreshold 10 -RecoverThreshold 25
```
