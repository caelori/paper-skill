"""Recompute evidence-linked statistics from the entire converted corpus (Python 3.11)."""
from __future__ import annotations

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
import os
import re
import statistics as st
import sys
import time

sys.dont_write_bytecode = True
import pdf_to_md_batch as pdf

OUTPUT = pdf.DIST / "corpus_quantitative_metrics.json"
SUMMARY = OUTPUT.with_suffix(".md")
LEXICON = {
    "hedges": "may|might|suggests|appears to|could|likely|potentially|consistent with|warrants|limited evidence",
    "associational": "associated with|linked to|correlated with",
    "causal": "causes|leads to|results in|increases risk of|reduces|mitigates",
    "transitions": "however|nonetheless|in contrast|notably|specifically|taken together|collectively|despite|whereas|consequently|furthermore|moreover",
    "hype_audit": "delve|tapestry|testament|landscape|groundbreaking|game-changer|revolutionize|paradigm shift|unprecedented|pivotal|paramount|underscore|underscores",
    "first_person": "we",
}
LEXICON = {k:v.split("|") for k,v in LEXICON.items()}
TERMS = {term:re.escape(term) for group in LEXICON.values() for term in group}
TERMS.update({"game-changer":r"game[ -]changer", "revolutionize":r"revolutioni[sz]e"})
ALL_TERMS = re.compile(r"\b(?:"+"|".join(TERMS.values())+r")\b", re.I)
DOMAIN = re.compile(r"\b(?:landscape (?:is water|features|metrics|ecology|fragmentation|architecture)|(?:genomic|genetic|mutational|epigenetic|fitness|immune|molecular|antigenic|commensal|optimization) landscape|risk landscape map)\b", re.I)
VISUAL = pdf.patterns({
    "PRISMA flow": r"PRISMA|flow[ -]?(?:chart|diagram|map)|(?:study|studies|article|literature|record) (?:selection|screening)|selection of (?:studies|articles)|search and selection",
    "Forest plot": r"forest[ -]?(?:plots?|diagrams?)|forestplots?",
    "Funnel plot": r"funnel[ -]?(?:plots?|graphs?)",
    "Network plot": r"network (?:diagrams?|plots?|graphs?|geometry|maps?)|evidence network|network of (?:comparisons|interventions|treatments)",
    "DAG / conceptual framework": r"DAGs?|directed acyclic graphs?|causal diagrams?|conceptual (?:models?|diagrams?|frameworks?)|logic models?|theoretical frameworks?",
    "Risk of bias traffic light": r"traffic[ -]light|robvis|risk of bias (?:plots?|graphs?|su[m]+ary|figures?|charts?|diagrams?|visuali[sz]ation)|(?:summary|plot|graph) of (?:the )?risk of bias",
    "Heatmap / map": r"heat[ -]?maps?|maps?|geograph\w+ distribution|spatial distribution|choropleth",
    "Timeline / box": r"timelines?|time lines?|box[ -]?(?:plots?|and[ -]whisker)|box(?:es)?",
})
LIMITS = pdf.patterns({
    "Heterogeneity": r"heterogen\w*|inconsisten\w*|between-study (?:variation|variability)",
    "Residual confounding": r"(?:unmeasured|residual|uncontrolled|unobserved|potential) confound\w*|confounding (?:bias|factors?)|unadjusted confound\w*",
    "Selection or publication bias": r"(?:(?:study |sample )?selection|publication|reporting|sampling|non-response|language|small-study) (?:bias\w*|effects?)|selective (?:reporting|publication)|funnel plot asymmetry",
    "Measurement error or self-report": r"misclassif\w*|measurement (?:errors?|bias)|recall bias|self[ -]report\w*|information bias|measurement (?:inaccuracy|imprecision)",
    "Reverse causality or cross-sectional design": r"reverse causa\w*|cross[ -]sectional|temporality|temporal ordering|causal direction",
    "LMIC or generalizability gap": r"LMICs?|low[ -](?:and middle[ -])?income|high[ -]income|generali[sz]ab\w*|external validity|representativeness|underrepresent\w*|transferability|geographic\w* (?:bias|gap|restriction)",
    "Small sample or low certainty": r"small (?:study |sample|number|studies|cohort)\w*|limited (?:sample|number|power|evidence)|few (?:studies|trials)|(?:low|very low|poor|limited)[ -](?:quality|certainty)|underpowered|imprecision|wide confidence intervals?",
    "English-only or database restriction": r"English[ -](?:language|only)|(?:in|to|only) English|language (?:restrictions?|bias)|(?:restricted|limited|only|few|specific|selected|number of).{0,48}\bdatabases?|databases? (?:was|were) (?:limited|restricted)",
})
GAP = pdf.patterns({
    "unclear":r"unclear|unknown|uncertain|poorly understood",
    "scarcity":r"few (?:studies|reviews)|limited (?:evidence|data|research)|scarce|paucity|lack of|little is known",
    "gap":r"gaps?|unmet need|has not been|have not been|no (?:previous|prior|systematic|studies)",
    "inconsistency":r"conflicting|inconsistent|inconclusive|controversial|mixed (?:results|evidence)",
    "aim":r"we (?:aim|sought|conducted|review|examine|investigate)\w*|(?:aim|purpose|objective) of (?:this|our)|this (?:review|study) (?:aims?|examines?|explores?|evaluates?|provides?)",
})

