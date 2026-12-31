"""Convert the indexed PDFs, then rebuild structural digests from the saved Markdown."""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import os
from pathlib import Path
import re
import statistics
import sys
import time
import unicodedata

sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parent
DIST = BASE / "distillation"
OUT = ROOT / "08_Markdown_Corpus"
REPORT = DIST / "pdf_to_md_report.json"
DIGEST = DIST / "per_paper_structure.jsonl"
FIELDS = "corpus_id title journal_name jcr_quartile publication_year doi pmcid folder page_count cited_by_count".split()
MARK = "<!-- EPB:references -->"


def read_rows():
    rows = [json.loads(line) for line in (DIST / "distillation_index.jsonl").read_text("utf-8-sig").splitlines()]
    manifest = json.loads((DIST / "corpus_manifest.json").read_text("utf-8-sig"))["papers"]
    if not rows or len(manifest) != len(rows):
        raise ValueError(f"Manifest/index mismatch: manifest={len(manifest)}, index={len(rows)}")
    for n, (row, paper) in enumerate(zip(rows, manifest), 1):
        src = ROOT / row["relative_path"]
        if (row["corpus_id"] != f"EPB-{n:03d}" or src.parent != ROOT / row["folder"]
                or not src.is_file() or src.suffix.lower() != ".pdf"
                or any(row[k] != paper[k] for k in FIELDS[1:] + ["relative_path"])):
            raise ValueError(f"Index, PDF or manifest mismatch at {n}")
    return rows


def md_path(row):
    return OUT / row["folder"] / (row["corpus_id"] + "_" + Path(row["relative_path"]).stem + ".md")


def yaml_header(row):
    return "---\n" + "".join(f"{k}: {json.dumps(row[k], ensure_ascii=False)}\n" for k in FIELDS) + "---\n\n"


def clean_pages(pages):
    # Compare only short lines near the same edge on different pages.
    edges = Counter()
    locations = {}
    lines = []
    for i, page in enumerate(pages):
        block = [x.rstrip() for x in page.replace("\u00ad", "").splitlines()]
        lines.append(block)
        ids = [j for j, x in enumerate(block) if x.strip()]
        seen = set()
        for j in ids[:2]+ids[-2:]:
            s = block[j].strip()
            if len(s) > 155 or s.startswith(("#", "|")):
                continue
            key = re.sub(r"\b\d+\b", "@", s)
            if re.search(r"(?:page\s+@|@ of @|www\.|https?://|doi:|vol\.|downloaded from|©|et al\.|^@ | @\s*$)", key, re.I):
                locations[i, j] = key
                seen.add(key)
        edges.update(seen)
        for j in ids[:1]+ids[-1:]:
            if re.fullmatch(r"(?i)(?:page\s*)?\d{1,4}(?:\s*(?:of|/)\s*\d{1,4})?", block[j].strip()):
                block[j] = ""
    for (i, j), key in locations.items():
        if edges[key] >= 3:
            lines[i][j] = ""
    text = "\n\n".join("\n".join(block).strip() for block in lines)
    text = re.sub(r"(?<=[a-zA-Z])[-‐][ \t]*\n(?:[ \t]*\n)?[ \t]*(?=[a-z])", "", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


# Audited two-column pages where Layout fused bibliography entries with
# article prose. Require a complete sequence before replacing a page.
INTERLEAVED = {"EPB-051":11, "EPB-134":6, "EPB-135":27, "EPB-189":6, "EPB-221":4, "EPB-234":12}


def recover_columns(page):
    blocks = [b[4] for b in page.get_text("blocks") if b[1]>60 and b[1]<page.rect.height-45]
    idx = next(i for i,block in enumerate(blocks) if block.startswith("References"))
    raw = "\n".join(blocks[idx:])
    nums = list(map(int,re.findall(r"(?m)^(\d+)\.?\t",raw)))
    if len(nums)<10 or sorted(nums)!=list(range(1,len(nums)+1)):
        raise ValueError("Non-sequential bibliography")
    output = []
    def unwrap(s):
        return " ".join(re.sub(r"(?<=[a-z])[-\u00ad]\s*\n(?=[a-z])", "", s.replace("\u200b","")).split())
    for block in blocks[:idx]:
        title, _, content = block.partition("\n")
        if title.strip() in ("Contributors","Conclusion","Declaration of interests","Acknowledgments","Competing interests","Author details"):
            output.extend(("### "+title.strip(),unwrap(content)))
        else:
            output.append(unwrap(block))
    output.append("## References")
    entries = re.split(r"(?m)(?=^\d+\.?\t)",raw)[1:]
    output.extend(unwrap(part) for _,part in sorted(zip(nums,entries,strict=True)))
    return "\n\n".join(output)


def convert(row):
    import pymupdf
    import pymupdf4llm
    start = time.perf_counter()
    src = ROOT / row["relative_path"]
    path = md_path(row)
    engine = "pymupdf4llm"
    reason = None
    with pymupdf.open(src) as doc:
        if len(doc) != row["page_count"]:
            raise ValueError("PDF page count differs from index")
        first = " ".join(doc[0].get_text().split())[:220]
        supplement = bool(re.search(r"supplement(?:al|ary) (?:online content|appendix|table|material|data)|study appendices", first, re.I)) and "Electronic supplementary material" not in first
        try:
            chunks = pymupdf4llm.to_markdown(str(src), page_chunks=True, show_progress=False,
                                             header=False, footer=False, use_ocr=False)
            if len(chunks) != len(doc):
                raise ValueError("Incomplete page sequence")
            pages = [part["text"] for part in chunks]
            if sum(len(page.strip()) for page in pages) < 300:
                raise ValueError("Empty Markdown")
            recovered = []
            for i, page in enumerate(pages):
                if len(page.strip()) < 50:
                    raw = doc[i].get_text(sort=True).strip()
                    if len(raw) > len(page.strip()) + 50:
                        pages[i] = raw
                        recovered.append(i+1)
            target = INTERLEAVED.get(row["corpus_id"])
            if target:
                pages[target-1] = recover_columns(doc[target-1])
                recovered = sorted(set(recovered+[target]))
                reason = "Interleaved bibliography columns"
            if recovered:
                engine += "+pymupdf"
                reason = reason or "Sparse Markdown page with recoverable PDF text"
        except Exception as exc:
            reason = f"{type(exc).__name__}: {exc}"
            engine = "pymupdf"
            recovered = list(range(1, len(doc)+1))
            pages = [page.get_text(sort=True) for page in doc]
    content = clean_pages(pages)
    if not content:
        raise ValueError("No extractable text")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml_header(row) + content + "\n", encoding="utf-8", newline="\n")
    return dict(corpus_id=row["corpus_id"], engine=engine, fallback_reason=reason,
                fallback_pages=recovered, probable_supplement=supplement,
                md_relative_path=path.relative_to(ROOT).as_posix(), page_count=row["page_count"],
                seconds=round(time.perf_counter()-start, 3))


