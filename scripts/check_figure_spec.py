"""Audit figure geometry, PDF text, color separation and crop edges.

Failures cost 25 points and warnings cost 10. Strict mode exits 1 for either.
Color results screen dominant inks, which may include fills or annotations.
"""
import argparse
from itertools import combinations
import json
import math
from pathlib import Path
import re
import statistics
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image

if __package__:
    from .epb_pub_theme import JOURNAL_SPECS, COLUMNS
else:
    from epb_pub_theme import JOURNAL_SPECS, COLUMNS

# Vienot et al. (1999), linear sRGB coefficients from DaltonLens/libDaltonLens.
VISION = {
    "normal": np.eye(3),
    "deuteranopia": np.array([[.29031, .70969, 0], [.29031, .70969, 0], [-.02197, .02197, 1]]),
    "protanopia": np.array([[.10889, .89111, 0], [.10889, .89111, 0], [.00447, -.00447, 1]]),
}


def lab(rgb):
    """Convert linear sRGB to CIELAB under the D65 reference white."""
    xyz = rgb @ np.array([[.4124564, .2126729, .0193339],
                          [.3575761, .7151522, .1191920],
                          [.1804375, .0721750, .9503041]])
    xyz /= [.95047, 1, 1.08883]
    d = 6 / 29
    x, y, z = np.where(xyz > d**3, np.cbrt(xyz), xyz / (3*d*d) + 4/29).T
    return np.column_stack((116*y - 16, 500*(x-y), 200*(y-z)))


def dominant(image):
    """Count 5-bit RGB bins and suppress nearby antialiasing shades."""
    sample = image.copy()
    sample.thumbnail((1800, 1800), Image.Resampling.NEAREST)
    array = np.asarray(sample)
    pixels = array.reshape(-1, 3)
    # Prefer flat interiors. Edge blends rarely occupy a full 2-by-2 cell.
    bins = array >> 3
    same = np.all(bins[:-1, :-1] == bins[1:, 1:], axis=2)
    same &= np.all(bins[:-1, :-1] == bins[1:, :-1], axis=2)
    same &= np.all(bins[:-1, :-1] == bins[:-1, 1:], axis=2)
    interior = array[:-1, :-1][same]
    if np.count_nonzero(np.ptp(interior, axis=1) >= 30) >= 16:
        pixels = interior
    rgb = pixels[np.ptp(pixels, axis=1) >= 30].astype(np.int32)
    if not len(rgb):
        return np.empty((0, 3))
    keys = (rgb >> 3) @ [1024, 32, 1]
    counts = np.bincount(keys, minlength=32768)
    sums = np.stack([np.bincount(keys, weights=c, minlength=32768) for c in rgb.T], axis=1)
    chosen = []
    for k in counts.argsort()[::-1][:128]:
        if counts[k] < max(4, counts.max() * .012, len(pixels) * .00012):
            break
        color = sums[k] / counts[k]
        if all(np.linalg.norm(color - c) > 42 for c in chosen):
            chosen.append(color)
        if len(chosen) == 10:
            break
    return np.array(chosen).reshape(-1, 3) / 255


def inspect_pixels(image, report):
    rgba = image.convert("RGBA")
    canvas = Image.new("RGB", image.size, "white")
    canvas.paste(rgba, mask=rgba.getchannel("A"))
    w, h = image.size
    rim = np.concatenate([np.asarray(canvas.crop(box)).reshape(-1, 3) for box in
                          [(0, 0, w, 2), (0, h-2, w, h), (0, 0, 2, h), (w-2, 0, w, h)]])
    ink = np.max(abs(rim - np.median(rim, axis=0)), axis=1) > 32
    report["rim_ink_pixels"] = int(ink.sum())
    if ink.any():
        report["warnings"].append("Ink touches the two-pixel rim. Check for clipping.")
    rgb = dominant(canvas)
    linear = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055)**2.4)
    luminance = linear @ [.2126, .7152, .0722]
    colors = ["#%02X%02X%02X" % tuple(row) for row in np.rint(rgb * 255).astype(int)]
    report["colors_luminance"] = dict(zip(colors, luminance.round(4).tolist()))
    views = {name: lab(np.clip(linear @ matrix.T, 0, 1)) for name, matrix in VISION.items()}
    distances = report["pairs"] = []
    for i, j in combinations(range(len(rgb)), 2):
        delta = {k: round(float(np.linalg.norm(v[i] - v[j])), 2) for k, v in views.items()}
        if delta["normal"] < 12:
            continue
        pair = f"{colors[i]} / {colors[j]}"
        gap = round(float(abs(luminance[i] - luminance[j])), 4)
        distances.append(dict(pair=pair, delta_e=delta, luminance_gap=gap))
        issues = [k for k in ("deuteranopia", "protanopia") if delta[k] < 10]
        if gap < .04:
            issues.append("grayscale")
        a, b = sorted((rgb[i], rgb[j]), key=lambda c: c[1] - c[0])
        if a[0] > max(a[1:]) + .2 and b[1] > max(b[0], b[2]) + .15:
            issues.append("red/green clash")
        if issues:
            report["warnings"].append(f"{pair}: check " + ", ".join(issues) + ".")


