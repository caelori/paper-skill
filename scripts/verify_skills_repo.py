"""Validate repository content, corpus links, domain dossiers and Python sources."""

import argparse
import json
import py_compile
import re
import sys
import tempfile
from pathlib import Path

if __package__:
    from .check_evidence_alignment import citation_errors, identifiers, load_index
    from .style_metrics import ROOT, run
else:
    from check_evidence_alignment import citation_errors, identifiers, load_index
    from style_metrics import ROOT, run

DIMENSIONS = (
    "topic_entry_and_gap_framing",
    "section_and_paragraph_architecture",
    "surface_language_and_register",
    "argumentation_and_evidence_synthesis",
    "interpretation_boundaries_and_limitations",
    "figure_table_and_visual_synergy",
    "domain_specific_methodological_rigor",
)
CJK = re.compile(
    r"[\u1100-\u11ff\u2e80-\u312f\u3130-\u318f\u31a0-\u31ff\u3400-\u4dbf"
    r"\u4e00-\u9fff\uac00-\ud7af\uf900-\ufaff\uff66-\uff9f\U00020000-\U000323af]"
)
SOURCE_DATA = {
    "distillation/corpus_manifest.json", "distillation/corpus_manifest.csv",
    "distillation/distillation_index.jsonl", "distillation/per_paper_structure.jsonl",
}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def frontmatter(text):
    """Parse the skill contract's YAML block mapping and scalar string fields."""
    lines = text.splitlines()
    end = next((i for i, line in enumerate(lines) if i and line.rstrip() == "---"), None)
    if not lines or lines[0].rstrip() != "---" or end is None:
        raise ValueError("Expected YAML frontmatter between two --- lines.")
    fields = {}
    key = None
    for n, line in enumerate(lines[1:end], 2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("\t"):
            raise ValueError(f"Tab indentation on line {n}.")
        if line.startswith(" ") and key:
            fields[key].append(line.strip())
            continue
        pair = re.fullmatch(r"([\w.-]+):(?:[ \t]+(.*))?", line)
        if not pair or pair[1] in fields:
            raise ValueError(f"Invalid or duplicate YAML key on line {n}.")
        key = pair[1]
        fields[key] = [(pair[2] or "").strip()]
    for name in ("name", "description"):
        if name not in fields:
            raise ValueError(f"Missing {name} in frontmatter.")
        first, *rest = fields[name]
        if re.fullmatch(r"[>|][+-]?[1-9]?(?:\s+#.*)?", first):
            value = " ".join(rest)
        else:
            value = " ".join([first, *rest]).strip()
            if value.startswith('"'):
                source = value
                value, stop = json.JSONDecoder().raw_decode(source)
                if not re.fullmatch(r"\s*(?:#.*)?", source[stop:]):
                    raise ValueError(f"Invalid quoted {name}.")
            elif value.startswith("'"):
                quoted = re.fullmatch(r"'((?:[^']|'')*)'\s*(?:#.*)?", value)
                if not quoted:
                    raise ValueError(f"Invalid quoted {name}.")
                value = quoted[1].replace("''", "'")
            else:
                value = re.split(r"(?:^|\s)#", value, 1)[0].strip()
                if (re.search(r":(?:\s|$)", value) or re.match(r"^(?:[\[\]{}&*!|>@\x60]|[-?](?:\s|$))", value)
                        or value.lower() in {"null", "true", "false", "~"}
                        or re.fullmatch(r"[-+]?\d+(?:\.\d+)?", value)):
                    raise ValueError(f"Expected a YAML string for {name}. Quote special characters.")
        if not nonempty(value):
            raise ValueError(f"Empty {name} in frontmatter.")


def dossier_errors(data, index):
    if not isinstance(data, dict):
        yield "Expected a JSON object."
        return
    if not nonempty(data.get("domain")):
        yield "Missing domain name."
    if data.get("provenance") not in ("gpt-6.3-astra", "deepseek-v4-pro"):
        yield "Invalid provenance."
    status = data.get("audit_status")
    if status not in ("VERIFIED", "NEEDS_STRICT_AUDIT"):
        yield "Invalid audit_status."
    if "audited_by" not in data or not (nonempty(data["audited_by"]) or
                                        (status == "NEEDS_STRICT_AUDIT" and data["audited_by"] is None)):
        yield "Specify audited_by or null for a pending audit."
    count = data.get("paper_count")
    if type(count) is not int or count <= 0:
        yield "Expected a positive integer paper_count."
    ids = data.get("corpus_ids_analyzed")
    if not isinstance(ids, list) or not ids or not all(nonempty(item) and item in index for item in ids):
        yield "Expected a nonempty list of indexed corpus_ids_analyzed."
    elif len(ids) != count or len(set(ids)) != len(ids):
        yield "paper_count must match the list of unique corpus IDs."
    dimensions = data.get("dimensions")
    for name in DIMENSIONS:
        value = dimensions.get(name) if isinstance(dimensions, dict) else None
        if not (nonempty(value) or isinstance(value, (list, dict)) and value):
            yield f"Missing or empty dimension {name}."
    stack = [dimensions]
    while stack:
        item = stack.pop()
        if isinstance(item, list):
            stack.extend(item)
        elif isinstance(item, dict):
            stack.extend(item.values())
            if "corpus_id" in item or "doi" in item:
                key, doi = item.get("corpus_id"), item.get("doi")
                if not nonempty(key) or not nonempty(doi) or index.get(key) != doi.lower():
                    yield f"Invalid exemplar corpus_id and DOI pair for {key}."


def analyze(args):
    findings = []
    counts = dict(files=0, skills=0, domains=0, compiled=0, identifiers=0)

    def issue(path, code, detail, line=None, severity="error"):
        findings.append(dict(path=path.relative_to(ROOT).as_posix(), line=line,
                             code=code, detail=detail, severity=severity))

    def require(path):
        if not path.is_file() or not path.stat().st_size:
            issue(path, "missing", "Required file is absent or empty.")
            return False
        return True

    require(ROOT / "ARCHITECTURE.md")
    manifest = ROOT / "distillation/distillation_index.jsonl"
    try:
        index = load_index(manifest)
    except (OSError, ValueError, KeyError, AttributeError, TypeError) as exc:
        issue(manifest, "invalid_index", str(exc))
        index = {}
    known = set(index) | set(index.values())
    if args.require_skills:
        require(ROOT / "SKILL.md")
    skills = ROOT / "skills"
    for n in range(1, 9):
        folders = sorted(p for p in skills.glob(f"{n:02d}-?*") if p.is_dir())
        if len(folders) > 1 or (not folders and args.require_skills):
            issue(skills, "skill_number", f"Expected one {n:02d}-* directory, found {len(folders)}.")
        for folder in folders:
            counts["skills"] += 1
            require(folder / "SKILL.md")
            require(folder / "references/empirical_patterns.md")
            templates = folder / "templates"
            if not any(p.is_file() and p.stat().st_size and p.suffix != ".tmp"
                       for p in templates.rglob("*")):
                issue(templates, "missing_template", "Provide at least one nonempty template.")

    with tempfile.TemporaryDirectory(prefix="skill-check-") as temp:
        for path in sorted(ROOT.rglob("*")):
            relative = path.relative_to(ROOT)
            if any(part in (".git", "__pycache__", ".venv") for part in relative.parts) or not path.is_file():
                continue
            name = relative.as_posix()
            suffix = path.suffix.lower()
            if path.name.lower().endswith(".tmp"):
                issue(path, "temporary_file", "Remove the leftover temporary file.")
            script = path.parent == ROOT / "scripts" and suffix == ".py"
            if script:
                try:
                    py_compile.compile(str(path), cfile=str(Path(temp) / (path.name + "c")), doraise=True)
                    counts["compiled"] += 1
                except (py_compile.PyCompileError, OSError) as exc:
                    issue(path, "compile", str(exc))
            content = name.startswith(("skills/", "distillation/domains/"))
            english = content or script or name in ("README.md", "QUICKSTART.md", "SKILL.md")
            if not english and suffix not in (".md", ".txt", ".json", ".jsonl", ".csv", ".py", ".ps1", ".yaml", ".yml", ".rst", ".toml"):
                continue
            try:
                text = path.read_text("utf-8-sig")
            except (UnicodeError, OSError) as exc:
                issue(path, "unreadable", str(exc))
                continue
            counts["files"] += 1
            if path.name == "SKILL.md" and english:
                try:
                    frontmatter(text)
                except ValueError as exc:
                    issue(path, "frontmatter", str(exc))
            if path.parent == ROOT / "distillation/domains" and suffix == ".json":
                counts["domains"] += 1
                try:
                    for error in dossier_errors(json.loads(text), index):
                        issue(path, "schema", error)
                except ValueError as exc:
                    issue(path, "invalid_json", str(exc))
            for n, line in enumerate(text.splitlines(), 1):
                if english and (match := CJK.search(line)):
                    issue(path, "non_english", f"Unexpected CJK character U+{ord(match[0]):04X}.", n)
                if not index:
                    continue
                counts["identifiers"] += sum(1 for _ in identifiers(line))
                for code, token in citation_errors(line, index, known):
                    # Imported abstracts and literal negative test inputs are not manuscript citations.
                    example = (name == "scripts/codex_quota_orchestrator.py"
                               and re.match(r"\s*invalid\s*=", line)) or (
                        name == "ARCHITECTURE.md" and token == "EPB-" + "XXX")
                    if example or name in SOURCE_DATA:
                        issue(path, "source_or_example", token, n, "info")
                    else:
                        issue(path, code, token, n)
    errors = sum(i["severity"] == "error" for i in findings)
    return dict(ok=not errors, errors=errors, counts=counts, findings=findings), errors > 0


def render(report):
    rows = ["Repository verification " + ("passed" if report["ok"] else "failed"),
            " | ".join(f"{key}: {value}" for key, value in report["counts"].items())]
    rows.extend(f"{item['severity']} {item['path']}:{item['line'] or '-'} "
                f"[{item['code']}] {item['detail']}" for item in report["findings"])
    return "\n".join(rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--require-skills", action="store_true", help="Require the root router and all eight skills.")
    sys.exit(run(cli, analyze, render))