def init_worker():
    # PyMuPDF Layout 2.3 creates several ONNX pools per worker. Scope this
    # override to the child process; no changes to installed packages.
    import onnxruntime as ort

    class SingleThreadSession(ort.InferenceSession):
        def __init__(self, path_or_bytes, sess_options=None, *args, **kwargs):
            options = sess_options or ort.SessionOptions()
            options.intra_op_num_threads = options.inter_op_num_threads = 1
            super().__init__(path_or_bytes, options, *args, **kwargs)

    ort.InferenceSession = SingleThreadSession


def extract(rows, workers):
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[key] = "1"
    started = time.perf_counter()
    results, errors = {}, {}
    with ProcessPoolExecutor(max_workers=workers, initializer=init_worker) as pool:
        jobs = {pool.submit(convert, row): row["corpus_id"]
                for row in sorted(rows, key=lambda r: -r["page_count"])}
        for future in as_completed(jobs):
            cid = jobs[future]
            try:
                results[cid] = future.result()
            except Exception as exc:
                errors[cid] = repr(exc)
            if (len(results)+len(errors)) % 10 == 0 or cid in errors:
                print(f"{len(results)} converted, {len(errors)} failed, {time.perf_counter()-started:.1f}s", flush=True)
    report = dict(expected=len(rows), converted=len(results), failure_count=len(errors),
                  failures=dict(sorted(errors.items())), workers=workers,
                  conversion_seconds=round(time.perf_counter()-started, 3),
                  engine_counts=dict(sorted(Counter(v["engine"] for v in results.values()).items())),
                  papers=[results[k] for k in sorted(results)])
    write_json(REPORT, report)
    if errors:
        raise RuntimeError(f"Failed conversions: {errors}")
    return report


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+"\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 4))
    parser.add_argument("--refresh", action="store_true", help="Rebuild boundaries and digests from existing conversions")
    args = parser.parse_args()
    rows = read_rows()
    report = json.loads(REPORT.read_text("utf-8")) if args.refresh else extract(rows, args.workers)
    finalize(rows, report)


