# Quickstart Guide (`paper-skill`)

Get up and running in under 5 minutes across **OpenAI Codex**, **Claude Code**, **Antigravity**, or **Cursor**.

---

## 1. Clone the Repository

```bash
git clone https://github.com/caelori/paper-skill.git
cd paper-skill
```

---

## 2. Install Skills into Your AI Coding Agent

### Option A — OpenAI Codex (`$CODEX_HOME/skills/`)
```powershell
# PowerShell (Windows)
$dest = Join-Path $env:USERPROFILE ".codex\skills\epb-paper-skill"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item -Recurse -Force ".\SKILL.md",".\skills",".\scripts",".\distillation" $dest
```
```bash
# macOS / Linux
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills/epb-paper-skill"
cp -R SKILL.md skills scripts distillation "${CODEX_HOME:-$HOME/.codex}/skills/epb-paper-skill/"
```

### Option B — Claude Code (Project-Level `.claude/skills/`)
```bash
mkdir -p .claude/skills/epb-paper-skill
cp -R SKILL.md skills scripts distillation .claude/skills/epb-paper-skill/
```

### Option C — Antigravity / Cursor
Copy `SKILL.md` and `skills/*` into your workspace or global skills directory (`.gemini/config/skills/` or `.cursor/rules/`).

---

## 3. Example Invocation Prompts

Once installed, invoke either the root orchestrator or any targeted sub-skill:

- **Full Review Planning**:
  > *"Use `epb-review-orchestrator` and `01-topic-entry-and-gap-framing` to evaluate my review topic on ultra-processed foods and multimorbidity. Choose the optimal review subtype, write a 3-move gap funnel, and fill out the PICO/PECO blueprint."*
- **Outline & Paragraph Blueprint**:
  > *"Use `02-section-and-paragraph-architecture` to allocate section word budgets for a 7,500-word systematic review targeting The Lancet Public Health and outline each paragraph using the 4-beat structure."*
- **Prose Polishing & Anti-AI-Slop Calibration**:
  > *"Use `03-surface-language-and-academic-register` to revise `draft_intro.md`, then run `python scripts/style_metrics.py draft_intro.md --subtype systematic` and fix every flagged cliché or overclaimed causal verb."*
- **Evidence Synthesis & Limitations**:
  > *"Use `04-argumentation-and-evidence-synthesis` and `05-interpretation-boundaries-and-limitations` to build a Claim–Evidence alignment matrix for my Results and rewrite my Limitations across review-level and primary-study boundaries."*
- **Pre-Submission Adversarial Audit**:
  > *"Use `08-peer-review-audit-and-revision-defense` to run the 4-persona pre-submission audit on `manuscript.md` together with `style_metrics.py`, `check_evidence_alignment.py`, and `check_figures_tables.py`."*

---

## 4. Run the Automated Quality Checkers

No third-party Python packages are required for any manuscript checker (Python 3.11 stdlib only):

```bash
python scripts/style_metrics.py my_manuscript.md --subtype systematic
python scripts/check_evidence_alignment.py my_manuscript.md --corpus-check
python scripts/check_figures_tables.py my_manuscript.md
python scripts/verify_skills_repo.py --require-skills
```

---

## 5. Run the Codex 5-Hour Quota Monitor & DeepSeek Lossless Handoff

1. Export your DeepSeek API key if you want automatic fallback during Codex 5-hour quota exhaustion:
   ```powershell
   $env:DEEPSEEK_API_KEY = "sk-..."
   ```
2. Verify the state machine offline self-test (simulates Codex -> 429 -> DeepSeek fallback -> strict audit -> 5h reset wakeup -> lossless Codex handoff):
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\watch_codex_quota.ps1 -SelfTest
   ```
3. Check live status or start the overnight watchdog daemon:
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\watch_codex_quota.ps1 -Status
   powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\watch_codex_quota.ps1 -Daemon -PollSeconds 180 -FallbackThreshold 10 -RecoverThreshold 25
   ```

---

## 6. Reproducing PDF-to-Markdown Conversion & Corpus Mining

If you add new PDFs to a local corpus folder:
```bash
pip install pymupdf pymupdf4llm
python scripts/pdf_to_md_batch.py
python scripts/corpus_mining.py
```