# Conservative sentence-level constructions, with unresolved sentences retained.
PASSIVE = re.compile(r"\b(?:am|is|are|was|were|be|been|being|gets?|got)\s+(?:(?:not|also|often|previously|[a-z]+ly)\s+){0,2}(?:[a-z-]{3,}ed|shown|seen|found|given|made|known|taken|chosen|drawn|written|done|built|undertaken|held|kept|sought|run|understood|based)\b",re.I)
ACTIVE = re.compile(r"\b(?:(?:we|they|I|authors|studies|researchers|investigators|participants|reviews|results|findings|data)\s+(?:(?:also|therefore|further|[a-z]+ly|have|had|can|may|could)\s+){0,2}(?:[a-z-]{3,}ed|find|found|show|report|suggest|indicate|observe|provide|use|assess|recommend|identify|review|aim|include|estimate|describe|compare|consider|examine|present|argue|propose|explore|discuss|conduct|evaluate|see|conclude|need|support)|(?:study|analysis|review|paper|evidence|research|work|model|intervention|report|approach|it|this)\s+(?:shows|suggests|indicates|provides|supports|finds|uses|examines|presents|aims|includes|reports|describes|demonstrates|highlights|explores|reviews|identifies|estimates|found|showed|reported|included))\b",re.I)
ABBR = re.compile(r"\b(?:e\.g|i\.e|et al|Fig|Figs|Eq|Ref|Dr|Prof|Mr|Ms|vs|etc|No|approx|U\.S|U\.K|[A-Z])\.(?=\s)")
SPLIT = re.compile(r"(?<=[.?!])\s+(?=[“\"‘'(\[]?[A-Z0-9])")
END_PUNCT = re.compile(r"[.?!][\"”’)\]]*$")


def sentences(prose):
    for line in prose:
        if len(line)<18 or pdf.BOILER.search(line) or line.count("<br>")>2:
            continue
        for s in SPLIT.split(ABBR.sub(lambda m:m[0][:-1]+"∯", line)):
            if END_PUNCT.search(s) and re.search(r"[a-z]{3}",s):
                size = len(pdf.WORD.findall(s))
                if 3<=size<=120:
                    yield s, size


def limitations(body, info):
    # Search full sections or local cue paragraphs. A generic discussion
    # opening in the digest is not by itself evidence of any limitation.
    selected, in_section, following = [], False, 0
    for pos, line, head, name in pdf.paragraphs(body):
        if head:
            if name == "limitations":
                in_section = True
            elif name or pdf.END.fullmatch(head) or re.match(r"(?i)^(?:implications|future|recommendations|perspectives|strengths|policy|concluding)",head):
                in_section = False
                following = 0
        if not line or pos<len(body)*.25:
            continue
        if pdf.LIMIT_CUE.search(line) or re.search(r"(?i)\b(?:should be interpreted (?:with|in)|limitations? (?:need|merit|warrant)|limited by|is a limitation|limitations? to (?:this|our))\b", line):
            following = 3
        if following or in_section:
            selected.append(line)
            following = max(0,following-1)
    if info["excerpt_sources"].get("limitations") in ("heading","paragraph cue"):
        selected.append(info["limitations_excerpt"])
    return pdf.normalized(" ".join(selected))


