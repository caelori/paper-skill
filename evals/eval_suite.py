"""Run offline regression checks through the repository's command-line interfaces."""

import argparse
from importlib.util import find_spec
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import zlib


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "evals" / "fixtures"
GOOD = FIXTURES / "good_epb_review_excerpt.md"
FLAWED = FIXTURES / "flawed_ai_slop_excerpt.md"


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def cli(script, *args, expected=0, structured=True, env=None, python=sys.executable):
    command = [python, "-B", "-X", "utf8", ROOT / "scripts" / f"{script}.py", *args]
    if structured:
        command.append("--json")
    result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True,
                            encoding="utf-8", timeout=120)
    if result.returncode != expected:
        detail = (result.stderr or result.stdout).strip()[-500:]
        raise RuntimeError(f"{script} exited {result.returncode}, expected {expected}. {detail}")
    return json.loads(result.stdout) if structured else result.stdout


def style():
    good, bad = [cli("style_metrics", path) for path in (GOOD, FLAWED)]
    scores = [report["readiness_score"] for report in (good, bad)]
    counts = [sum(f["code"] == "cliche" for f in r["findings"]) for r in (good, bad)]
    detail = f"readiness {scores[0]} vs {scores[1]}, cliches {counts[0]} vs {counts[1]}"
    require(scores[0] - scores[1] >= 20 and counts[0] == 0 and counts[1] >= 4, detail)
    return detail


def evidence():
    good = cli("check_evidence_alignment", "--corpus-check", GOOD)
    bad = cli("check_evidence_alignment", "--corpus-check", FLAWED, expected=1)
    s = good["summary"]
    require(s["corpus_checked"] and s["identifiers_checked"] >= 8 and not good["findings"]
            and s["missing"] == s["invalid"] == 0 and s["claims"] == s["cited"] > 0, s)
    missing = sum(f["code"] == "uncited_quantitative" for f in bad["findings"])
    require(missing > 0, bad["summary"])
    return f"0 invalid citations, uncited quantitative claims 0 vs {missing}"


def captions():
    good = cli("check_figures_tables", GOOD)
    bad = cli("check_figures_tables", FLAWED, expected=1)
    for field in ("captions", "references"):
        require({item["visual"] for item in good[field]} == {"Figure 1", "Table 1"}, field)
    require(not good["findings"], good["findings"])
    defects = {(f["code"], f["visual"]) for f in bad["findings"]}
    require({("dangling", "Figure 3"), ("orphan", "Table 2"),
             ("terse_caption", "Table 2")} <= defects, bad["findings"])
    return "2 matched visuals, dangling Figure 3, orphan and terse Table 2"


def citations():
    report = cli("verify_citations_live", "--offline-corpus-only", GOOD)
    rows = report["records"]
    identifiers = {row["identifier"] for row in rows}
    require(report["status"] == "PASS" and report["live_dois"] == 0
            and all(row["status"] == "PASS" for row in rows)
            and all(sum(i.startswith(prefix) for i in identifiers) == 4
                    for prefix in ("EPB-", "10.")), f"{report['status']}, {len(rows)} records")
    return f"{len(identifiers)}/{len(identifiers)} identifiers verified offline"


def control_png(path):
    """Encode two pure red and green bars on white at 96 dots per inch."""
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    white = bytes.fromhex("ffffff")
    blank = b"\0" + white * 288
    bars = (b"\0" + white * 24 + bytes.fromhex("ff0000") * 108 + white * 24
            + bytes.fromhex("00ff00") * 108 + white * 24)
    pixels_per_metre = round(96 / 0.0254)
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 288, 192, 8, 2, 0, 0, 0))
        + chunk(b"pHYs", struct.pack(">IIB", pixels_per_metre, pixels_per_metre, 1))
        + chunk(b"IDAT", zlib.compress(blank * 24 + bars * 144 + blank * 24))
        + chunk(b"IEND", b"")
    )


def pdf_python():
    """Allow a separate interpreter for the figure checker's PDF libraries."""
    if os.environ.get("EPB_PDF_PYTHON"):
        return os.environ["EPB_PDF_PYTHON"]
    if find_spec("pymupdf") or (find_spec("pdfplumber") and find_spec("pypdfium2")):
        return sys.executable
    # Windows installations can provide PDF libraries in the bundled runtime.
    marker = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/selected-framework"
    if os.name == "nt" and marker.is_file():
        package = Path(marker.read_text(encoding="utf-8").strip()).resolve()
        apps = Path(os.environ["ProgramFiles"]) / "WindowsApps"
        python = package / "dependencies/python/python.exe"
        if package.parent == apps and package.name.startswith("OpenAI.CodexPrimaryRuntime.") and python.is_file():
            return python
    return sys.executable