WORD = re.compile(r"[^\W_]+(?:['’‐‑-][^\W_]+)*")
TAG = re.compile(r"</?(?:strong|b|i|em|mark|sup|sub|span|br|a|code|small|u)\b[^>]*>", re.I)
LINK = re.compile(r"\[([^\]\n]+)\]\((?:https?://|mailto:|#)[^)\n]*\)")
CITE = re.compile(r"<sup>[\s\d*,–—.-]+</sup>|\[\s*\d+(?:[\s,;–—-]+\d+)*\s*\]")
DASHES = str.maketrans("‐‑‒–—−", "------")


def plain(text):
    text = re.sub(r"<!--.*?-->|<br\s*/?>", " ", text)
    text = LINK.sub(r"\1", text)
    text = TAG.sub("", CITE.sub("", text))
    text = re.sub(r"(?m)^ {0,4}#{1,6}[ \t]+", "", text)
    text = re.sub(r"[*_\x60]|!\[\]\([^\n]*?\)", "", text)
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    return " ".join(text.split()).strip()


def normalized(text):
    return unicodedata.normalize("NFKC", text).translate(DASHES)


def wc(text):
    return len(WORD.findall(plain(text)))


REF = re.compile(r"(?im)^[ \t#*_]*(?:\d{1,2}\.?[ \t]+)?(?:e?references(?: cited)?|bibliography|literature cited|works cited|list of references)[.*_:\t ]*$")
RUN_REF = re.compile(r"(?im)(?<=\s)\*{2}(?:e?references|bibliography)\*{2}[ \t]*$")
NUMBERED = re.compile(r"(?m)^(?:[-•] )?[*_]*\[?1[.)\]]?[*_]*[ \t]+\[?[A-Z]")
ODD = re.compile(r"(?im)^(?:#+ (?:R EFER ENCES|■<sup>\*\*REFERENCES\*\*</sup>)|\|\*\*Ref\*\*\|\*\*erences\*\*\||\|\*\*References\*\*\||- \*\*References\*\* )")


def split_references(text):
    for pattern, label in [(REF, "heading"), (RUN_REF, "inline heading"), (NUMBERED, "numbered citations"), (ODD, "fragmented heading")]:
        for hit in pattern.finditer(text):
            if hit.start() < len(text)*.12:
                continue
            sample = text[hit.end():hit.end()+2400]
            if label == "numbered citations" and (
                not re.search(r"(?m)^(?:[-•] )?[*_]*\[?2[.)\]]?[*_]*[ \t]+\[?[A-Z]", sample)
                or len(re.findall(r"\b(?:19|20)\d{2}\b", sample)) < 4
                or hit.start() < len(text)*.30):
                continue
            return text[:hit.start()].rstrip(), text[hit.start():].strip(), label
    return text, "", "not detected"


GUIDELINES = {
    "PRISMA": r"PRISMA|preferred reporting items for systematic reviews",
    "PRISMA-NMA": r"PRISMA[ -]?NMA|PRISMA extension for network",
    "PRISMA-ScR": r"PRISMA[ -]?ScR|PRISMA extension for scoping",
    "MOOSE": r"(?-i:MOOSE)|meta-analysis of observational studies in epidemiology",
    "STROBE": r"(?-i:STROBE)|strengthening the reporting of observational studies",
    "GRADE": r"(?-i:GRADE)|grading of recommendations assessment",
    "RoB 2": r"RoB[ -]?2(?:\.0)?|risk of bias (?:tool )?2|risk of bias tool \(?version 2",
    "ROBINS-I": r"ROBINS[ -]?I", "NOS": r"(?-i:NOS)|Newcastle[ -]+Ottawa",
    "PROBAST": r"PROBAST", "TRIPOD": r"TRIPOD", "SWiM": r"(?-i:SWiM|SWIM)|synthesis without meta-analysis",
    "CONSORT": r"CONSORT", "STARD": r"STARD", "QUADAS-2": r"QUADAS[ -]?2",
    "AMSTAR": r"AMSTAR(?:[ -]?2)?", "CONSORT-AI": r"CONSORT[ -]?AI",
    "TARGET": r"(?-i:TARGET)(?= (?:statement|checklist|guideline|reporting))|transparent reporting of observational studies emulating a target trial",
}
METHODS = {
    "random-effects": r"random[ -]?effects?", "fixed-effects": r"fixed[ -]?effects?|common[ -]effect model",
    "I-squared / I2": r"I\s*(?:\^?2|[- ]squared)|Higgins['’]s? I",
    "tau-squared": r"(?:tau|τ)\s*(?:\^?2|[- ]squared)", "prediction interval": r"prediction intervals?",
    "meta-regression": r"meta[ -]?regressions?", "funnel plot": r"funnel[ -]plots?",
    "Egger": r"Egger(?:['’]s)?", "DAG": r"DAGs?|directed acyclic graphs?",
    "target trial": r"target[ -]trials?", "propensity score": r"propensity[ -]scores?",
    "IPTW": r"IPTW|inverse probability (?:of )?treatment weight(?:s|ing)",
    "TMLE": r"TMLE|targeted maximum likelihood(?: estimation)?",
    "g-computation / g-formula": r"g[ -]?(?:computation|formula)",
    "instrumental variable / Mendelian randomization": r"instrumental variables?|Mendelian randomi[sz]ation",
    "multiple imputation": r"multiple imputations?", "Bayesian": r"Bayesian",
    "survival / Cox / competing risks": r"survival (?:analysis|analyses|models?|curves?|functions?)|Cox(?:['’]s)? (?:proportional|regression|models?|hazard)|competing[ -]risks?",
    "sensitivity analysis": r"sensitivity analys(?:is|es)", "negative control": r"negative controls?",
    "interrupted time series": r"interrupted time[ -]series",
    "difference-in-differences": r"differences?[ -]in[ -]differences?",
}


