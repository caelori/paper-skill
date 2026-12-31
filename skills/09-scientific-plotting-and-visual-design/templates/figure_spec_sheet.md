# Figure engineering and release record

Complete one sheet per figure. Record the reason for each inapplicable field. Retain the signed sheet with the analysis outputs.

| Identification | Entry |
|---|---|
| Manuscript, figure number and version | ____ |
| Analyst, independent reviewer and date | ____ |
| Source files, analysis version, checksum and rendering command | ____ |
| Journal, article type, submission stage, instructions URL and access date | ____ |
| Preset and intended column | ____ |
| Publisher exceptions and separate submission derivative | ____ |
| Estimand, population, denominator, units and time origin | ____ |
| Interval type, level, method, reference value and transformation | ____ |
| Missingness, exclusions, censoring and suppression | ____ |
| Skill 06 handoff of panel order, key and interval definitions | ____ |

## Final-size specification

| Property | Intended | Measured after export |
|---|---|---|
| Width and height (mm), H/W and caption allowance | ____ | ____ |
| Pixels, native and effective dpi on both axes | ____ | ____ |
| Font family, minimum, labels, ticks and tags (pt) | ____ | ____ |
| PDF embedding, SVG font availability and substitution | ____ | ____ |
| Grid, axes, data and interval strokes (pt) | ____ | ____ |
| Palette, ordered hex values and redundant symbols | ____ | ____ |
| Axis limits, null, breaks and shared scales | ____ | ____ |
| Panel tag coordinates, gutters and margins | ____ | ____ |

## Manual checks before release

- [ ] Reconcile all points, labels, counts, weights, intervals and denominators with the frozen analysis. Check for hidden overlap, dropped observations and clipped intervals.
- [ ] Verify zero-based bars, stated uncertainty, valid log domains and consistent scales across comparable panels.
- [ ] Remove internal suptitles. Check bold uppercase tags, alignment, whitespace and legibility at actual size.
- [ ] Identify every group in grayscale, protanopia and deuteranopia proofs. Record the weakest pair, second cue and corrective action ____.
- [ ] Inspect PDF text and embedding, SVG rendering and raster detail. Verify native image resolution within vector files.
- [ ] Archive PDF, SVG and lossless PNG or TIFF. Confirm at least 600 dpi for combination/line art and 300 dpi for continuous-tone photographs/maps, subject to stricter requirements.
- [ ] Check accepted upload format, file size, naming, color space and correspondence with the manuscript.

## Automated inspection

Run the [figure auditor](../../../scripts/check_figure_spec.py) from the repository root for each export. Replace the example paths, venue and column.

```sh
python scripts/check_figure_spec.py Fig2.pdf --journal lancet --column double --strict --json
python scripts/check_figure_spec.py Fig2.svg --journal lancet --column double --strict --json
python scripts/check_figure_spec.py Fig2.png --journal lancet --column double --strict --json
```

| File and checksum | Status, score, exit code | Findings and corrective action | Repeat result and report path |
|---|---|---|---|
| PDF ____ | ____ | ____ | ____ |
| SVG ____ | ____ | ____ | ____ |
| PNG/TIFF ____ | ____ | ____ | ____ |
| Submission derivative ____ | ____ | ____ | ____ |

The default `auto` selects the closest relative width. Pin `single`, `one_half` or `double` to test intent. Errors include width deviation above 8%, excess height, insufficient preset raster dpi and undersized extractable PDF text. Warnings include missing dpi, unavailable SVG dimensions, absent PDF text, uncommon or unembedded fonts, color risks and ink at the two-pixel rim. PDF pixel checks use a 150 dpi rendering. SVG checks cover geometry alone.

Each error costs 25 points and each warning 10, with a floor of zero. Strict exit codes are 0 for PASS, 1 for WARN or FAIL and 2 for inspection exceptions. Resolve every finding and repeat. Record unsupported formats or unavoidable publisher conflicts as pending independent review. Never infer submission compliance from the score alone.

**Release decision** ____  **Outstanding limitations** ____  **Reviewer and date** ____
