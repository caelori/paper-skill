"""Check caption numbering, body references, and caption self-containment."""

import re
import sys

if __package__:
    from .style_metrics import WORD, draft_parser, manuscript_lines, metrics, run
else:
    from style_metrics import WORD, draft_parser, manuscript_lines, metrics, run

LABEL = re.compile(r"\b(fig(?:ure)?s?\.?|tables?)\s+(\d+)(?:[a-z])?\b", re.I)
NOTE = re.compile(r"^(?:notes?|abbreviations?|acronyms?|key)\s*[.:–—-]", re.I)
ACRONYM = re.compile(r"\b[A-Z]{2,}[A-Z0-9-]*\b")
MORE = re.compile(r"\s*(,?\s*(?:and|or)|,|[-–—])\s*(\d+)[a-z]?\b", re.I)


def label(match):
    return ("Table" if match[1].lower().startswith("t") else "Figure", int(match[2]))


def caption(line):
    """Use a paragraph-initial delimited label or a standalone label."""
    clean = line.strip("# *_")
    match = LABEL.match(clean)
    if not match:
        return None
    tail = clean[match.end():].lstrip("*_ ")
    if tail and tail[0] not in ".:|–—-":
        return None
    return label(match), tail.lstrip(".:|–—- *_")


def references(line):
    for match in LABEL.finditer(line):
        kind, number = label(match)
        yield kind, number
        pos = match.end()
        while extra := MORE.match(line, pos):
            target = int(extra[2])
            if extra[1].strip() in ("-", "–", "—") and number < target <= number + 1000:
                for value in range(number + 1, target):
                    yield kind, value
            yield kind, target
            pos, number = extra.end(), target


def analyze(args):
    data = metrics()
    benchmarks = {kind: data["visuals"][kind.lower()]["caption_words"] for kind in ("Figure", "Table")}
    lines = manuscript_lines(args.manuscript.read_text("utf-8-sig"))
    definitions, mentions, findings = [], [], []
    defined, cited = {}, set()

    def flag(code, key, line, detail, severity="error"):
        findings.append(dict(code=code, visual=f"{key[0]} {key[1]}", line=line,
                             detail=detail, severity=severity))

    i = 0
    while i < len(lines):
        line, n = lines[i], i + 1
        i += 1
        parsed = caption(line)
        if not parsed:
            for key in references(line):
                cited.add(key)
                mentions.append(dict(visual=f"{key[0]} {key[1]}", line=n))
            continue
        key, title = parsed
        note = ""
        while i < len(lines) and lines[i] and not caption(lines[i]):
            continuation = lines[i].strip("*_ ")
            if NOTE.match(continuation):
                note += " " + continuation
            elif LABEL.search(continuation):
                break
            elif note:
                note += " " + continuation
            else:
                title = (title + " " + continuation).strip()
            i += 1
        j = i
        while j < len(lines) and not lines[j]:
            j += 1
        if j < len(lines) and NOTE.match(lines[j].strip("*_ ")):
            note += " " + lines[j]
            i = j + 1
        inline_note = re.search(r"\s+(?=(?:notes?|abbreviations?|acronyms?|key)\s*[.:–—-])", title, re.I)
        if inline_note:
            note = title[inline_note.end():] + " " + note
            title = title[:inline_note.start()]
        size = len(WORD.findall(title))
        definitions.append(dict(visual=f"{key[0]} {key[1]}", line=n, words=size, caption=title, note=note.strip()))
        if key in defined:
            flag("duplicate", key, n, f"Already defined on line {defined[key]}.")
        defined[key] = n
        if size < 6:
            flag("terse_caption", key, n, f"Only {size} words. Specify population, measure and comparison.", "warning")
        unexplained = []
        for token in sorted(set(ACRONYM.findall(title))):
            if (not re.search(r"\b" + re.escape(token) + r"\b", note)
                    and not re.search(r"(?:\w+\s+){2,}\(" + re.escape(token) + r"\)", title)
                    and not re.search(r"\b" + re.escape(token) + r"\s*\([a-zA-Z ]{4,}\)", title)):
                unexplained.append(token)
        if unexplained:
            flag("missing_abbreviation_note", key, n, "Define " + ", ".join(unexplained) + " in the caption or a note.", "warning")

    for key, line in defined.items():
        if key not in cited:
            flag("orphan", key, line, "Add a body reference.")
    for item in mentions:
        kind, number = item["visual"].split()
        key = kind, int(number)
        if key not in defined:
            flag("dangling", key, item["line"], "No matching caption.")
    for kind in benchmarks:
        previous = 0
        for key in sorted(k for k in defined if k[0] == kind):
            number = key[1]
            if number != previous + 1:
                missing = f"{previous + 1}" if number == previous + 2 else f"{previous + 1}-{number - 1}"
                flag("numbering_gap", key, defined[key], "Numbering starts at 1." if not number else f"Missing {kind} {missing}.")
            previous = number
        sequence = [key for key in defined if key[0] == kind]
        for before, after in zip(sequence, sequence[1:]):
            if after < before:
                flag("out_of_order", after, defined[after], f"Caption follows {kind} {before[1]}.")
    errors = sum(f["severity"] == "error" for f in findings)
    return dict(benchmarks=benchmarks, captions=definitions, references=mentions,
                errors=errors, warnings=len(findings) - errors, findings=findings), errors > 0


def render(report):
    rows = [f"{len(report['captions'])} captions | {len(report['references'])} references | "
            f"{report['errors']} errors | {report['warnings']} warnings"]
    for kind, ref in report["benchmarks"].items():
        rows.append(f"{kind} caption words: median {ref['median']:g}, IQR {ref['q1']:g}-{ref['q3']:g}")
    rows.extend(f"Line {c['line']} {c['visual']} | {c['words']} words" for c in report["captions"])
    rows.extend(f"{i['severity']} line {i['line']} {i['visual']} [{i['code']}] {i['detail']}" for i in report["findings"])
    return "\n".join(rows)


if __name__ == "__main__":
    sys.exit(run(draft_parser(__doc__), analyze, render))