def patterns(mapping):
    return {name: re.compile(r"(?<!\w)(?:" + expr + r")(?!\w)", re.I) for name, expr in mapping.items()}


GUIDE_RX, METHOD_RX = patterns(GUIDELINES), patterns(METHODS)


def classify(row):
    title = normalized(row["title"]).lower()
    abstract = normalized(row.get("abstract") or "").lower()
    if "non-systematic" in title:
        return "narrative_or_commission_review", "title"
    if re.search(r"\b(?:tutorial|web-based tool|comprehensive tool|methodological framework)\b", title):
        return "methodological_tutorial_or_framework", "title"
    designs = [
        ("umbrella_review", r"umbrella review|(?:overview|review|synthesis) of (?:systematic )?reviews|meta-review"),
        ("scoping_review", r"scoping (?:literature )?review|scoping study"),
        ("network_meta_analysis", r"network meta[ -]?analys|mixed treatment comparison"),
        ("systematic_review_meta_analysis", r"systematic (?:literature |evidence |mapping )?review|meta[ -]?analys[ie]s|systematic evidence synthesis"),
    ]
    for source in (title, abstract):
        for key, rx in designs:
            if re.search(rx if source == title else r"(?:conduct|perform|undert|we |this |our |^).{0,55}(?:"+rx+r")", source):
                return key, "title" if source == title else "indexed abstract"
        if re.search(r"tutorial|methodolog(?:y|ical) review|framework|guidance|how to |statistical analysis|causal inference|estimand|estimat(?:ion|or)|imputation|directed acyclic|conceptual model|workflow|methodology|designing|guidelines? for|pitfalls", title) or row["folder"].startswith("01_"):
            return "methodological_tutorial_or_framework", "methodological title or methods domain"
    return "narrative_or_commission_review", "residual category"


SECTIONS = {
    "abstract": r"abstract|executive summary|summary|structured abstract",
    "intro": r"introductions?|background(?: and (?:aims?|objectives?|rationale|context))?|introduction and background|context and rationale",
    "methods": r"(?:materials? and |patients and |data and |subjects and |study )?methods?(?: and (?:materials?|analysis|design))?|methodology(?:[: ]+design and method)?|research methods|methods? and data",
    "results": r"results?(?: and discussion)?|findings|main results|results of the review",
    "discussion": r"(?:general )?discussion(?: and (?:conclusions?|implications|recommendations))?|interpretation",
    "limitations": r"(?:(?:study|review|potential|methodological) )?limitations?(?: of (?:this|the|our) (?:study|work|review|analysis|research))?(?: and .{2,60})?|strengths? (?:and|&) (?:limitations?|weaknesses)(?: .*)?|strengths?, limitations?.*",
    "conclusions": r"(?:summary and |overall )?conclusions?(?: and .{2,80})?|concluding (?:remarks|comments)|future (?:directions|perspectives|research|priorities)(?: and .*)?|conclusions?[: ]+implications.*",
}
SEARCH = re.compile(r"(?:literature |information sources and |data sources and |database )?search(?:es| strategy| strategies| methods| and selection criteria)?|search strategy and .+|eMethods?(?: \d+)?(?:\..*)?|study selection|eligibility criteria", re.I)
END = re.compile(r"acknowledg(?:e)?ments?|author[s’' ]*(?:contributions?|details|affiliations)|conflicts? of interest|declarations?|funding|data (?:availability|sharing).*|contributors|financial disclosure|supplementary (?:information|material)|ethics approval.*|abbreviations|appendix(?: .*)?|competing interests|article information|credit authorship.*|additional information|supporting information", re.I)
CAP = re.compile(r"^(?P<prefix>supplement(?:ary|al) |extended data |e)?(?P<type>fig(?:ure)?\.?|table)\s*(?P<num>[A-Z]?\d{1,3}[a-z]?)(?!\w)", re.I)
TITLE_NUM = re.compile(r"^(?:(?:\d+(?:\.\d+)*|[IVX]+)[.)]?\s+(?:[|:–—-]\s*)?)", re.I)
HEADING = re.compile(r"^#{1,6}\s+|^\*\*[^*]+\*\*$")
CANON = {k: re.compile(v, re.I) for k, v in SECTIONS.items()}


