"""Physical journal presets and Matplotlib styles for epidemiology figures."""
import argparse
import math
from pathlib import Path


def _spec(single, one_half, double, max_height, min_font_pt, dpi):
    return dict(single=single, one_half=one_half, double=double, max_height=max_height,
                min_font_pt=float(min_font_pt), font="Arial", dpi=dpi)


JOURNAL_SPECS = {
    "lancet": _spec(75, 114, 154, 220, 6, 600),
    "bmj": _spec(85, 125, 175, 230, 6, 600),
    "nature": _spec(89, 120, 183, 247, 5.5, 600),
    "jama": _spec(84, 125, 173, 228, 6, 600),
    "plos": _spec(83, 132, 173, 222, 6, 300),
    "bmc": _spec(85, 125, 170, 225, 6, 300),
    "oup": _spec(85, 125, 175, 230, 6, 600),
    "wiley": _spec(80, 120, 170, 225, 6, 600),
    "ehp": _spec(85, 125, 175, 230, 6, 600),
}
PALETTES = {
    "okabe_ito": ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#56B4E9", "#CC79A7", "#F0E442", "#000000"],
    "lancet_epb": ["#00468B", "#ED0000", "#0099B4", "#42B540", "#925E9F", "#FDAF91", "#AD002A", "#ADB6B6"],
    "bmj_epb": ["#005EB8", "#0072CE", "#D95F02", "#7570B3", "#1B9E77", "#4D4D4D"],
    "nature_epb": ["#E64B35", "#4DBBD5", "#00A087", "#3C5488", "#F39B7F", "#8491B4", "#91D1C2", "#7E6148"],
    "jama_epb": ["#374E55", "#DF8F44", "#00A1D5", "#B24745", "#79AF97", "#6A6599", "#80796B"],
    "sequential_viridis": ["#440154", "#482878", "#3E4989", "#31688E", "#26828E", "#1F9E89", "#35B779", "#6DCD59", "#B4DE2C", "#FDE725"],
    "diverging_rdbu": ["#67001F", "#B2182B", "#D6604D", "#F4A582", "#FDDBC7", "#F7F7F7", "#D1E5F0", "#92C5DE", "#4393C3", "#2166AC", "#053061"],
}
COLUMNS = ("single", "one_half", "double")


def mm_to_inches(mm: float) -> float:
    return mm / 25.4


def get_figure_size(journal="lancet", width="double", aspect=0.62) -> tuple[float, float]:
    """Return inches with height/width aspect capped at the journal height limit."""
    if width not in COLUMNS or not math.isfinite(aspect) or aspect <= 0:
        raise ValueError("Choose a column width and a positive finite aspect ratio.")
    spec = JOURNAL_SPECS[journal]
    mm = spec[width]
    return mm_to_inches(mm), mm_to_inches(min(mm * aspect, spec["max_height"]))


def apply_epb_theme(journal="lancet", palette="okabe_ito", base_font_pt=8.0) -> dict:
    """Apply and return rc settings. Enable the dashed grid with ax.grid(axis='y')."""
    import matplotlib as mpl

    spec = JOURNAL_SPECS[journal]
    if not math.isfinite(base_font_pt) or base_font_pt < spec["min_font_pt"]:
        raise ValueError("Base size must meet the journal font minimum.")
    small = max(spec["min_font_pt"], base_font_pt - 1)
    settings = {
        "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
        "font.family": "sans-serif", "font.sans-serif": [spec["font"], "Helvetica", "DejaVu Sans"],
        "font.size": base_font_pt, "axes.labelsize": base_font_pt,
        "axes.titlesize": base_font_pt + 1, "axes.titleweight": "bold",
        "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.75,
        "axes.prop_cycle": mpl.cycler(color=PALETTES[palette]),
        "axes.grid": False, "axes.grid.axis": "y", "axes.axisbelow": True,
        "grid.linestyle": "--", "grid.linewidth": 0.45, "grid.color": "#D8D8D8",
        "legend.frameon": False, "legend.fontsize": small, "lines.linewidth": 1.2,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.dpi": spec["dpi"],
    }
    for axis in ("xtick", "ytick"):
        settings.update({axis + ".labelsize": small, axis + ".direction": "out",
                         axis + ".major.width": 0.6, axis + ".minor.width": 0.6})
    mpl.rcParams.update(settings)
    return settings