def mine(pair):
    row, info = pair
    cid = row["corpus_id"]
    if any(info[k]!=row[k] for k in pdf.FIELDS) or info["md_relative_path"] != pdf.md_path(row).relative_to(pdf.ROOT).as_posix():
        raise ValueError("Digest metadata mismatch "+cid)
    body, refs = pdf.parts(pdf.load_md(row))
    if not body or (pdf.wc(body),pdf.wc(refs)) != (info["body_word_count"],info["references_word_count"]):
        raise ValueError("Missing or stale extraction "+cid)
    words = info["body_word_count"]
    whole = pdf.normalized(pdf.plain(body))
    counts = Counter()
    contexts = []
    for hit in ALL_TERMS.finditer(whole):
        key = hit[0].lower().replace("game changer","game-changer").replace("revolutionise","revolutionize")
        counts[key]+=1
        if key=="landscape":
            context = whole[max(0,hit.start()-70):hit.end()+70]
            contexts.append(dict(context=context, usage="domain or literal" if DOMAIN.search(context) else "other or unresolved"))
    lens = []
    voices = Counter()
    clean = pdf.PICTURE.sub("",body)
    prose = (s for _,s,_,_ in pdf.paragraphs(clean) if s)
    for sentence, size in sentences(prose):
        lens.append(size)
        active, passive = bool(ACTIVE.search(sentence)), bool(PASSIVE.search(sentence))
        voices["mixed" if active and passive else "active_only" if active else "passive_only" if passive else "unresolved"]+=1
    caps = pdf.captions(body)
    visual = Counter()
    lengths = {}
    for kind, lines in caps.items():
        if len(lines)!=info[kind+"_count"] or lines[:15]!=info[kind+"_captions"]:
            raise ValueError("Caption mismatch "+cid)
        lengths[kind] = [len(pdf.WORD.findall(line)) for line in lines]
        for line in lines:
            visual.update(k for k,rx in VISUAL.items() if rx.search(pdf.normalized(line)))
    framing = limitations(clean, info)
    return dict(corpus_id=cid, words=words, terms=dict(sorted(counts.items())), sentence_lengths=lens,
                voice=dict(voices), landscape_contexts=contexts, visual=dict(visual), caption_lengths=lengths,
                limitation_categories=[k for k,rx in LIMITS.items() if rx.search(framing)],
                limitation_context=bool(framing), gap_cues=[k for k,rx in GAP.items() if rx.search(info["intro_excerpt"])])


def ratio(a, b, factor=100):
    return round(factor*a/b, 4) if b else None


def distribution(values):
    a = sorted(values)
    if not a:
        return dict(n=0, mean=None, median=None, q1=None, q3=None, iqr=None, max=None)
    q1, median, q3 = st.quantiles(a, n=4, method="inclusive") if len(a)>1 else a*3
    return dict(n=len(a), mean=round(st.mean(a),4), median=median, q1=q1, q3=q3, iqr=q3-q1, max=a[-1])


def prevalence(group, field, labels):
    out = {}
    for label in labels:
        ids = [r["corpus_id"] for r in group if label in r[field]]
        out[label] = dict(count=len(ids), pct=ratio(len(ids),len(group)), corpus_ids=ids)
    return out


