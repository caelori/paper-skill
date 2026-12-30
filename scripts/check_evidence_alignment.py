"""Audit sentence-level evidence markers and verify corpus identifiers."""

import json
import re
import sys
from urllib.parse import unquote

if __package__:
    from .style_metrics import AUTHOR, DATA, NUMERIC, draft_parser, manuscript_lines, run, sentences
else:
    from style_metrics import AUTHOR, DATA, NUMERIC, draft_parser, manuscript_lines, run, sentences

IDENTIFIER = re.compile(
    r"(?<![A-Za-z0-9])(?:EPB-(?:\d+[A-Za-z]*|X{3})(?![A-Za-z0-9])|10\.\d{4,9}/[^\s<>\"'\[\]{}|,;*\\]+)", re.I
)
QUANT = re.compile(
    r"\d\s*(?:%|(?i:percent|per cent)\b)|\bI\s*(?:²|\^?2)\b"
    r"|\b(?:OR|RR|HR|SMD|CI|aOR|aHR|aRR)\b(?=[^.!?;\n]{0,30}\d)"
    r"|\b(?i:p(?:[- ]?value)?|or|rr|hr|smd|ci|i\s*\^?2)\s*[=<>≤≥:~]+\s*[-−+]?(?=\d|\.\d)"
    r"|\b(?i:odds ratio|risk ratio|hazard ratio|confidence interval|standardized mean difference)\b(?=[^.!?;]{0,30}\d)"
)
STRONG = re.compile(r"\b(?:significantly|consistently|demonstrates?|proves?|reduces?|increases?)\b", re.I)
INLINE = re.compile(NUMERIC + "|" + AUTHOR + r"|\[EPB-\d{3}\b[^\]]*\]", re.I)
TODO = re.compile(r"\[TODO\]")
TODO_LIKE = re.compile(r"\[\s*TODO\b[^\]\n]*(?:\]|$)|\bTODO\b\]?", re.I)


def identifiers(text):
    """Preserve balanced DOI suffixes, removing only external delimiters."""
    for match in IDENTIFIER.finditer(text):
        value = unquote(match[0]).rstrip(".:!?\x60")
        while value.endswith(")") and value.count(")") > value.count("("):
            value = value[:-1].rstrip(".:")
        yield value.upper() if value.lower().startswith("epb-") else value.lower()


def load_index(path=None):
    records = {}
    with (path or DATA / "distillation_index.jsonl").open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            record = json.loads(line)
            key, doi = record["corpus_id"], record["doi"].lower()
            if (not re.fullmatch(r"EPB-\d{3}", key) or key in records
                    or not re.fullmatch(r"10\.\d{4,9}/\S+", doi)):
                raise ValueError(f"Invalid or duplicate index record at line {number}")
            records[key] = doi
    if not records:
        raise ValueError("The corpus index is empty.")
    return records


def citation_errors(line, index, known):
    """Check membership and explicit paired exemplar citations."""
    for token in identifiers(line):
        if token not in known:
            yield "unknown_identifier", token
    for group in re.findall(r"\[([^\[\]]+)\]", line):
        tokens = list(identifiers(group))
        ids = [t for t in tokens if t in index]
        dois = [t for t in tokens if t.startswith("10.") and t in known]
        if len(ids) == len(dois) == 1 and index[ids[0]] != dois[0]:
            yield "mismatched_citation", f"{ids[0]} / {dois[0]}"


def analyze(args):
    text = args.manuscript.read_text("utf-8-sig")
    lines = manuscript_lines(text)
    claims, issues, inventory = [], [], []
    checked = 0
    check = args.corpus_check or bool(IDENTIFIER.search(text))
    if check:
        index = load_index()
        known = set(index) | set(index.values())
        for n, line in enumerate(text.splitlines(), 1):
            checked += sum(1 for _ in identifiers(line))
            for code, token in citation_errors(line, index, known):
                issues.append(dict(line=n, severity="high", code=code, detail=token))
    for n, sentence in sentences(lines):
        markers = list(TODO_LIKE.finditer(sentence))
        valid = list(TODO.finditer(sentence))
        for marker in markers:
            line = n + sentence.count("\n", 0, marker.start())
            if not TODO.fullmatch(marker[0]):
                issues.append(dict(line=line, severity="high", code="malformed_todo",
                                   detail="Use the exact marker [TODO]."))
        content = INLINE.sub(" ", IDENTIFIER.sub(" ", sentence))
        types = [label for label, regex in (("quantitative", QUANT), ("synthesis", STRONG))
                 if regex.search(content)]
        for marker in valid:
            line = n + sentence.count("\n", 0, marker.start())
            inventory.append(dict(line=line, claim=len(claims) + 1 if types else None))
            if not types or marker is not valid[0]:
                issues.append(dict(line=line, severity="warning", code="orphan_todo" if not types else "duplicate_todo",
                                   detail="Check the claim linked to this marker."))
        if not types:
            continue
        evidence = INLINE.findall(sentence)
        tokens = list(identifiers(sentence))
        evidence.extend(t for t in tokens if t.startswith("10."))
        status = "pending" if valid else "cited" if evidence else "missing"
        if tokens and any(citation_errors(sentence, index, known)):
            status = "invalid"
            if not any(i["severity"] == "high" and n <= i["line"] <= n + sentence.count("\n")
                       and i["code"] in ("unknown_identifier", "mismatched_citation") for i in issues):
                issues.append(dict(line=n, severity="high", code="mismatched_citation",
                                   detail="The citation does not match its indexed DOI."))
        if status == "missing":
            issues.append(dict(line=n, severity="high", code="uncited_" + types[0],
                               detail="Add a citation or [TODO] within the sentence."))
        claims.append(dict(line=n, types=types, claim=" ".join(sentence.split()),
                           evidence=evidence, status=status))
    summary = {key: sum(c["status"] == key for c in claims)
               for key in ("cited", "pending", "missing", "invalid")}
    summary.update(claims=len(claims), high_severity=sum(i["severity"] == "high" for i in issues),
                   identifiers_checked=checked, corpus_checked=check, todos=len(inventory))
    return dict(summary=summary, claims=claims, todos=inventory, findings=issues), summary["high_severity"] > 0


def render(report):
    rows = ["Claim-Evidence Alignment Table", "Line | Type | Status | Evidence | Claim"]
    for item in report["claims"]:
        rows.append(f"{item['line']} | {', '.join(item['types'])} | {item['status']} | "
                    f"{', '.join(item['evidence']) or '-'} | {item['claim']}")
    rows.append(" | ".join(f"{k}: {v}" for k, v in report["summary"].items()))
    rows.extend(f"[TODO] line {t['line']} | claim {t['claim'] or 'unassigned'}" for t in report["todos"])
    rows.extend(f"{i['severity']} line {i['line']} [{i['code']}] {i['detail']}" for i in report["findings"])
    return "\n".join(rows)


if __name__ == "__main__":
    cli = draft_parser(__doc__)
    cli.add_argument("--corpus-check", action="store_true", help="Load the index even without corpus markers.")
    sys.exit(run(cli, analyze, render))
