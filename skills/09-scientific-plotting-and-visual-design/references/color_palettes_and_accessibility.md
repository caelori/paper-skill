# Color selection and accessible interpretation

## Decide what the reader must recover

| Data structure | Encoding | Independent cue |
|---|---|---|
| Unordered groups | Start with two to four `okabe_ito` colors. Limit categories to six where feasible and eight at most. Facet larger sets. | Pair solid circles with dashed triangles, then use distinct symbols and direct labels. Preserve the mapping throughout. |
| Rates, prevalence or incidence | Use `sequential_viridis` from low to high with fixed limits, denominator and time unit. | Print values or use labeled contours. Mark missing cells explicitly and distinguish suppression from zero. |
| Signed contrasts | Use `diverging_rdbu` with equal limits around zero for log OR, log HR or risk difference. Center ratios at 1 on a log scale. | Label the null and direction of effect. Add signs or symbols. Keep interval coverage separate from magnitude. |
| Semantic emphasis | Use muted gray for context and one or two accent hues for prespecified comparisons. | Name the focal series and change line style or shape. Retain readable context and all observations. |

Use a dark outline for light fills on white. Avoid yellow lettering. Check text contrast on every fill and at ribbon overlaps. For continuous scales interpolate ordered stops with `LinearSegmentedColormap.from_list` or `scale_fill_gradientn`. The R theme's `scale_color_epb` and `scale_fill_epb` are discrete. For a signed gradient use symmetric transformed limits and the central neutral stop. Record category order explicitly.

## Ordered hexadecimal values

Read left to right. These are identical in [Python](../../../scripts/epb_pub_theme.py) and [R](../../../scripts/epb_pub_theme.R). Venue names identify software palettes. They imply neither publisher endorsement nor automatic accessibility.

| Palette | Values in source order |
|---|---|
| `okabe_ito` | `#0072B2` `#E69F00` `#009E73` `#D55E00` `#56B4E9` `#CC79A7` `#F0E442` `#000000` |
| `lancet_epb` | `#00468B` `#ED0000` `#0099B4` `#42B540` `#925E9F` `#FDAF91` `#AD002A` `#ADB6B6` |
| `bmj_epb` | `#005EB8` `#0072CE` `#D95F02` `#7570B3` `#1B9E77` `#4D4D4D` |
| `nature_epb` | `#E64B35` `#4DBBD5` `#00A087` `#3C5488` `#F39B7F` `#8491B4` `#91D1C2` `#7E6148` |
| `jama_epb` | `#374E55` `#DF8F44` `#00A1D5` `#B24745` `#79AF97` `#6A6599` `#80796B` |
| `sequential_viridis` | `#440154` `#482878` `#3E4989` `#31688E` `#26828E` `#1F9E89` `#35B779` `#6DCD59` `#B4DE2C` `#FDE725` |
| `diverging_rdbu` | `#67001F` `#B2182B` `#D6604D` `#F4A582` `#FDDBC7` `#F7F7F7` `#D1E5F0` `#92C5DE` `#4393C3` `#2166AC` `#053061` |

## Evidence from 272 published PDFs

The [corpus audit](../../../distillation/visual_design_metrics.json) screened all 15 pairs among six recurring vector color seeds per family. Each entry is the minimum CIELAB Delta E 1976 under the indicated view. The closest pair can change across views.

| Family | Normal | Deuteranopia | Protanopia | Grayscale |
|---|---:|---:|---:|---:|
| Lancet | 24.27 | 11.59 | 16.44 | 2.30 |
| BMJ | 13.72 | 9.56 | 5.60 | 7.82 |
| Nature / Springer / BMC | 38.53 | 16.66 | 1.23 | 2.89 |
| JAMA | 31.26 | 12.88 | 5.44 | 1.68 |
| PLOS | 12.72 | 10.49 | 9.60 | 1.64 |
| Oxford | 17.45 | 15.25 | 14.61 | 5.92 |
| Wiley | 14.36 | 10.77 | 7.70 | 1.66 |
| Other | 46.53 | 6.00 | 20.76 | 1.22 |

- Lancet and Oxford exceeded 10 in both simulated dichromacies. Their grayscale minima still warrant direct labels. Every group fell below 10 in grayscale for at least one pair.
- BMJ lavender `#B1B7D3` and cyan `#3CB1C8` reached 5.60 under protanopia and occurred together on 11 sampled pages. Substitute a darker blue for one hue and differentiate marks by shape. Page co-occurrence cannot establish a shared series key.
- Nature/Springer/BMC lime `#92CD1D` and gold `#FFC000` reached 1.23 under protanopia. The exact pair shared zero sampled pages. Treat this as a prospective collision. Replace one hue with a dark contrasting ink and annotate both classes.
- Branding, tables and unrelated panels can contribute seeds. The corpus used full-severity Machado transforms, linear sRGB, D65, gamut clipping and luminance-preserving grayscale. A minimum below 10 was an exploratory warning. These measurements do not certify the software palettes.

## Proof the final rendering

Follow [Nature's color guidance](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/) and [EHP's guidance on redundant indicators](https://researcher-resources.acs.org/publish/author_guidelines?coden=evhpaz). For each adjacent or overlapping pair, hide the legend colors and identify both groups by a second cue. Repeat in grayscale and simulated protanopia and deuteranopia at final size. Check thin strokes, the smallest markers, pale CI limits and missing cells. Add labels, separate panels or change lightness and repeat.

The [file auditor](../../../scripts/check_figure_spec.py) samples up to ten dominant chromatic inks. It uses Vienot matrices and skips pairs with normal Delta E below 12. For retained pairs it warns for simulated Delta E below 10, absolute relative-luminance gap below 0.04 or a red/green clash. The luminance gap differs from the corpus grayscale Delta E. Near-identical colors, neutral inks and small marks can escape detection. Inspect these manually even when the pair list is empty. SVG inspection covers geometry only.
