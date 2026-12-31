# Physical design at publication size

## What the measurements support

The [machine-readable measurements](../../../distillation/visual_design_metrics.json) and [methods and tables](../../../distillation/visual_design_metrics.md) cover 272 articles from 53 journals in seven domains, published in 2024–2026. Of 5,190 pages, 2,195 qualified for sampling and 1,404 contributed vector or figure-text evidence. Caption matching yielded 862 distinct figure numbers in 233 articles. Counts can include cross-references and omit outlined labels.

| Published feature | Evidence | Engineering decision |
|---|---|---|
| Raster geometry | 722 placements in 206 papers, median width 144.54 mm (IQR 119.53–168.02), median height 92.90 mm, median H/W 0.684 (IQR 0.553–0.950) | Start near 0.684 for unconstrained panels. Use the actual column width. The median ratio differs from the ratio of medians. |
| Column class | 404/722 (56.0%) exceeded 135 mm. Evidence synthesis contributed 120/160 wide placements. | Consider double width for forest tables and aligned panels. The analytical bins are single up to 95 mm, intermediate through 135 mm and double above 135 mm. |
| Effective horizontal resolution | Median 300 dpi (IQR 299.841–300.077) | Preserve at least 300 dpi for continuous tones. Render mixed artwork at 600 dpi or higher and apply stricter line-art rules below. |
| Positive vector strokes | 61,346 paths in 236 papers, median 0.25 pt, IQR 0.25–0.50 pt | Use the theme hierarchy of 0.45 pt optional dashed grid, 0.6 pt ticks, 0.75 pt axes and 1.2 pt principal curves in Python. Increase thin rules for venue minima. |
| Typography | Median figure-region proxy 8.0 pt (237,413 spans), caption start 8.0 pt (2,959), body 9.8 pt (194,809) | Use 8 pt as a starting value for labels. Inspect 7 pt secondary text and 10 pt tags separately. Retain captions in the manuscript. |

Placements measure at least 35 by 20 mm and include repeated images and individual panels. Vector sampling covers up to eight pages per paper. Path counts include page furniture. Span counts can include footnotes and tables, overlap body candidates and exclude lettering inside raster pixels. Heavily illustrated papers contribute more observations. Neither typeface identity nor the function of a stroke can be inferred reliably from these distributions.

## Observations, software defaults and submission rules

Observed columns give papers/placements, median width in mm, horizontal dpi, stroke in pt and figure proxy/caption in pt. Presets reproduce both themes in the order single/intermediate/double width, maximum height (mm), minimum type (pt) and audit dpi. These are local engineering parameters. Check the linked instructions for the exact title and submission stage. Publisher examples from other titles provide context only.