def typography(spans, unembedded, report, minimum):
    sizes = [round(size, 4) for size, _ in spans]
    fonts = sorted({name.split("+")[-1] for _, name in spans})
    report.update(fonts=fonts, unembedded=sorted(unembedded))
    if not sizes:
        report["warnings"].append("No extractable PDF text. Verify outlined or rasterized labels.")
    else:
        report["font_pt"] = dict(min=min(sizes), median=statistics.median(sizes), max=max(sizes))
        if min(sizes) < minimum:
            report["errors"].append(f"Smallest text is below {minimum:g} pt.")
    if unembedded:
        report["warnings"].append("Unembedded fonts: " + ", ".join(sorted(unembedded)))
    common = ("arial", "helvetica", "dejavusans", "liberationsans", "times", "calibri",
              "nimbussans", "sourcesans", "roboto", "symbol", "verdana", "noto", "aptos")
    unusual = [f for f in fonts if not f.lower().replace(" ", "").startswith(common)]
    if unusual:
        report["warnings"].append("Review uncommon fonts: " + ", ".join(unusual))


def pdf_pages(path):
    """Prefer PyMuPDF. Support installations with pdfplumber and PDFium instead."""
    try:
        import pymupdf
    except ImportError:
        yield from alternate_pdf_pages(path)
        return
    with pymupdf.open(path) as doc:
        for page in doc:
            blocks = page.get_text("dict", flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES)["blocks"]
            spans = [(s["size"], s["font"]) for b in blocks for line in b.get("lines", [])
                     for s in line["spans"] if s["text"].strip()]
            missing = {name for ref, _, kind, name, *_ in page.get_fonts()
                       if kind != "Type3" and (not ref or not doc.extract_font(ref)[3])}
            pix = page.get_pixmap(dpi=150, colorspace=pymupdf.csRGB, alpha=False)
            image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            yield ("PyMuPDF", list(page.mediabox), list(page.cropbox), page.rect.width,
                   page.rect.height, spans, missing, image)


def alternate_pdf_pages(path):
    import pdfplumber
    from pdfminer.pdftypes import resolve1

    with pdfplumber.open(path) as doc:
        for page in doc.pages:
            spans = [(c["size"] if c["upright"] else c["width"], c["fontname"])
                     for c in page.chars if c["text"].strip()]
            missing = set()
            for ref in resolve1(page.page_obj.resources.get("Font", {})).values():
                font = resolve1(ref)
                for child in resolve1(font.get("DescendantFonts", [font])):
                    entry = resolve1(child)
                    desc = resolve1(entry.get("FontDescriptor", {}))
                    if not any(k in desc for k in ("FontFile", "FontFile2", "FontFile3", "CharProcs")) and "CharProcs" not in entry:
                        missing.add(str(entry.get("BaseFont", "unknown")))
            box = page.cropbox or page.mediabox
            yield ("pdfplumber/PDFium", page.mediabox, box, box[2]-box[0], box[3]-box[1],
                   spans, missing, page.to_image(resolution=150, antialias=True).original)


def geometry(report, spec, column, width, height):
    if not all(math.isfinite(n) and n > 0 for n in (width, height)):
        raise ValueError("Invalid physical dimensions.")
    if column == "auto":
        column = min(COLUMNS, key=lambda c: abs(width / spec[c] - 1))
    error = width / spec[column] - 1
    report.update(width_mm=round(width, 3), height_mm=round(height, 3),
                  aspect=round(height/width, 4), column=column, target_mm=spec[column],
                  width_error_percent=round(100*error, 2))
    if abs(error) > .08000001:
        report["errors"].append(f"Width outside the 8% tolerance for {column}.")
    if height > spec["max_height"] + .001:
        report["errors"].append(f"Height exceeds {spec['max_height']} mm.")


def svg_length(value):
    units = {"mm": 1, "cm": 10, "in": 25.4, "pt": 25.4/72, "pc": 25.4/6,
             "px": 25.4/96, "": 25.4/96, "q": .25}
    match = re.fullmatch(r"([+\d.eE-]+)\s*([a-z]*)", value.strip())
    if match and match[2] in units:
        return float(match[1]) * units[match[2]]