def voice(group):
    n = sum(len(r["sentence_lengths"]) for r in group)
    categories = ("active_only","passive_only","mixed","unresolved")
    counts = {k:sum(r["voice"].get(k,0) for r in group) for k in categories}
    we = sum(r["terms"].get("we",0) for r in group)
    return dict(sentences=n, counts=counts, pct={k:ratio(v,n) for k,v in counts.items()},
                active_signal_pct=ratio(counts["active_only"]+counts["mixed"],n),
                passive_signal_pct=ratio(counts["passive_only"]+counts["mixed"],n),
                we_count=we, we_per_1000=ratio(we,sum(r["words"] for r in group),1000),
                papers_using_we=sum("we" in r["terms"] for r in group))


def language(group):
    words = sum(r["words"] for r in group)
    result = {}
    for key, terms in LEXICON.items():
        def frequency(names):
            occurrences = [sum(r["terms"].get(t,0) for t in names) for r in group]
            hits = sum(v>0 for v in occurrences)
            return dict(count=sum(occurrences), per_1000_words=ratio(sum(occurrences),words,1000),
                        papers=hits, paper_pct=ratio(hits,len(group)))
        result[key] = dict(**frequency(terms), terms={t:frequency([t]) for t in terms})
    uses = Counter(c["usage"] for r in group for c in r["landscape_contexts"])
    return dict(body_words=words, sentence_words=distribution(n for r in group for n in r["sentence_lengths"]),
                markers=result, voice=voice(group), landscape_usage=dict(uses))


def methodology(group):
    return dict(papers=len(group), reporting_guidelines=prevalence(group,"reporting_guidelines",pdf.GUIDELINES),
                biostat_epi_methods=prevalence(group,"biostat_epi_methods",pdf.METHODS))


def exemplars(rows):
    """Rank observable features only. No citation, prestige or quality weighting."""
    eligible = [r for r in rows if not r["probable_supplement"]]
    scores = {
        "topic_entry_and_gap_framing": lambda r:{"distinct_intro_cues":len(r["gap_cues"])},
        "section_and_paragraph_architecture": lambda r:{"canonical_sections":len(r["sections"])},
        "surface_language_and_register": lambda r:{"distinct_hedges_and_transitions":sum(t in r["terms"] for t in LEXICON["hedges"]+LEXICON["transitions"])},
        "argumentation_and_evidence_synthesis": lambda r:{"guideline_and_tool_labels":len(r["reporting_guidelines"])},
        "interpretation_boundaries_and_limitations": lambda r:{"limitation_categories":len(r["limitation_categories"])},
        "figure_table_and_visual_synergy": lambda r:{"visual_archetypes":len(r["visual"])},
        "domain_specific_methodological_rigor": lambda r:{"method_labels":len(r["biostat_epi_methods"])},
    }
    def top(group, fn, size):
        ranking = []
        for r in group:
            justification = fn(r)
            score = sum(justification.values())
            if score:
                ranking.append(dict(**{k:r[k] for k in ("corpus_id","journal_name","publication_year","doi","title","folder")},
                                    score=score, quantitative_justification=justification))
        return sorted(ranking,key=lambda v:(-v["score"],v["corpus_id"]))[:size]
    ranked = {k:top(eligible,fn,5) for k,fn in scores.items()}
    ranked["methodology_by_folder"] = {f:top([r for r in eligible if r["folder"]==f], scores["domain_specific_methodological_rigor"],3)
                                       for f in sorted({r["folder"] for r in rows})}
    return ranked