def section_name(s):
    return next((k for k, rx in CANON.items() if rx.fullmatch(s)), None)


def captions(text):
    found = {"figure": {}, "table": {}}
    lines = [s.strip() for s in text.splitlines() if s.strip()]
    for i, raw in enumerate(lines):
        if not re.match(r"(?i)^[#>*_ |]*(?:<mark>|<u>)?(?:supplement|extended data|e?fig|e?table)", raw):
            continue
        line = plain(raw.strip("| "))
        match = CAP.match(line)
        if not match:
            continue
        kind = "table" if match["type"].lower() == "table" else "figure"
        rest = line[match.end():].strip(" .:–—-|")
        if not rest and i+1 < len(lines) and not lines[i+1].startswith(("#", "|")):
            rest = plain(lines[i+1])
            if not CAP.match(rest):
                line += " " + rest
        if len(rest) < 5 or re.match(r"(?i)^\(?(?:shows?|displays?|illustrates?|summari[sz]es?|presents?|lists?|provides?|describes?|depicts?|reports?|and|is|was|gives|contains|can|also|in|for|of|to|are|has|indicates?|outlines?|includes?|continued|cont)\b", rest):
            continue
        if rest[0].islower() and not re.search(r"\d[.:|–—]|\*\*|^#", raw):
            continue
        key = ((match["prefix"] or "").lower(), match["num"].lower())
        if key not in found[kind] or "..." in found[kind][key]:
            found[kind][key] = line
    return {k:list(v.values()) for k, v in found.items()}


def paragraphs(body):
    """Yield original offsets, text, heading label and canonical name."""
    for match in re.finditer(r"(?m)^[^\n]+", body):
        raw = match[0].strip()
        if not raw or raw.startswith(("|", "<!--", chr(96)*3)) or raw.count("|") >= 4:
            continue
        line = plain(raw).strip("■ ")
        if not line or CAP.match(line):
            continue
        key = TITLE_NUM.sub("", line).strip(" .:|")
        name = section_name(key) if len(key)<110 else None
        if name or (len(line)<160 and HEADING.match(raw) and re.search(r"[A-Za-z]{3}", line)):
            yield match.start(), "", line, name
        else:
            inline = re.match(r"^(Abstract|Summary)\s*[:.]\s*(.+)", line, re.I)
            if inline and match.start()<len(body)*.15:
                yield match.start(), inline[2], inline[1], "abstract"
            else:
                yield match.start(), line, "", None


CLOSE = "<!-- EPB:end-references -->"
BACK = re.compile(r"(?im)^(?:#+ +|\*\*)(?:\**)(?:supporting information|(?:[a-z] )?appendix\b|(?:e?fig(?:ure)?\.?|table) \d|figures\b|search strategy|what was known before|panel\b|review of screening tools|abbreviations\b|[^\n]{1,80}supplementary materials\b)")
SECOND = re.compile(r"(?im)^#+ \**(?:list of articles included in systematic review|Appendix 3\. References to included studies)")
NOISE = re.compile(r"(?i)^(?:.{0,100}Author manuscript; available in PMC [\w ]+\.|Author Manuscript|#+ \**(?:JOURNAL OF MEDICAL INTERNET RESEARCH|Countdown|BMJ Global Health|Series|Articles|Health Policy|Viewpoint|PLOS NEGLECTED TROPICAL DISEASES)\**)$")
PICTURE = re.compile(r"<!-- Start of picture text -->.*?<!-- End of picture text -->", re.S)


