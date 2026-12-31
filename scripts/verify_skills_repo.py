"""Validate repository content, corpus links, domain dossiers and Python sources."""

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

if __package__:
    from .check_evidence_alignment import citation_errors, identifiers, load_index
    from .style_metrics import ROOT, run
else:
    from check_evidence_alignment import citation_errors, identifiers, load_index
    from style_metrics import ROOT, run

SKILLS = (
    "01-topic-entry-and-gap-framing",
    "02-section-and-paragraph-architecture",
    "03-surface-language-and-academic-register",
    "04-argumentation-and-evidence-synthesis",
    "05-interpretation-boundaries-and-limitations",
    "06-figure-table-and-visual-synergy",
    "07-biostat-and-epi-methodological-rigor",
    "08-peer-review-audit-and-revision-defense",
    "09-scientific-plotting-and-visual-design",
)
DOMAIN_COUNTS = (37, 38, 42, 38, 40, 37, 40)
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
    r"\u4e00-\u9fff\uac00-\ud7af\uf900-\ufaff\uff66-\uff9f\U00020000-\U0003347f"
    r"\u3190-\u319f\u3200-\u33ff\ua960-\ua97f\ud7b0-\ud7ff\ufe30-\ufe4f\uffa0-\uffdc\U0001b000-\U0001b2ff]"
)
SOURCE_DATA = {
    "distillation/corpus_manifest.json", "distillation/corpus_manifest.csv",
    "distillation/distillation_index.jsonl", "distillation/per_paper_structure.jsonl",
}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


class SkillLoader(yaml.SafeLoader):
    """Reject duplicate keys, including those in nested metadata."""

    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep=deep)
        if len(result) != len(node.value):
            raise ValueError("Duplicate YAML key.")
        return result


def frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError("Expected YAML frontmatter between two --- lines.")
    fields = yaml.load("\n".join(lines[1:lines.index("---", 1)]), Loader=SkillLoader)
    if not isinstance(fields, dict) or not all(nonempty(fields.get(k)) for k in ("name", "description")):
        raise ValueError("Expected a mapping with nonempty name and description strings.")
    if "metadata" in fields and not isinstance(fields["metadata"], dict):
        raise ValueError("Expected a metadata mapping.")
    return fields