def summarize(rows):
    n = len(rows)
    general = dict(papers=n, pages=sum(r["page_count"] for r in rows), journals=len({r["journal_name"] for r in rows}),
                   body_words=sum(r["words"] for r in rows), references_words=sum(r["references_word_count"] for r in rows),
                   body_words_per_paper=distribution(r["words"] for r in rows),
                   detected_bibliographies=sum(r["references_word_count"]>0 for r in rows),
                   probable_supplements=[r["corpus_id"] for r in rows if r["probable_supplement"]],
                   quartiles=dict(Counter(r["jcr_quartile"] for r in rows)),
                   years=dict(sorted(Counter(r["publication_year"] for r in rows).items())))
    subgroup = {}
    for style in sorted({r["detected_review_subtype"] for r in rows}):
        group = [r for r in rows if r["detected_review_subtype"]==style]
        subtype = dict(count=len(group), share_pct=ratio(len(group),n), voice=voice(group))
        for k,field in [("body_words","words"),("pages","page_count"),("figures","figure_count"),("tables","table_count")]:
            subtype["median_"+k] = st.median(r[field] for r in group)
        subgroup[style] = subtype
    architecture = prevalence(rows,"sections",pdf.SECTIONS)
    for key, summary in architecture.items():
        hits = [r["sections"][key] for r in rows if key in r["sections"]]
        for field in ("relative_position","word_share"):
            summary["median_"+field+"_pct"] = round(st.median(x[field] for x in hits)*100,3) if hits else None
    methods = dict(all=methodology(rows), by_folder={f:methodology([r for r in rows if r["folder"]==f])
                                                   for f in sorted({r["folder"] for r in rows})})
    visuals = {kind:dict(count_per_paper=distribution(r[kind+"_count"] for r in rows),
                         caption_words=distribution(w for r in rows for w in r["caption_lengths"][kind])) for kind in ("figure","table")}
    visuals["archetypes"] = prevalence(rows,"visual",VISUAL)
    for key,value in visuals["archetypes"].items():
        value["caption_count"] = sum(r["visual"].get(key,0) for r in rows)
    categories = prevalence(rows,"limitation_categories",LIMITS)
    contexts = sum(r["limitation_context"] for r in rows)
    for cat in categories.values():
        cat["pct_among_contexts"] = ratio(cat["count"],contexts)
    evidence = {}
    for r in rows:
        evidence[r["corpus_id"]] = {k:r[k] for k in ("doi","words","detected_review_subtype","terms","voice","landscape_contexts",
                                                        "visual","caption_lengths","limitation_categories","limitation_context","gap_cues")}
        evidence[r["corpus_id"]]["sentence_words"] = distribution(r["sentence_lengths"])
    main = [r for r in rows if not r["probable_supplement"]]
    return dict(corpus=general, review_subtypes=subgroup, macro_sections=architecture, language=language(rows),
                methodology=methods, visuals=visuals, limitations=dict(papers_with_context=contexts,categories=categories),
                topic_entry=prevalence(rows,"gap_cues",GAP), exemplars=exemplars(rows),
                sensitivity_excluding_probable_supplements=dict(papers=len(main),pages=sum(r["page_count"] for r in main),
                    language=language(main),methodology=methodology(main),macro_sections=prevalence(main,"sections",pdf.SECTIONS),
                    median_body_words=st.median(r["words"] for r in main)),
                per_paper_evidence=evidence, definitions=DEFINITIONS)