def add_panel_label(ax, label="A", x=-0.12, y=1.06, fontsize=10, weight="bold"):
    return ax.text(x, y, label.upper(), transform=ax.transAxes, fontsize=fontsize,
                   weight=weight, ha="left", va="bottom", clip_on=False)


def format_forest_axes(ax, null_value=1.0, log_scale=True):
    """Mark the no-effect value and show ratios in ordinary decimal notation."""
    from matplotlib.ticker import NullLocator, StrMethodFormatter
    if log_scale and null_value <= 0:
        raise ValueError("A log axis requires a positive null value.")
    ax.set_xscale("log" if log_scale else "linear")
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:g}"))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.axvline(null_value, color="#646464", ls="--", lw=0.75, zorder=0)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    return ax


def save_publication_figure(fig, output_stem, journal="lancet",
                            formats=("pdf", "svg", "png"), dpi=None):
    """Export without discarding a dotted filename stem. Return written paths."""
    dpi = JOURNAL_SPECS[journal]["dpi"] if dpi is None else dpi
    stem = Path(output_stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    paths = []
    for fmt in formats:
        path = stem.parent / f"{stem.name}.{fmt}"
        fig.savefig(path, format=fmt, dpi=dpi, bbox_inches="tight", pad_inches=0.05,
                    facecolor="white", transparent=False)
        paths.append(path)
    return paths


def demo(directory):
    """Render synthetic estimates and a restricted cubic spline for visual testing."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    apply_epb_theme()
    blue, orange = PALETTES["okabe_ito"][:2]
    fig, (a, b) = plt.subplots(1, 2, figsize=get_figure_size(aspect=0.48))
    fig.subplots_adjust(left=0.10, right=0.975, bottom=0.19, top=0.85, wspace=0.49)
    for ax, tag, title in [(a, "A", "Study estimates"), (b, "B", "Dose-response")]:
        add_panel_label(ax, tag, x=-0.28)
        ax.set_title(title, loc="left", y=1.06, pad=0)
    format_forest_axes(a)
    for y, rr, lo, hi, size in [(5, 1.26, 1.05, 1.51, 5), (4, 0.93, 0.68, 1.27, 4),
                                (3, 1.47, 1.16, 1.86, 4.5), (2, 1.18, 1.03, 1.35, 6)]:
        a.plot([lo, hi], [y, y], color=blue, lw=1)
        a.plot(rr, y, "s", ms=size, color=blue)
    a.axhline(1.55, lw=0.5, color="#BBBBBB")
    a.fill([1.06, 1.21, 1.38, 1.21], [1, 1.26, 1, 0.74], color="#222222")
    a.plot([0.83, 1.76], [0, 0], "|-", color="#444444", ms=6)
    a.set_yticks(range(6), ["95% PI", "Pooled", "Study 4", "Study 3", "Study 2", "Study 1"])
    a.set_xticks([0.5, 0.75, 1, 1.5, 2])
    a.set(xlim=(0.49, 2.08), ylim=(-0.5, 5.55), xlabel="Risk ratio (95% CI)")
    x = np.linspace(0, 50, 250)
    hinge = lambda knot: np.maximum(x - knot, 0) ** 3
    log_rr = 0.003 * x + 0.000014 * (hinge(5) - 2 * hinge(25) + hinge(45))
    margin = 0.004 * x
    b.axhline(1, color="#646464", ls="--", lw=0.75)
    b.fill_between(x, np.exp(log_rr - margin), np.exp(log_rr + margin),
                   color=orange, alpha=0.35, lw=0, label="95% CI")
    b.plot(x, np.exp(log_rr), color=blue, lw=1.5, label="Fitted risk")
    b.set(xlim=(0, 50), ylim=(0.85, 3.5), xlabel="Exposure (mg/day)", ylabel="Risk ratio")
    b.legend(loc="upper left")
    try:
        for path in save_publication_figure(fig, directory / "epb_demo"):
            print(path)
    finally:
        plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo-out", type=Path, required=True, help="Demo export directory")
    demo(parser.parse_args().demo_out)