def inspect_svg(path, report, spec, column):
    root = ET.parse(path).getroot()
    if root.tag.split("}")[-1] != "svg":
        raise ValueError("Expected an SVG root element.")
    w, h = [svg_length(root.get(k, "")) for k in ("width", "height")]
    if "viewBox" in root.attrib:
        view = list(map(float, re.split(r"[,\s]+", root.get("viewBox").strip())))
        if len(view) != 4 or min(view[2:]) <= 0 or not all(map(math.isfinite, view)):
            raise ValueError("Invalid SVG viewBox.")
        report["viewBox"] = view
        ratio = view[3] / view[2]
        report["aspect"] = round(ratio, 4)
        if w is None and h is not None:
            w = h / ratio
        if h is None and w is not None:
            h = w * ratio
    if w is None or h is None:
        report["warnings"].append("SVG physical dimensions unavailable.")
    else:
        geometry(report, spec, column, w, h)
    report["scope"] = "SVG geometry only"


def inspect_raster(path, report, spec, column):
    with Image.open(path) as image:
        w, h = image.size
        report.update(pixels=[w, h], aspect=round(h/w, 4))
        dpi = image.info.get("dpi")
        if image.format == "TIFF":
            tags = image.tag_v2
            if 282 not in tags or 283 not in tags or tags.get(296, 2) not in (2, 3):
                dpi = None
            else:
                dpi = [float(tags[i]) * (2.54 if tags.get(296) == 3 else 1) for i in (282, 283)]
        if not dpi or min(dpi) <= 0:
            report["warnings"].append("Missing DPI metadata. Physical size cannot be verified.")
        else:
            report["dpi"] = [round(float(n), 2) for n in dpi]
            # PNG encodes integer pixels per meter, rounding by up to 0.0127 DPI.
            if min(dpi) + .013 < spec["dpi"]:
                report["errors"].append(f"Resolution below {spec['dpi']} DPI.")
            geometry(report, spec, column, w*25.4/dpi[0], h*25.4/dpi[1])
        inspect_pixels(image, report)


def audit(path, journal="lancet", column="auto"):
    path = Path(path)
    spec = JOURNAL_SPECS[journal]
    pages = []

    def new_page():
        report = dict(page=len(pages)+1, errors=[], warnings=[])
        pages.append(report)
        return report

    suffix = path.suffix.lower()
    if suffix == ".pdf":
        for backend, media, crop, w, h, spans, missing, image in pdf_pages(path):
            report = new_page()
            report.update(backend=backend, media_box_pt=media, crop_box_pt=crop)
            geometry(report, spec, column, w*25.4/72, h*25.4/72)
            typography(spans, missing, report, spec["min_font_pt"])
            inspect_pixels(image, report)
        if not pages:
            raise ValueError("No PDF pages found.")
    elif suffix == ".svg":
        inspect_svg(path, new_page(), spec, column)
    elif suffix in (".jpg", ".jpeg", ".tif", ".tiff", ".png"):
        inspect_raster(path, new_page(), spec, column)
    else:
        raise ValueError("Unsupported file extension.")
    errors = sum(len(p["errors"]) for p in pages)
    warnings = sum(len(p["warnings"]) for p in pages)
    return dict(file=str(path), journal=journal, pages=pages,
                score=max(0, 100-25*errors-10*warnings),
                status="FAIL" if errors else "WARN" if warnings else "PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figure_path", type=Path)
    parser.add_argument("--journal", choices=JOURNAL_SPECS, default="lancet")
    parser.add_argument("--column", choices=(*COLUMNS, "auto"), default="auto")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on any finding")
    args = parser.parse_args()
    try:
        result = audit(args.figure_path, args.journal, args.column)
    except Exception as exc:
        error = {"status": "FAIL", "score": 0, "error": str(exc)}
        print(json.dumps(error) if args.json else f"FAIL  0/100  {exc}")
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"{args.figure_path.name}  |  {args.journal}  |  {result['status']}  {result['score']}/100")
        for page in result["pages"]:
            for key, value in page.items():
                if key == "pairs":
                    for pair in value:
                        print(f"{pair['pair']:22} | Delta E {pair['delta_e']}  luminance gap {pair['luminance_gap']}")
                elif key in ("warnings", "errors"):
                    for message in value:
                        print(f"{key.upper():22} | {message}")
                else:
                    print(f"{key.replace('_', ' ').capitalize():22} | {value}")
    return int(args.strict and result["status"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
