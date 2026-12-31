# Journal dimensions in millimeters. Aspect is height divided by width.
.epb_spec <- function(single, one_half, double, max_height, min_font_pt, dpi) {
  list(single = single, one_half = one_half, double = double, max_height = max_height,
       min_font_pt = min_font_pt, font = "Arial", dpi = dpi)
}

EPB_JOURNAL_SPECS <- list(
  lancet = .epb_spec(75, 114, 154, 220, 6, 600),
  bmj = .epb_spec(85, 125, 175, 230, 6, 600),
  nature = .epb_spec(89, 120, 183, 247, 5.5, 600),
  jama = .epb_spec(84, 125, 173, 228, 6, 600),
  plos = .epb_spec(83, 132, 173, 222, 6, 300),
  bmc = .epb_spec(85, 125, 170, 225, 6, 300),
  oup = .epb_spec(85, 125, 175, 230, 6, 600),
  wiley = .epb_spec(80, 120, 170, 225, 6, 600),
  ehp = .epb_spec(85, 125, 175, 230, 6, 600)
)

EPB_PALETTES <- list(
  okabe_ito = c("#0072B2", "#E69F00", "#009E73", "#D55E00", "#56B4E9", "#CC79A7", "#F0E442", "#000000"),
  lancet_epb = c("#00468B", "#ED0000", "#0099B4", "#42B540", "#925E9F", "#FDAF91", "#AD002A", "#ADB6B6"),
  bmj_epb = c("#005EB8", "#0072CE", "#D95F02", "#7570B3", "#1B9E77", "#4D4D4D"),
  nature_epb = c("#E64B35", "#4DBBD5", "#00A087", "#3C5488", "#F39B7F", "#8491B4", "#91D1C2", "#7E6148"),
  jama_epb = c("#374E55", "#DF8F44", "#00A1D5", "#B24745", "#79AF97", "#6A6599", "#80796B"),
  sequential_viridis = c("#440154", "#482878", "#3E4989", "#31688E", "#26828E", "#1F9E89", "#35B779", "#6DCD59", "#B4DE2C", "#FDE725"),
  diverging_rdbu = c("#67001F", "#B2182B", "#D6604D", "#F4A582", "#FDDBC7", "#F7F7F7", "#D1E5F0", "#92C5DE", "#4393C3", "#2166AC", "#053061")
)

theme_epb <- function(base_size = 8, base_family = "sans", grid = c("none", "y", "xy")) {
  grid <- match.arg(grid)
  rule <- ggplot2::element_line(colour = "#D8D8D8", linewidth = 0.45 / 2.845,
                               linetype = "dashed")
  blank <- ggplot2::element_blank()
  ggplot2::theme_classic(base_size = base_size, base_family = base_family) +
    ggplot2::theme(
      axis.line = ggplot2::element_line(linewidth = 0.75 / 2.845),
      axis.ticks = ggplot2::element_line(linewidth = 0.6 / 2.845),
      axis.text = ggplot2::element_text(colour = "black", size = base_size - 1),
      panel.grid.major.y = if (grid != "none") rule else blank,
      panel.grid.major.x = if (grid == "xy") rule else blank,
      panel.grid.minor = blank, legend.background = blank, legend.key = blank,
      legend.text = ggplot2::element_text(size = base_size - 1),
      plot.tag = ggplot2::element_text(face = "bold", size = base_size + 2),
      plot.title = ggplot2::element_text(face = "bold", size = base_size + 1)
    )
}

.epb_palette <- function(palette) {
  if (!palette %in% names(EPB_PALETTES)) stop("Unknown EPB palette: ", palette)
  EPB_PALETTES[[palette]]
}

scale_color_epb <- function(palette = "okabe_ito", ...) {
  ggplot2::scale_colour_manual(values = .epb_palette(palette), ...)
}

scale_fill_epb <- function(palette = "okabe_ito", ...) {
  ggplot2::scale_fill_manual(values = .epb_palette(palette), ...)
}

epb_dims_mm <- function(journal = "lancet", width = "double", aspect = 0.62) {
  if (!journal %in% names(EPB_JOURNAL_SPECS)) stop("Unknown journal: ", journal)
  if (!width %in% c("single", "one_half", "double")) stop("Invalid column width")
  if (length(aspect) != 1L || !is.finite(aspect) || aspect <= 0) stop("Invalid aspect")
  spec <- EPB_JOURNAL_SPECS[[journal]]
  w <- spec[[width]]
  c(width = w, height = min(w * aspect, spec$max_height))
}

save_epb_figure <- function(plot, filename_stem, journal = "lancet", width = "double",
                            aspect = 0.62, dpi = 600, formats = c("pdf", "png")) {
  dims <- epb_dims_mm(journal, width, aspect)
  if (!dir.exists(dirname(filename_stem))) dir.create(dirname(filename_stem), recursive = TRUE)
  paths <- paste0(filename_stem, ".", formats)
  for (i in seq_along(formats)) {
    device <- formats[[i]]
    if (device == "pdf" && capabilities("cairo")) device <- grDevices::cairo_pdf
    ggplot2::ggsave(paths[[i]], plot = plot, device = device, units = "mm",
                    width = dims[["width"]], height = dims[["height"]], dpi = dpi,
                    bg = "white")
  }
  invisible(paths)
}