DEFINITIONS = {
    "scope": "All indexed files, including supplements. Source type is inferred from opening PDF text. The six subtype labels are heuristic bins based on indexed title, abstract and domain, not verified study designs.",
    "words": "Unicode letter or number sequences, allowing internal apostrophes and hyphens. All extracted non-bibliography text, including captions, tables and front matter in the PDF. YAML, markup, link destinations and numeric citation clusters are stripped. References use paired HTML comments. Missing bibliography means zero detected words.",
    "sections": "First detected macro heading, including named proxies (e.g. Summary, Background, Search strategy, Findings, Future directions) and abstract text matches. Stop at next macro or back matter, with sibling boundaries for introductory and closing sections. Fractions use body word offsets and total body words. Medians condition on detection. Unlabelled introductory prose and limitation cue paragraphs only contribute to excerpts, not heading frequency.",
    "sentences": "Pooled punctuation-delimited prose segments with 3 to 120 words and lowercase prose. Excludes headings, marked picture text, recognized captions, table rows, boilerplate and fragments. Common abbreviations protected. Layout and initials can alter segmentation. Includes supplementary prose where present.",
    "lexicon": "Case-insensitive whole words and phrases in normalized body text. Rates are pooled hits per 1000 body words. Game changer includes hyphen and space, revolutionize includes British spelling. Terms can have non-rhetorical senses. Landscape uses local domain cues within 70 characters on each side. Other uses are unresolved. No attribution of AI authorship or causal validity.",
    "voice": "Sentence-level regex signals, not a syntactic parse. Active requires selected subject and finite verb patterns. Passive requires an auxiliary and a participle pattern. Signal percentages both include mixed sentences. We is a separate whole-word count across the full body.",
    "methods": "Any matched body mention, including captions and tables, not evidence of use, compliance or methodological quality. Parent labels may overlap extensions. TARGET requires reporting context. Full expressions are in the scripts.",
    "visuals": "Distinct labelled captions per type, prefix and number, including supplementary labels. Digest samples capped at 15, aggregates uncapped. Word counts include the label. Multi-label archetypes are caption cues. PRISMA flow includes study selection diagrams, risk-of-bias includes summary charts. Unlabelled and image-only objects may be missed.",
    "limitations": "Multi-label cues in limitation sections or local limitation paragraphs and up to three following paragraphs. Explicit excerpts also included. Generic discussion openings alone do not qualify. Prevalence uses all papers, plus a conditional rate among detected contexts.",
    "ranking": "Top five non-supplement candidates per dimension by descending feature count then ascending ID. Domain lists take three. Feature richness is a screening aid, not a quality score.",
    "quantiles": "Inclusive linear interpolation at (n - 1) p. All pct fields are percentages. Empty distributions use null."
}
SHORT = {
    "narrative_or_commission_review":"Narrative / commission",
    "methodological_tutorial_or_framework":"Methods / framework",
    "systematic_review_meta_analysis":"Systematic / meta-analysis",
    "network_meta_analysis":"Network meta-analysis",
    "scoping_review":"Scoping", "umbrella_review":"Umbrella",
}
DOMAINS = ["Causal inference", "Study design", "Evidence synthesis", "Infectious disease", "Chronic disease", "Environmental health", "Global health"]
LABELS = ["Topic entry", "Section architecture", "Register", "Evidence synthesis", "Limitations", "Visuals", "Methods"]


def fmt(x, digits=1):
    return "—" if x is None else f"{x:,.{digits}f}".rstrip("0").rstrip(".") if digits else f"{x:,.0f}"


def interval(dist):
    return f"{fmt(dist['median'])} ({fmt(dist['q1'])}–{fmt(dist['q3'])})"


