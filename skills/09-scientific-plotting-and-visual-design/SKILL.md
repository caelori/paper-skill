---
name: 09-scientific-plotting-and-visual-design
description: >-
  Publication-grade scientific plotting, visual design, journal column geometry,
  colorblind-safe palette selection, typography, vector/high-DPI export, and automated
  figure QA for SCI Q1-Q2 Epidemiology, Biostatistics, and Public Health reviews.
license: MIT
compatibility: Python 3.11+ (matplotlib, numpy, Pillow, PyMuPDF/pdfplumber) and/or R 4.2+ (ggplot2)
metadata:
  version: "2.0.0"
  domain: epidemiology-biostatistics-public-health
  corpus_basis: "272 verified 2024-2026 SCI Q1-Q2 PDFs (5,190 pages)"
---

# Scientific plotting and visual design

Use this skill to convert verified analysis outputs into reproducible, physically sized figures. [Skill 06](../06-figure-table-and-visual-synergy/SKILL.md) owns visual planning, caption writing, and the narrative sequence linking prose and figures. Skill 09 owns graphic engineering, physical sizing, color theory and color vision deficiency (CVD) safeguards, typography, Python and R code generation, and pre-export visual quality assurance (QA). Return the final encoding key, units, interval definitions and panel order to Skill 06.

## Non-negotiable visual integrity

- Preserve every observation, estimate and endpoint. Never fabricate, move, discard or smooth away points. Show model predictions as a separate layer. Disclose missingness, censoring, transformations and any overlap. Start bars at zero, including summary bars.
- Always identify uncertainty for estimates. Show a 95% confidence interval (CI), 95% prediction interval (PI), interquartile range (IQR) or explicitly defined error bars as appropriate. Distinguish dispersion from estimation uncertainty. If intervals are unavailable, obtain the analysis output before release. For deterministic counts, judgments and causal assumptions, record why sampling intervals are inapplicable.
- Leave the title in the manuscript caption. Omit internal suptitles. Place bold uppercase panel tags (`A`, `B`, `C`) at identical panel-relative coordinates with reserved clearance.
- Encode every substantive distinction twice. Pair color with line style, marker, pattern or direct annotation. All eight corpus groups contained a vulnerable grayscale pair. Inspect actual marks at print size.
- Archive lossless vector PDF and SVG masters plus a lossless PNG or TIFF at 600 dpi or higher for line and combination art. Require at least 300 effective dpi for photographs and continuous-tone maps. Treat maps with fine boundaries or lettering as combination art. Preserve native pixels. Never upsample to claim compliance.

## Plotting protocol

Work from the repository root. Complete the [figure specification sheet](templates/figure_spec_sheet.md) for each figure.

1. **Select the journal preset.** Read [empirical measurements and publisher guidance](references/empirical_visual_specs.md). Record the title, article type, production stage and current instructions. Use the applicable publisher rule for submission. Retain a separate master if delivery requirements differ.
2. **Lock the physical width in millimeters.** Choose `single`, `one_half` or `double`. Set height from the required rows and label clearance. Start at H/W = 0.684 when unconstrained. Check the height cap. Split crowded panels before reducing type.
3. **Choose a CVD-safe encoding.** Use the [palette decision guide](references/color_palettes_and_accessibility.md). Fix category order, null, scale limits and missing-value symbols across panels.
4. **Apply the theme before drawing.** Use [Python](../../scripts/epb_pub_theme.py) or [R](../../scripts/epb_pub_theme.R). Start with 8 pt sans serif, 7 pt ticks and 10 pt tags where permitted. Verify the smallest rendered glyph and the actual typeface.
5. **Build the plot.** Select one of the [eight paired recipes](references/epb_plot_recipes.md). Reconcile plotted values with the analysis table, including denominators and interval bounds. Inspect boundaries, label collisions, clipping, line weights, legends and alignment at final size in color and grayscale.
6. **Export the complete set.** Set `pdf.fonttype=42` in Matplotlib for embedded TrueType and retain live SVG text. In R use Cairo PDF and verify embedded fonts independently. Check SVG substitution on a second renderer. Supply only formats accepted by the journal.
7. **Audit each file.** Run `python scripts/check_figure_spec.py <file> --journal <venue> --strict`. Pin the intended column for production. For example,

```sh
python scripts/check_figure_spec.py Fig2.pdf --journal lancet --column double --strict --json
```

Resolve every WARN and FAIL at source, regenerate all variants and repeat. Strict mode returns 1 for findings and 2 for inspection errors. Report outstanding conflicts explicitly and withhold clearance. A PASS from the [auditor](../../scripts/check_figure_spec.py) covers only its measured properties. Complete the manual checks even after a PASS. Deliver reproducible code, input provenance, masters, submission derivatives and the completed sheet.