| Venue and key | Papers/placements | Width / dpi | Stroke / proxy / caption | Preset widths / height / pt / dpi | Formal guidance and implications |
|---|---:|---:|---:|---|---|
| Lancet `lancet` | 30/54 | 133.088 / 299.818 | 0.25 / 7 / 7 | 75,114,154 / 220 / 6 / 600 | [Elsevier artwork sizing](https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-sizing) recommends 7 pt finished lettering and at least 6 pt for scripts. Confirm Lancet production instructions. |
| BMJ `bmj` | 21/57 | 149.510 / 217.825 | 0.25 / 8 / 9 | 85,125,175 / 230 / 6 / 600 | [BMJ journal example](https://wjps.bmj.com/pages/authors) specifies 300 dpi for ordinary raster images and 1,200 dpi for raster line art. |
| Nature/npj `nature` | 89/256 pooled | 148.160 / 300.076 | 0.15 / 8 / 8 | 89,120,183 / 247 / 5.5 / 600 | [Nature panel guide](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/) gives 89 and 183 mm and 5–7 pt lettering. Set regular text to 7 pt and secondary text to 6 pt for this range. Check npj separately. |
| JAMA `jama` | 1/5 | 182.033 / 72 | 0.25 / 6.985 / 7.484 | 84,125,173 / 228 / 6 / 600 | [JAMA Network Open](https://jamanetwork.com/journals/jamanetworkopen/pages/instructions-for-authors) favors vector plots and separate main figures for publication. Preserve native resolution. One paper cannot define a norm. |
| PLOS `plos` | 7/23 | 168.741 / 300 | 0.50 / 8 / 8 | 83,132,173 / 222 / 6 / 300 | [PLOS ONE](https://journals.plos.org/plosone/s/figures) accepts TIFF or EPS at 300–600 dpi with 8–12 pt Arial, Times or Symbol. Raise secondary text to 8 pt and export TIFF. |
| BMC `bmc` | Same pooled group | 148.160 / 300.076 | 0.15 / 8 / 8 | 85,125,170 / 225 / 6 / 300 | Check [BMC Public Health](https://link.springer.com/journal/12889/submission-guidelines). A [Springer artwork example](https://media.springer.com/full/springer-instructions-for-authors-assets/pdf/13139_NMMI_Author_instruction_20240808.pdf#page=14) uses 0.1 mm minimum lines and 1,200 dpi bitmap line art. Confirm applicability before adoption. |
| Oxford `oup` | 23/43 | 139.713 / 299.970 | 0.627 / 7.8 / 8 | 85,125,175 / 230 / 6 / 600 | [International Journal of Epidemiology](https://academic.oup.com/ije/pages/general_instructions) requests source images at least 300 mm wide at 300 dpi (3,600 pixels). Check source delivery separately from placed width. |
| Wiley `wiley` | 28/64 | 123.994 / 300.010 | 0.216 / 8 / 9 | 80,120,170 / 225 / 6 / 600 | [Wiley journal example](https://febs.onlinelibrary.wiley.com/hub/journal/18733468/journal-menu/author-guidelines) specifies EPS for vector drawings and at least 300 dpi for photographic TIFFs. Check the target journal. |
| EHP `ehp` | 73/220 mixed | 144.533 / 300 | 0.50 / 8.468 / 8 | 85,125,175 / 230 / 6 / 600 | [Environmental Health Perspectives](https://researcher-resources.acs.org/publish/author_guidelines?coden=evhpaz) specifies 1,200/600/300 dpi for monochrome line/grayscale/color graphics, 0.5 pt minimum lines and 240 pt maximum single width (84.67 mm). Adjust the single preset and reserve caption depth. |

Nature, Springer and BMC share one stratum. EHP belongs to the heterogeneous residual stratum, whose medians cannot describe EHP alone. The corpus groups Biometrics and Cochrane with Wiley. Count each of the eight strata once.

## Production calculations

- Compute canvas inches as mm / 25.4 and required source pixels as the ceiling of inches times dpi. At 154 mm and 600 dpi, plan for 3,638 pixels across. Check both axes on the placed raster. A PDF container does not improve embedded bitmap detail.
- For later resizing, multiply all type and stroke sizes by final width / source width. Reduction from 154 to 75 mm turns 8 pt into 3.90 pt. Recompose at 75 mm. Inspect actual PDF strokes because ggplot2 device linewidths differ from typographic points.
- Both sizing helpers default to H/W 0.62 and cap height. Pass 0.684 explicitly for the empirical starting ratio. Python's `save_publication_figure` crops tightly with 0.05 inch padding and can change width. Use a fixed canvas as in the [recipes](epb_plot_recipes.md). Override the 300 dpi Python presets for mixed art. R's `save_epb_figure` defaults to PDF and PNG only.
- Use [Nature accessibility guidance](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/) and the EHP guidance above with the [eight-group discrimination results](color_palettes_and_accessibility.md). Confirm legibility after reduction, including faint boundaries and direct labels.

## Nine visually rich exemplars

The first nine ranked JSON exemplars are indexed below. The counts describe raster placements. Use them to locate material for inspection. Ranking rewards figure numbers, placements and color diversity and provides no quality certification.

- [EPB-241 | The Lancet Public Health, 2024 | DOI: 10.1016/s2468-2667(24)00167-1] — 7 placements, median 72 dpi.
- [EPB-199 | The Lancet Public Health, 2024 | DOI: 10.1016/s2468-2667(24)00055-0] — 7 placements, median 299.789 dpi.
- [EPB-163 | Journal of Exposure Science & Environmental Epidemiology, 2025 | DOI: 10.1038/s41370-025-00766-2] — 9 placements, median 299.84 dpi.
- [EPB-097 | BMC Medical Research Methodology, 2024 | DOI: 10.1186/s12874-024-02356-6] — 8 placements, median 299.999 dpi.
- [EPB-262 | BMJ, 2024 | DOI: 10.1136/bmj-2023-077764] — 11 placements, median 158.065 dpi.
- [EPB-226 | Frontiers in Public Health, 2025 | DOI: 10.3389/fpubh.2025.1514098] — 6 placements, median 450 dpi.
- [EPB-209 | International Journal for Equity in Health, 2024 | DOI: 10.1186/s12939-024-02279-0] — 5 placements, median 300.106 dpi.
- [EPB-171 | Obesity Reviews, 2024 | DOI: 10.1111/obr.13841] — 4 placements, median 299.972 dpi.
- [EPB-255 | Globalization and Health, 2024 | DOI: 10.1186/s12992-023-01009-5] — 8 placements, median 299.999 dpi.