def markdown(data):
    c, lang, methods = data["corpus"], data["language"], data["methodology"]
    n, sw, marks = c["papers"], lang["sentence_words"], lang["markers"]
    checks = data["sensitivity_excluding_probable_supplements"]
    lines = []
    def paragraph(s):
        lines.extend([s,""])
    def table(labels, rows):
        lines.append("| " + " | ".join(labels) + " |")
        lines.append("|:---|"+"---:|"*(len(labels)-1))
        for row in rows:
            lines.append("| "+" | ".join(str(v).replace("|",r"\|") for v in row)+" |")
        lines.append("")
    paragraph("# Writing and evidence synthesis across the EPB corpus")
    paragraph(f"**{n} indexed PDFs · {c['pages']:,} pages · {c['journals']} journals · {c['body_words']:,} body words**")
    paragraph(f"The median file contains **{fmt(c['body_words_per_paper']['median'])} body words**. Across {sw['n']:,} eligible sentences, the median is **{interval(sw)} words** and the mean is **{fmt(sw['mean'])}**. The ten hedge expressions occur **{fmt(marks['hedges']['per_1000_words'],2)} times per 1,000 words**.")
    paragraph(f"> **Source coverage.** Opening-page text flags {len(c['probable_supplements'])} probable supplements. All files contribute to the main estimates. A separate check on the remaining {checks['papers']} files yields a median of {fmt(checks['median_body_words'])} body words and {fmt(checks['language']['markers']['hedges']['per_1000_words'],2)} hedge hits per 1,000 words. Bibliographies were detected in {c['detected_bibliographies']} files. The supplied collection includes empirical and methods articles, so subtype labels should be read as approximate groupings.")
    paragraph("## 1. Review profiles")
    paragraph("Rows report medians within each inferred subtype. Parentheses in distribution summaries show the 25th and 75th percentiles.")
    groups = sorted(data["review_subtypes"].items(),key=lambda p:-p[1]["count"])
    table(["Profile","Files","Share (%)","Body words","Pages","Figures","Tables"],
          ([SHORT[k],v["count"],fmt(v["share_pct"])]+[fmt(v["median_"+f]) for f in ("body_words","pages","figures","tables")] for k,v in groups))
    paragraph("## 2. Section architecture and gap framing")
    paragraph("Start and length are median percentages of body words among files where the section was detected. Headings can be absent in unstructured reviews. Structured abstracts can match indexed abstract text.")
    table(["Section","Files","Coverage (%)","Start (%)","Length (%)"],
          ([k.capitalize() if k!="intro" else "Introduction",v["count"],fmt(v["pct"]),fmt(v["median_relative_position_pct"]),fmt(v["median_word_share_pct"])] for k,v in data["macro_sections"].items()))
    paragraph("**Introductory excerpts with gap or purpose cues**  \n" + " · ".join(f"{k.capitalize()} {v['count']}" for k,v in data["topic_entry"].items()) + ". Categories can overlap.")
    paragraph("## 3. Academic register")
    paragraph("Marker rates use all body words outside detected bibliographies. Sentence estimates use punctuation-delimited prose, excluding recognized captions, table rows and fragments. The word lists measure wording, not the validity of a causal claim.")
    table(["Marker family","Hits","Files","Hits / 1,000 words"],
          ([k.replace("_"," ").capitalize(),f"{v['count']:,}",v["papers"],fmt(v["per_1000_words"],3)] for k,v in marks.items()))
    for name, title in [("hedges","Hedges"),("associational","Associational wording"),("causal","Causal wording"),("transitions","Transitions")]:
        paragraph("**"+title+"**  \n"+" · ".join(f"{k} {v['count']:,}" for k,v in sorted(marks[name]["terms"].items(), key=lambda p:-p[1]["count"])))
    paragraph("### Voice and first person")
    paragraph("The active and passive columns use selected subject–verb and auxiliary–participle patterns. Both include mixed sentences. Unresolved sentences match neither pattern. First-person rates use all body words.")
    table(["Profile","Sentences","Active (%)","Passive (%)","Mixed (%)","Unresolved (%)","We / 1,000"],
          ([label,f"{v['sentences']:,}",fmt(v["active_signal_pct"]),fmt(v["passive_signal_pct"]),fmt(v["pct"]["mixed"]),fmt(v["pct"]["unresolved"]),fmt(v["we_per_1000"],2)]
           for label,v in [("All files",lang["voice"])]+[(SHORT[k],v["voice"]) for k,v in groups]))
    paragraph("### Hype-word audit")
    table(["Expression","Hits","Files","Hits / 1,000 words"],
          ([k,v["count"],v["papers"],fmt(v["per_1000_words"],4)] for k,v in sorted(marks["hype_audit"]["terms"].items(),key=lambda p:-p[1]["count"])))
    uses = lang["landscape_usage"]
    paragraph(f"Local cues identify {uses.get('domain or literal',0)} potentially literal or technical uses of *landscape*. The other {uses.get('other or unresolved',0)} uses remain unclassified. The JSON retains their contexts. Lexical incidence alone cannot establish hype or AI authorship.")
    paragraph("## 4. Reporting and methodological signals")
    paragraph("Each cell counts files with at least one mention. A mention can describe prior work, and guideline extensions can overlap their parent labels. Counts do not establish compliance.")
    folders = list(methods["by_folder"].items())
    paragraph(" · ".join(f"**{f[:2]}** {name} (n = {v['papers']})" for name,(f,v) in zip(DOMAINS,folders)))
    for field, label in [("reporting_guidelines","Guideline or appraisal tool"),("biostat_epi_methods","Method or metric")]:
        table([label,"All","%"]+[f[:2] for f,_ in folders],
              ([k,v["count"],fmt(v["pct"])]+[group[field][k]["count"] for _,group in folders]
               for k,v in sorted(methods["all"][field].items(), key=lambda p:-p[1]["count"])))
    paragraph("## 5. Figures and tables")
    paragraph("Counts use unique caption labels, including supplementary labels, before truncating digest samples. Image-only items may be missed. Caption lengths include labels.")
    table(["Type","Per file, median (Q1–Q3)","Max","Captions","Caption words, median (Q1–Q3)"],
          ([k.title(),interval(v["count_per_paper"]),v["count_per_paper"]["max"],v["caption_words"]["n"],interval(v["caption_words"])] for k in ("figure","table") for v in [data["visuals"][k]]))
    table(["Caption cue","Captions","Files","Coverage (%)"],
          ([k,v["caption_count"],v["count"],fmt(v["pct"])] for k,v in sorted(data["visuals"]["archetypes"].items(),key=lambda p:-p[1]["count"])))
    paragraph("Archetypes can overlap. Flow cues include selection diagrams. Risk-of-bias cues include summary charts.")
    paragraph("## 6. Interpretation and limitations")
    lim = data["limitations"]
    paragraph(f"Limitation headings or local cues supplied text in {lim['papers_with_context']} files. A general discussion opening alone does not qualify. Categories can co-occur, and a missing cue does not imply an absent limitation.")
    table(["Category","Files","All files (%)","Among contexts (%)"],
          ([k,v["count"],fmt(v["pct"]),fmt(v["pct_among_contexts"])] for k,v in sorted(lim["categories"].items(),key=lambda p:-p[1]["count"])))
    paragraph("## 7. Candidates for close reading")
    paragraph("These are the highest feature counts in each dimension after excluding probable supplements. Ties use corpus ID order. The JSON provides five candidates per dimension and three methods candidates per domain. Rankings measure breadth of signals and require qualitative review.")
    table(["Dimension","Paper","Journal and year","Quantitative basis","DOI"],
          ([label,r["corpus_id"],f"{r['journal_name']} ({r['publication_year']})",f"{r['score']} {next(iter(r['quantitative_justification'])).replace('_',' ')}",f"[{r['doi']}](https://doi.org/{r['doi']})"]
           for label,items in zip(LABELS,data["exemplars"].values()) for r in items[:1]))
    paragraph("## Scope and reproducibility")
    supps = ", ".join(c["probable_supplements"]) + "." if c["probable_supplements"] else "None (0/272 flagged)."
    paragraph("**Probable supplementary files**  \n" + supps)
    paragraph("Word counts include PDF front matter, tables, captions and appendices. They exclude YAML, markup and detected references. Multi-column layout, mathematical notation and missing text layers can affect reading order and counts. Quantiles use inclusive linear interpolation. The companion JSON contains per-file evidence, identifiers, rates, definitions and sensitivity results.")
    return "\n".join(lines)


