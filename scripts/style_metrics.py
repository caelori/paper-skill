"""Measure review prose against the repository's pooled language benchmarks."""

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "distillation"
SUBTYPES = {
    "systematic": "systematic_review_meta_analysis",
    "narrative": "narrative_or_commission_review",
    "methods": "methodological_tutorial_or_framework",
    "scoping": "scoping_review",
    "umbrella": "umbrella_review",
    "nma": "network_meta_analysis",
}
WORD = re.compile(r"[^\W_]+(?:['’‐‑-][^\W_]+)*")
NUMERIC = r"\[\s*\d+(?:\s*[,;–—-]\s*\d+)*\s*\]"
AUTHOR = (r"\([A-ZÀ-ÖØ-Þ][^\W\d_]*(?:[’'&.,\s-]+[^\W\d_]+\.?)*"
          r"(?:,\s*|\s+)(?:19|20)\d{2}[a-z]?(?:;[^()]+)?\)")
CITATION = re.compile(NUMERIC + "|" + AUTHOR + r"|\[(?:EPB-\d+|TODO)[^\]]*\]", re.I)
CAPTION = re.compile(r"^(?:fig(?:ure)?\.?|table)\s+\d+\b(?:\s*[.:|–—-]|\s*$)", re.I)


def metrics():
    return json.loads((DATA / "corpus_quantitative_metrics.json").read_text("utf-8-sig"))


def manuscript_lines(text):
    """Return a position-preserving body, retaining captions and section boundaries."""
    lines = text.splitlines()
    result = [""] * len(lines)
    start = 0
    if lines and lines[0].strip() == "---":
        for i, line in enumerate(lines[1:], 1):
            if line.strip() in ("---", "..."):
                start = i + 1
                break
    fence = None
    references = table = pipe_table = False
    for i in range(start, len(lines)):
        line = lines[i].strip()
        if fence:
            if re.fullmatch(fence[0] + "{%d,}" % len(fence), line):
                fence = None
            continue
        opening = re.match(r"[\x60]{3,}|~{3,}", line)
        if opening:
            fence = opening[0]
            continue
        if re.search(r"<!--\s*(?:end[ _:-]*)?references(?:[ _:-]*(?:start|end))?\s*-->", line, re.I):
            references = "end" not in line.lower()
            continue
        if references:
            continue
        clean = re.sub(r"^#{1,6}\s+", "", line).strip("*_ #")
        if re.fullmatch(r"(?:\d+\.?\s+)?(?:references|bibliography|works cited|literature cited):?", clean, re.I):
            break
        if re.match(r"<table\b", line, re.I):
            table = True
        if table:
            table = "</table>" not in line.lower()
            continue
        if "|" not in line:
            pipe_table = False
        elif i + 1 < len(lines) and re.fullmatch(
            r"\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)+", lines[i + 1].strip("| ")
        ):
            pipe_table = True
        if pipe_table or line.startswith("|"):
            continue
        if line.startswith("#") and not CAPTION.match(clean):
            continue
        result[i] = re.sub(r"[*_]", "", clean) if CAPTION.match(clean) else line
    return result


def sentences(lines):
    """Yield (source line, sentence), joining soft wraps but respecting paragraphs."""
    block = []
    for number, line in enumerate([*lines, ""], 1):
        if block and (not line or re.match(r"(?:[-+*]|\d+[.)])\s", line) or CAPTION.match(line)):
            paragraph = "\n".join(block)
            offset = 0
            for boundary in re.finditer(r"""[.!?]["'’”)]*(?=\s|$)|\Z""", paragraph):
                end = boundary.end()
                part = paragraph[offset:end]
                if end < len(paragraph) and re.search(
                    r"\b(?:figs?|dr|prof|vs|al|e\.g|i\.e|no)\.$", part, re.I
                ):
                    continue
                if part.strip():
                    yield first + paragraph.count("\n", 0, offset), part
                offset = end
                while offset < len(paragraph) and paragraph[offset].isspace():
                    offset += 1
            block = []
        if line:
            if not block:
                first = number
            block.append(line)