def mark_references(text):
    text = text.replace(MARK, "").replace(CLOSE, "").strip()
    count = Counter(text.splitlines())
    text = "\n".join(l for l in text.splitlines() if not (count[l] >= 2 and NOISE.fullmatch(l)))
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    # EPB-114 p. 3: Layout interleaves two columns. Reorder only the
    # verified block sequence, retaining every extracted word and heading.
    text = re.sub(r"(?s)(\n\nwaste-derived materials; investigated.{1,900}?)"
                  r"(\n\n### \*\*Results\*\*\n\n#### \*\*AMR in the food waste\*\*)"
                  r"(\n\n### \*\*Methods\*\*\n\nThis narrative review was.{1,2400}?or food)"
                  r"(?=\n\nIn this review, food waste)", lambda m:m[3]+" "+m[1].strip()+m[2], text)
    before, refs, label = split_references(text)
    if not refs:
        return text, label
    chunks = [before]
    while refs:
        end = BACK.search(refs, 1)
        extra = refs[end.start():] if end else ""
        block = refs[:end.start()] if end else refs
        chunks.extend((MARK, block.strip(), CLOSE))
        second = SECOND.search(extra)
        if not second:
            if extra:
                chunks.append(extra.strip())
            break
        chunks.append(extra[:second.start()].strip())
        refs = extra[second.start():]
    return "\n\n".join(chunks), label


def parts(text):
    chunks = re.split(re.escape(MARK)+"|"+re.escape(CLOSE), text)
    if len(chunks)%2 != 1 or text.count(MARK) != text.count(CLOSE):
        raise ValueError("Unbalanced reference markers")
    return tuple("\n\n".join(c.strip() for c in chunks[k::2] if c.strip()) for k in (0, 1))


def load_md(row):
    text = md_path(row).read_text("utf-8")
    prefix = yaml_header(row)
    if not text.startswith(prefix):
        raise ValueError("Unexpected frontmatter: "+row["corpus_id"])
    return text[len(prefix):].strip()


LIMIT_CUE = re.compile(r"(?i)\b(?:several|some|certain|important|potential|major|following|key|these|other|main|further|notable|first|second|a|the|our) limitations?\b|\blimitations? (?:of (?:this|the present|our)|include|should|must|need|are)|\b(?:study|review|analysis|work|findings|results) (?:is limited|has limitations|should be interpreted with caution)|\bwe (?:cannot|could not) (?:exclude|rule out)")
CONCL_CUE = re.compile(r"(?i)^(?:in conclusion|to conclude|in summary|we conclude|in closing)[, ]")


BOILER = re.compile(r"(?i)^(?:[-•>] )?(?:correspond(?:ing author|ence)|copyright|received\b|submitted\b|keywords?:|this is an open.access|©|issn:|doi:|author affiliations|for numbered affiliations|conflicts? of interest|the authors declare|available (?:online|in PMC)|published (?:online|in final)|from the[a-z]? (?:clinical|department|school|division|university)|supported by |editors?['’] note|this manuscript was|citation:|academic editor:|editor:|accepted:|data availability:|funding:)|[\w.-]+@[\w.-]+")


def heading_depth(body, pos):
    match = re.match(r"#{1,6}",body[pos:pos+6])
    return len(match[0]) if match else 0