def main():
    started = time.perf_counter()
    index = pdf.read_rows()
    digests = [json.loads(line) for line in pdf.DIGEST.read_text("utf-8").splitlines()]
    if [r["corpus_id"] for r in index] != [r["corpus_id"] for r in digests]:
        raise ValueError("Missing, duplicate or out-of-order digests")
    if set(pdf.OUT.rglob("*.md")) != {pdf.md_path(r) for r in index}:
        raise ValueError("Converted file set differs from index")
    with ProcessPoolExecutor(max_workers=min(8,os.cpu_count() or 4)) as pool:
        evidence = list(pool.map(mine, zip(index,digests)))
    rows = [a | b for a,b in zip(digests,evidence)]
    result = summarize(rows)
    expected_pages = sum(int(r.get("page_count") or 0) for r in index)
    if result["corpus"]["pages"] != expected_pages or sum(v["count"] for v in result["review_subtypes"].values()) != len(index):
        raise ValueError("Corpus total mismatch")
    summary = markdown(result)
    pdf.write_json(OUTPUT,result)
    SUMMARY.write_text(summary,encoding="utf-8",newline="\n")
    print(f"Verified and mined {len(rows)} files in {time.perf_counter()-started:.2f}s")
    print(result["corpus"])
    print(result["language"]["sentence_words"])


if __name__ == "__main__":
    main()