def run(parser, analyze, render):
    """Shared CLI contract. Exit 2 indicates an input or configuration error."""
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    args = parser.parse_args()
    try:
        report, failed = analyze(args)
        print(json.dumps(report, indent=2, allow_nan=False) if args.json else render(report))
        return int(failed)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ZeroDivisionError) as exc:
        message = f"Cannot complete analysis ({type(exc).__name__}): {exc}"
        print(json.dumps({"error": message}) if args.json else message,
              file=sys.stdout if args.json else sys.stderr)
        return 2


def draft_parser(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("manuscript", type=Path, help="UTF-8 Markdown or plain text file.")
    return parser


ADVICE = {
    "delve": "Use 'examine' and name the question.",
    "tapestry": "List the interacting factors.",
    "testament": "State which finding supports the interpretation.",
    "landscape": "Name the evidence base or setting if the use is figurative.",
    "groundbreaking": "Describe the difference from prior studies.",
    "game-changer": "Report the absolute change in the outcome.",
    "revolutionize": "Specify which practice may change and why.",
    "paradigm shift": "Name the previous and proposed models.",
    "unprecedented": "Give a dated comparison with earlier estimates.",
    "pivotal": "Specify the role in the analysis.",
    "paramount": "State the priority and its rationale.",
    "underscore": "Use 'suggest' and identify the supporting estimate.",
    "underscores": "Use 'suggests' and identify the supporting estimate.",
    ", highlighting": "Start a sentence with 'These estimates suggest ...'.",
    ", underscoring": "Start a sentence with 'This finding suggests ...'.",
    ", paving the way": "State a specific next study in a new sentence.",
    ", shedding light on": "Describe the observed relationship in a new sentence.",
    "in today's rapidly evolving": "Open with the setting and study period.",
}


def lexicon(terms):
    patterns = []
    for term in terms:
        pattern = re.escape(term).replace(r"\ ", r"\s+").replace("'", "['’]")
        if term == "game-changer":
            pattern = r"game[-‐‑\s]+changer"
        if term == "revolutionize":
            pattern = "revolutioni[sz]e"
        patterns.append(pattern if term.startswith(",") else r"(?<!\w)" + pattern)
    return re.compile(r"(?:" + "|".join(patterns) + r")(?!\w)", re.I)


def analyze(args):
    data = metrics()
    language = data["language"]
    markers = language["markers"]
    baseline = language["sentence_words"]
    expected = {key: value["per_1000_words"] for key, value in markers.items()}
    if args.subtype:
        expected["first_person"] = data["review_subtypes"][SUBTYPES[args.subtype]]["voice"]["we_per_1000"]
    patterns = {k: lexicon(v["terms"]) for k, v in markers.items()}
    hype = lexicon(dict.fromkeys([*markers["hype_audit"]["terms"], *ADVICE]))
    lines = manuscript_lines(args.manuscript.read_text("utf-8-sig"))
    issues, lengths = [], []
    counts = dict.fromkeys(patterns, 0)

    def flag(code, line, suggestion):
        issues.append(dict(code=code, line=line, suggestion=suggestion))

    for number, raw in sentences(lines):
        prose = re.sub(r"\]\([^)\n]*\)", "]", raw)
        prose = re.sub(r"(?:https?://|(?:doi:\s*)?10\.\d{4,9}/)\S+", "", prose, flags=re.I)
        prose = CITATION.sub(lambda m: "\n" * m[0].count("\n"), prose)
        size = len(WORD.findall(prose))
        if not size:
            continue
        lengths.append(size)
        if size > 45:
            flag("long_sentence", number, f"Split this {size}-word sentence at a change of claim.")
        for key, pattern in patterns.items():
            counts[key] += len(pattern.findall(prose))
        for match in hype.finditer(prose):
            key = " ".join(match[0].lower().replace("’", "'").split()).replace("revolutionise", "revolutionize")
            if key.startswith("game"):
                key = "game-changer"
            start = match.start() + (len(match[0]) - len(match[0].lstrip(", \n\t")))
            flag("cliche", number + prose.count("\n", 0, start),
                 f"'{key}': " + ADVICE.get(key, "Use a precise description of the result."))
        for clause in re.finditer(r"[^;]+", prose):
            causal = re.search(r"\b(?:causes?|caused|leads? to|led to|results? in|increases?|reduces?|mitigates?|prevents?)\b", clause[0], re.I)
            causal = patterns["causal"].search(clause[0]) or causal
            if causal and not patterns["hedges"].search(clause[0]) and not re.search(
                r"\b(?:not|no|cannot|randomi[sz]ed trial|RCT)\b", clause[0], re.I
            ):
                flag("unhedged_causal", number + prose.count("\n", 0, clause.start() + causal.start()),
                     f"Check '{causal[0]}'. For observational evidence use 'was associated with' and give the estimate.")

    words = sum(lengths)
    rates = {k: round(1000 * n / words, 4) if words else None for k, n in counts.items()}
    stats = dict(count=len(lengths), median=None, mean=None, q1=None, q3=None, maximum=None)
    if words:
        q1, median, q3 = statistics.quantiles(lengths, method="inclusive") if len(lengths) > 1 else lengths * 3
        stats.update(median=median, mean=round(statistics.mean(lengths), 2), q1=q1, q3=q3, maximum=max(lengths))
        if len(lengths) >= 5 and q3 - q1 < baseline["iqr"] / 4:
            flag("monotonous", None, "Vary sentence length by separating findings from qualifications.")
        if not baseline["q1"] <= median <= baseline["q3"]:
            flag("sentence_median", None, "Review sentence length against the corpus interquartile range.")
        if counts["hedges"] * 1000 < words:
            flag("under_hedged", None, "Qualify uncertain estimates and observational interpretations.")
        elif counts["hedges"] * 1000 > 8 * words:
            flag("over_hedged", None, "Remove redundant qualifiers but retain uncertainty intervals.")
    else:
        flag("empty", None, "Supply manuscript prose.")
    ratio = counts["associational"] / counts["causal"] if counts["causal"] else None
    score = max(0, 100 - sum(15 if i["code"] == "unhedged_causal" else 5 for i in issues)) if words else 0
    report = dict(word_count=words, sentence_words=stats, subtype=args.subtype or "pooled",
                  counts=counts, per_1000_words=rates, associational_to_causal=ratio,
                  baseline=dict(sentence_words=baseline, per_1000_words=expected,
                                associational_to_causal=round(expected["associational"] / expected["causal"], 4)),
                  readiness_score=score, findings=issues)
    return report, args.strict and bool(issues)


def render(report):
    stats, base = report["sentence_words"], report["baseline"]
    ref = base["sentence_words"]
    rows = [f"Readiness: {report['readiness_score']}/100 | {report['word_count']} words | {stats['count']} sentences",
            f"Sentence median {stats['median']} (IQR {stats['q1']}-{stats['q3']}) | corpus {ref['median']} ({ref['q1']}-{ref['q3']})",
            f"Markers per 1,000 words | draft | corpus (we: {report['subtype']})"]
    for key, rate in report["per_1000_words"].items():
        rows.append(f"{key} | {rate} | {base['per_1000_words'][key]}")
    rows.append(f"Association/causation | {report['associational_to_causal'] if report['counts']['causal'] else 'undefined'} | {base['associational_to_causal']}")
    rows.extend(f"Line {i['line'] or '-'} [{i['code']}] {i['suggestion']}" for i in report["findings"])
    return "\n".join(rows)


if __name__ == "__main__":
    cli = draft_parser(__doc__)
    cli.add_argument("--subtype", choices=SUBTYPES)
    cli.add_argument("--strict", action="store_true", help="Exit 1 on any style finding.")
    sys.exit(run(cli, analyze, render))