def record_errors(value, index):
    """Check explicit pairs even when JSON fields occur on different lines."""
    if isinstance(value, dict):
        if "corpus_id" in value and "doi" in value:
            key, doi = value["corpus_id"], value["doi"]
            if not nonempty(key) or not nonempty(doi) or index.get(key) != doi.lower():
                yield f"Invalid corpus_id and DOI pair for {key}."
        value = value.values()
    elif not isinstance(value, list):
        return
    for child in value:
        yield from record_errors(child, index)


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
    profile = data.get("quantitative_profile")
    if not isinstance(profile, dict):
        yield "Missing quantitative profile."
    elif (count != data.get("primary_non_supplement_count") or data.get("probable_supplement_ids")
          or profile.get("probable_supplement_ids")):
        yield "Expected only primary articles."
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
    plugin = ROOT / ".claude-plugin/plugin.json"
    if plugin.exists():
        require(plugin)
    manifest = ROOT / "distillation/distillation_index.jsonl"
    folders = {}
    try:
        index = load_index(manifest)
        if set(index) != {f"EPB-{n:03d}" for n in range(1, 273)} or len(set(index.values())) != 272:
            issue(manifest, "invalid_index", "Expected 272 consecutive IDs and distinct DOIs.")
        for line in manifest.read_text("utf-8-sig").splitlines():
            row = json.loads(line)
            folders.setdefault(row["folder"], []).append(row["corpus_id"])
    except (OSError, ValueError, KeyError, AttributeError, TypeError) as exc:
        issue(manifest, "invalid_index", str(exc))
        index = {}
    known = set(index) | set(index.values())
    if args.require_skills:
        require(ROOT / "SKILL.md")
    skills = ROOT / "skills"
    for script_name in ("visual_design_mining", "epb_pub_theme", "check_figure_spec", "verify_citations_live"):
        require(ROOT / "scripts" / (script_name + ".py"))
    for n, expected in enumerate(DOMAIN_COUNTS, 1):
        names = [key for key in folders if key.startswith(f"{n:02d}_")]
        if len(names) != 1 or len(folders[names[0]]) != expected:
            issue(manifest, "domain_count", f"Expected {expected} records in domain {n:02d}.")
        for key in names:
            require(ROOT / "distillation/domains" / (key + ".json"))
    if args.require_skills:
        require(skills / SKILLS[1] / "references/journal_target_profiles.md")
        for folder in skills.glob("[0-9][0-9]-*"):
            if folder.is_dir() and folder.name not in SKILLS:
                issue(folder, "unexpected_skill", "Unexpected numbered skill directory.")
    for n, slug in enumerate(SKILLS, 1):
        matches = sorted(p for p in skills.glob(f"{n:02d}-?*") if p.is_dir())
        if (matches or args.require_skills) and matches != [skills / slug]:
            issue(skills, "skill_number", f"Expected a unique directory named {slug}.")
        for folder in matches:
            counts["skills"] += 1
            require(folder / "SKILL.md")
            if n == 9:
                continue
            require(folder / "references/empirical_patterns.md")
            templates = folder / "templates"
            if not any(p.is_file() and p.stat().st_size and p.suffix != ".tmp"
                       for p in templates.rglob("*")):
                issue(templates, "missing_template", "Provide at least one nonempty template.")

    for path in sorted(ROOT.rglob("*")):
        relative = path.relative_to(ROOT)
        if any(part in (".git", "__pycache__", ".venv") for part in relative.parts) or not path.is_file():
            continue
        name = relative.as_posix()
        suffix = path.suffix.lower()
        if path.name.lower().endswith(".tmp"):
            issue(path, "temporary_file", "Remove the leftover temporary file.")
        script = (relative.parts[0] == "scripts" and suffix == ".py") or name == "evals/eval_suite.py"
        if script:
            try:
                compile(path.read_bytes(), str(path), "exec")
                counts["compiled"] += 1
            except (SyntaxError, ValueError, OSError) as exc:
                issue(path, "compile", str(exc))
        try:
            raw = path.read_bytes()
            if b"\x00" in raw and not raw.startswith((b"\xff\xfe", b"\xfe\xff")):
                continue
            text = raw.decode("utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig")
        except (UnicodeError, OSError) as exc:
            issue(path, "unreadable", str(exc))
            continue
        counts["files"] += 1
        if path.name == "SKILL.md":
            try:
                fields = frontmatter(text)
                if path.parent.parent == skills and fields["name"] != path.parent.name:
                    issue(path, "skill_name", "Skill name must match its directory.")
            except (ValueError, yaml.YAMLError) as exc:
                issue(path, "frontmatter", str(exc))
        if suffix in (".json", ".jsonl"):
            try:
                rows = map(json.loads, text.splitlines()) if suffix == ".jsonl" else [json.loads(text)]
                for data in rows:
                    if path == plugin and not isinstance(data, dict):
                        issue(path, "plugin_manifest", "Expected a JSON object.")
                    for error in record_errors(data, index):
                        issue(path, "citation_pair", error)
                    if path.parent == ROOT / "distillation/domains" and suffix == ".json":
                        counts["domains"] += 1
                        for error in dossier_errors(data, index):
                            issue(path, "schema", error)
                        if isinstance(data, dict) and (data.get("domain") != path.stem or
                                data.get("corpus_ids_analyzed") != folders.get(path.stem)):
                            issue(path, "domain_membership", "Domain IDs differ from the index.")
            except ValueError as exc:
                issue(path, "invalid_json", str(exc))
        for n, line in enumerate(text.splitlines(), 1):
            if match := CJK.search(line):
                issue(path, "non_english", f"Unexpected CJK character U+{ord(match[0]):04X}.", n)
            if not index:
                continue
            tokens = list(identifiers(line))
            counts["identifiers"] += len(tokens)
            if not tokens:
                continue
            ids = [token for token in tokens if token in index]
            dois = [token for token in tokens if token.startswith("10.") and token in known]
            # A linked DOI typically appears in both the label and the URL.
            if len(set(ids)) == 1:
                ids = ids[:1] * len(dois)
            if name not in SOURCE_DATA and len(ids) == len(dois):
                for key, doi in zip(ids, dois):
                    if index[key] != doi:
                        issue(path, "citation_pair", f"{key} / {doi}", n)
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
    cli.add_argument("--require-skills", action="store_true", help="Require the root router and all nine skills.")
    sys.exit(run(cli, analyze, render))