def structure(body, words, row, supplement):
    rows = list(paragraphs(body))
    headings, events, lookup = [], [], {}
    # Anchor unlabelled abstracts to the indexed text, but only quote PDF text.
    abstract = " ".join(WORD.findall(normalized(row.get("abstract") or "").lower()))
    matched = []
    explicit = next((i for i,r in enumerate(rows) if r[3]=="abstract" and r[0]<len(body)*.2), None)
    for i, (pos, line, head, name) in enumerate(rows):
        if pos > len(body)*.28 or supplement:
            break
        if explicit is not None and i<explicit:
            continue
        if matched and (name=="intro" or i-matched[-1]>6 or pos-rows[matched[0]][0]>len(abstract)*1.55+500):
            break
        if not matched and name=="intro" and (explicit is None or i>explicit+2):
            break
        tokens = WORD.findall(normalized(line).lower())
        if len(tokens)>=15 and any(" ".join(tokens[t:t+10]) in abstract for t in (3, len(tokens)//3, len(tokens)-11)):
            matched.append(i)
    if matched and not any(r[3]=="abstract" for r in rows[:matched[0]+1]):
        first = matched[0]
        rows[first] = (*rows[first][:2], "Abstract (text match)", "abstract")
    executive = explicit is not None and "executive" in rows[explicit][2].lower()
    if matched and not executive:
        last = matched[-1]
        if last+1 < len(rows) and not rows[last+1][3]:
            events.append((last+1, None))
    for i, (pos, line, head, name) in enumerate(rows):
        key = TITLE_NUM.sub("", head).strip(" .:|")
        if head and head != "Abstract (text match)" and not re.match(r"(?i)^(?:open access|review|original paper|research( article)?|systematic review|HHS Public Access|article|author manuscript|correspondence.*|keywords?|and|or)$", key):
            if head not in headings:
                headings.append(head)
        if name == "abstract" and pos > len(body)*.2:
            name = None
        if matched and (explicit if explicit is not None else matched[0])<=i<=matched[-1] and name!="abstract":
            name = None
        if name in ("methods","results","conclusions","discussion") and explicit is not None and i>explicit and "intro" not in lookup and any(r[3]=="intro" for r in rows[i+1:]):
            name = None
        if name in ("results", "methods", "discussion", "conclusions") and pos < len(body)*.075 and "intro" not in lookup and any(r[3] == name for r in rows[i+1:]):
            name = None
        if not name and SEARCH.fullmatch(key) and not any(r[3]=="methods" for r in rows):
            name = "methods"
        if name and name not in lookup:
            lookup[name] = i
            events.append((i, name))
        elif head and (END.fullmatch(key) or key.lower() in ("keywords", "correspondence to") or (key.lower()=="key messages" and not executive)):
            events.append((i, None))
        elif head and events and events[-1][1] in ("intro","limitations","conclusions","abstract","methods","discussion","results"):
            prev, active = events[-1]
            if (0 < heading_depth(body,pos) <= heading_depth(body,rows[prev][0]) and not re.match(r"^\d+\.\d+", head)
                    and not (active in ("methods","results","discussion") and not re.match(r"^\d+[. ]",head)
                             and any(r[3]=={"methods":"results","results":"discussion","discussion":"conclusions"}[active] for r in rows[i+1:]))
                    and not name and i>prev+1 and not (active=="abstract" and matched and i<=matched[-1])):
                events.append((i, None))
    events.sort(key=lambda event: event[0])
    sections = {}
    excerpts = {}
    # Non-overlapping ranges based on the first occurrence of each macro heading.
    last_offset = cumulative = 0
    for j, (i, name) in enumerate(events):
        if not name:
            continue
        start = rows[i][0]
        stop = events[j+1][0] if j+1 < len(events) else len(rows)
        end = rows[stop][0] if stop < len(rows) else len(body)
        cumulative += wc(body[last_offset:start])
        length = wc(body[start:end])
        sections[name] = dict(heading=rows[i][2], start_word=cumulative, word_count=length,
                              relative_position=round(cumulative/words, 6), word_share=round(length/words, 6))
        cumulative += length
        last_offset = end
        excerpts[name] = " ".join(r[1] for r in rows[i:stop] if r[1] and "<!--" not in r[1] and len(r[1])>22 and not BOILER.search(r[1])
                                  and not re.search(r"^(?:[-•] )?\d{1,2}\s*.{0,100}(?:Department|Universit\w*|Faculty|Institute|School|Laboratory|Centre|Center|CIBER)\b",r[1]))
    sources = {name: "heading" for name in excerpts if excerpts[name]}
    if matched and not excerpts.get("intro") and "intro" not in lookup:
        candidates = []
        for pos, line, head, name in rows[matched[-1]+1:]:
            if name or pos>len(body)*.36 or (head and candidates):
                break
            if len(line)>175 and not BOILER.search(line) and line[0].isupper() and not re.match(r"^(?:Methods|Results|Findings|Conclusions|Interpretation)\b", line):
                candidates.append(line)
        if candidates:
            excerpts["intro"] = " ".join(candidates)
            sources["intro"] = "unlabelled prose after matched abstract"
    for key, cue, threshold in [("limitations", LIMIT_CUE, .32), ("conclusions", CONCL_CUE, .48)]:
        if excerpts.get(key):
            continue
        for i, (pos, line, _, _) in enumerate(rows):
            if pos > len(body)*threshold and cue.search(line):
                excerpt = [line]
                for nxt in rows[i+1:i+5]:
                    if nxt[2]:
                        break
                    excerpt.append(nxt[1])
                excerpts[key] = " ".join(excerpt)
                sources[key] = "paragraph cue"
                break
    if not excerpts.get("limitations") and excerpts.get("discussion"):
        excerpts["limitations"] = excerpts["discussion"]
        sources["limitations"] = "discussion opening"
    result = dict(section_headings=headings[:40], sections=sections, excerpt_sources=sources)
    for name, key, cap in [("abstract","abstract",1800), ("intro","intro",1200), ("methods","methods",1200),
                           ("limitations","limitations",1400), ("conclusions","conclusion",900)]:
        s = excerpts.get(name, "")
        result[key+"_excerpt"] = s if len(s)<=cap else s[:cap].rsplit(" ",1)[0]
    return result


def restore_opening(text, row):
    """Place matching left-column paragraphs first if a section starts mid-sentence."""
    lines = text.split("\n\n")
    for i, line in enumerate(lines[:80]):
        if not re.fullmatch(r"(?i)introduction|methods",plain(line)) or i+1>=len(lines):
            continue
        if not re.match("[a-z]",lines[i+1]) or lines[i+1].startswith("n-of-1"):
            continue
        import pymupdf
        def anchor(s):
            return re.sub("[^a-z]", "", normalized(s).lower())[:32]
        with pymupdf.open(ROOT/row["relative_path"]) as doc:
            for page in doc[:4]:
                blocks = page.get_text("blocks")
                start = next((j for j,b in enumerate(blocks) if b[0]<page.rect.width*.4 and
                              b[4].splitlines() and b[4].splitlines()[0].strip().lower()==plain(line).lower()),None)
                if start is None:
                    continue
                keys = []
                for block in blocks[start:]:
                    if abs(block[0]-blocks[start][0])>8 or block[1] < blocks[start][1]:
                        continue
                    raw = block[4].splitlines()
                    if block is blocks[start]:
                        raw = raw[1:]
                    if raw:
                        keys.append(anchor(" ".join(raw)))
                matches = []
                for k in keys:
                    if len(k)<24:
                        continue
                    j = next((j for j in range(i+2,min(i+14,len(lines))) if anchor(plain(lines[j]))==k),None)
                    if j and j not in matches:
                        matches.append(j)
                if matches and matches[0]<=i+4:
                    if lines[matches[0]-1].startswith("#") and matches[0]>i+2:
                        matches.insert(0,matches[0]-1)
                    end = max(matches)+1
                    lines[i+1:end] = [lines[j] for j in matches]+[lines[j] for j in range(i+1,end) if j not in matches]
                    break
    return "\n\n".join(lines)


def digest(job):
    row, log = job
    path = md_path(row)
    old = load_md(row)
    clean = re.sub(r"(?<=[A-Za-z])[-‐]\n+[ \t]*(?=[a-z])", "", old)
    text, label = mark_references(restore_opening(clean,row))
    if label=="inline heading":
        label="heading"
    body, refs = parts(text)
    if not body or not wc(body):
        raise ValueError("Empty body: "+row["corpus_id"])
    if old != text:
        path.write_text(yaml_header(row)+text+"\n", encoding="utf-8", newline="\n")
    words, ref_words = wc(body), wc(refs)
    style, evidence = classify(row)
    info = {k:row[k] for k in FIELDS}
    info.update(md_relative_path=log["md_relative_path"], probable_supplement=log["probable_supplement"],
                body_word_count=words, references_word_count=ref_words, total_word_count=words+ref_words,
                reference_boundary=label, detected_review_subtype=style, subtype_basis=evidence)
    info.update(structure(body, words, row, log["probable_supplement"]))
    for typ, values in captions(body).items():
        info[typ+"_captions"] = values[:15]
        info[typ+"_count"] = len(values)
    search = normalized(plain(re.sub(r"([Iτ])<sup>2</sup>", r"\g<1>2", body)))
    for field, rx in [("reporting_guidelines", GUIDE_RX), ("biostat_epi_methods", METHOD_RX)]:
        info[field] = [k for k, v in rx.items() if v.search(search)]
    return info


def finalize(rows, report):
    started = time.perf_counter()
    logs = report["papers"]
    if [v["corpus_id"] for v in logs] != [r["corpus_id"] for r in rows]:
        raise ValueError("Missing conversions")
    with ProcessPoolExecutor(max_workers=report["workers"]) as pool:
        data = list(pool.map(digest, zip(rows, logs)))
    DIGEST.write_text("".join(json.dumps(x, ensure_ascii=False)+"\n" for x in data), encoding="utf-8", newline="\n")
    for log, item in zip(logs, data):
        log.update({k:item[k] for k in ("body_word_count", "references_word_count", "reference_boundary")})
    report.update(total_pages=sum(x["page_count"] for x in data),
                  engine_counts=dict(sorted(Counter(x["engine"] for x in logs).items())),
                  average_body_words=round(statistics.mean(x["body_word_count"] for x in data), 2),
                  total_md_mb=round(sum(md_path(row).stat().st_size for row in rows)/1e6, 4),
                  reference_boundaries=dict(Counter(x["reference_boundary"] for x in data)),
                  probable_supplements=[x["corpus_id"] for x in data if x["probable_supplement"]],
                  postprocessing_seconds=round(time.perf_counter()-started, 3))
    report["total_seconds"] = round(report["conversion_seconds"]+report["postprocessing_seconds"]+report.get("targeted_reconversion_seconds",0), 3)
    write_json(REPORT, report)
    print({k:v for k,v in report.items() if k != "papers"})


if __name__ == "__main__":
    main()