def demo(directory, env, scores):
    cli("epb_pub_theme", "--demo-out", directory, structured=False, env=env)
    for suffix in ("png", "pdf"):
        path = directory / f"epb_demo.{suffix}"
        python = pdf_python() if suffix == "pdf" else sys.executable
        report = cli("check_figure_spec", path, "--journal", "lancet", env=env, python=python)
        scores[suffix] = report["score"]
        require(report["status"] == "PASS" and report["score"] >= 90,
                f"{suffix} {report['status']} {report['score']}/100")
    return f"PDF {scores['pdf']}/100, PNG {scores['png']}/100"


def negative_control(directory, env, scores):
    path = directory / "control.png"
    control_png(path)
    report = cli("check_figure_spec", path, "--journal", "lancet", env=env)
    page = report["pages"][0]
    flags = []
    if any("DPI" in message for message in page["errors"]):
        flags.append("DPI failure")
    if any("red/green" in message for message in page["warnings"]):
        flags.append("red/green warning")
    require(flags, "No resolution or colour defect detected")
    require("png" in scores, "Demo PNG score unavailable for comparison")
    require(scores["png"] - report["score"] >= 20, f"Control scored {report['score']}/100")
    return f"{report['score']}/100, " + ", ".join(flags)


def transitions():
    output = cli("codex_quota_orchestrator", "selftest", structured=False)
    lines = [line for line in output.splitlines() if line.strip()]
    require(len(lines) == 5 and all(line.startswith("PASS ") for line in lines), output)
    return "5/5 transitions passed"


def manifest():
    data = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    names = (
        "topic-entry-and-gap-framing", "section-and-paragraph-architecture",
        "surface-language-and-academic-register", "argumentation-and-evidence-synthesis",
        "interpretation-boundaries-and-limitations", "figure-table-and-visual-synergy",
        "biostat-and-epi-methodological-rigor", "peer-review-audit-and-revision-defense",
        "scientific-plotting-and-visual-design",
    )
    expected = ["./SKILL.md"] + [f"./skills/{i:02}-{name}" for i, name in enumerate(names, 1)]
    require(data["name"] == "epb-paper-skill" and sorted(data["skills"]) == sorted(expected),
            "Unexpected plugin name or skill declarations")
    for entry in expected:
        path = ROOT / entry
        descriptor = path if path.name == "SKILL.md" else path / "SKILL.md"
        require(descriptor.is_file(), f"Missing {descriptor.relative_to(ROOT)}")
    return "root SKILL.md and 9 skills declared"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Emit a single JSON report.")
    args = parser.parse_args()
    results = []

    def check(name, function, *params):
        try:
            detail = function(*params)
        except Exception as exc:
            results.append(dict(name=name, status="FAIL", detail=f"{type(exc).__name__}: {exc}"))
        else:
            results.append(dict(name=name, status="PASS", detail=detail))

    check("Manuscript style", style)
    check("Evidence alignment", evidence)
    check("Figures and tables", captions)
    check("Corpus citations", citations)
    temp = tempfile.TemporaryDirectory(prefix="epb-eval-")
    try:
        directory = Path(temp.name)
        env = dict(os.environ, MPLBACKEND="Agg", MPLCONFIGDIR=str(directory / "mpl"))
        scores = {}
        check("Lancet demo", demo, directory, env, scores)
        check("96 DPI control", negative_control, directory, env, scores)
    finally:
        temp.cleanup()
    check("Quota selftest", transitions)
    check("Plugin manifest", manifest)

    passed = sum(row["status"] == "PASS" for row in results)
    total = len(results)
    if args.json:
        print(json.dumps(dict(passed=passed, total=total, checks=results), indent=2))
    else:
        for row in results:
            print(f"{row['status']}  {row['name']:<18}  {row['detail']}")
        print(f"{passed}/{total} checks passed")
    return int(passed != total)


if __name__ == "__main__":
    sys.exit(main())
