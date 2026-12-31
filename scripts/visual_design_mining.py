"""Measure published graphics in the indexed EPB corpus. Run with Python 3.11."""
import os
os.environ["OMP_NUM_THREADS"] = os.environ["MKL_NUM_THREADS"] = "1"
import json
import re
import math
from pathlib import Path
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np
import pymupdf as pdf

OUT = Path(__file__).resolve().parents[1] / "distillation"
ROOT = OUT.parents[1]
JSON = OUT / "visual_design_metrics.json"
MM = 25.4 / 72
GROUPS = {
    "Lancet_Group": "The Lancet Digital Health|The Lancet Global Health|The Lancet Infectious Diseases|The Lancet Public Health",
    "BMJ_Group": "BMJ|BMJ Global Health|Journal of Epidemiology and Community Health",
    "Nature_Springer_BMC": "BMC Infectious Diseases|BMC Medical Research Methodology|BMC Medicine|BMC Public Health|Environmental Health|European Journal of Epidemiology|Globalization and Health|Health Research Policy and Systems|Implementation Science|Infectious Diseases of Poverty|International Journal for Equity in Health|International Journal of Behavioral Nutrition and Physical Activity|Journal of Exposure Science & Environmental Epidemiology|Population Health Metrics|Trials|npj Digital Medicine",
    "JAMA_Group": "JAMA Network Open",
    "PLOS_Group": "PLOS Medicine|PLOS Neglected Tropical Diseases",
    "Oxford_Group": "American Journal of Epidemiology|Biometrika|Biostatistics|Clinical Infectious Diseases|Epidemiologic Reviews|International Journal of Epidemiology|Journal of Infectious Diseases",
    "Wiley_Group": "Biometrical Journal|Biometrics|Cochrane Database of Systematic Reviews|Obesity Reviews|Statistics in Medicine",
    "EHP_CDC_WHO_JMIR_Frontiers_Other": "Annual Review of Public Health|Bulletin of the World Health Organization|Cancer Epidemiology, Biomarkers & Prevention|Emerging Infectious Diseases|Environment International|Environmental Health Perspectives|Epidemiology|Eurosurveillance|Frontiers in Public Health|International Journal of Infectious Diseases|Journal of Clinical Epidemiology|Journal of Global Health|Journal of Medical Internet Research|Social Science & Medicine|Statistical Methods in Medical Research",
}
FAMILY = {j: k for k,v in GROUPS.items() for j in v.split("|")}
CAP = re.compile(r"^\s*fig(?:ure)?\.?\s*([1-9]\d?)\b(?!\s+(?:shows?|presents?|illustrates?|depicts?|displays?|summari[sz]es?|is|provides?|reports?|compares?|describes?|demonstrates?)\b)", re.I)
ROLES = ("body", "figure_proxy", "caption_start")
CLASSES = ("single", "one_and_a_half", "double")

def index():
    rows = [json.loads(x) for x in (OUT/"distillation_index.jsonl").read_text(encoding="utf-8-sig").splitlines()]
    assert len(rows) == len({r["relative_path"] for r in rows}) == 272
    assert {r["corpus_id"] for r in rows} == {f"EPB-{i:03}" for i in range(1,273)}
    assert {r["journal_name"] for r in rows} == set(FAMILY) and len(FAMILY)==53
    return rows

@lru_cache(None)
def font(name):
    s = re.sub(r"^[A-Z]{6}\+", "", name)
    key = re.sub("[^a-z0-9]", "", s.lower())
    for pattern, label in [
        ("arial","Arial"),("helv","Helvetica"),("nimbuss|nimbussans","Nimbus Sans"),
        ("myriad","Myriad"),("calibri","Calibri"),("times|nimbusr|newroman","Times"),
        ("stix","STIX"),("dejavu","DejaVu"),("minion","Minion"),("frutiger","Frutiger"),
        ("advtt","AdvTT (encoded)"),("univers","Univers"),("gulliver","Gulliver"),
        ("stone(sans|san)","Stone Sans"),("stoneser","Stone Serif"),("opensans","Open Sans"),
        ("sourcesans","Source Sans"),("sourceserif","Source Serif"),("cambria","Cambria"),
        ("liberationsans","Liberation Sans"),("liberationserif","Liberation Serif")]:
        if re.search(pattern,key):
            return label
    return re.split(r"[-,]|Bold|Italic|Regular|Roman|Medium|Light|Book",s)[0].encode("ascii","ignore").decode().replace("|","").strip() or "Unidentified"

@lru_cache(65536)
def chromatic(rgb):
    if len(rgb)!=3 or max(rgb)-min(rgb)<=.08 or not .06 < sum(a*b for a,b in zip(rgb,(.2126,.7152,.0722))) < .94:
        return None
    return "#" + "".join(f"{min(255,max(0,round(c*255))):02X}" for c in rgb)

def lines(page):
    for b in page.get_text("dict",flags=pdf.TEXTFLAGS_DICT & ~pdf.TEXT_PRESERVE_IMAGES)["blocks"]:
        for line in b.get("lines",[]):
            spans = line["spans"]
            yield CAP.match("".join(s["text"] for s in spans)), spans

def measure(r):
    pdf.TOOLS.mupdf_display_errors(False)
    pdf.TOOLS.mupdf_display_warnings(False)
    a = {k:r[k] for k in ("corpus_id","journal_name","publication_year","doi","domain_title","jcr_quartile")}
    a["family"] = FAMILY[r["journal_name"]]
    sizes = {k:Counter() for k in ROLES}
    fonts = {k:Counter() for k in ROLES}
    widths, colors = Counter(),Counter()
    page_colors = {}
    candidates, geometry, captions, images = [],[],set(),[]
    with pdf.open(ROOT/r["relative_path"]) as doc:
        for p in doc:
            geometry.append((p.rect.width*MM,p.rect.height*MM))
            nums = {int(m[1]) for m,_ in lines(p) if m}
            captions.update(nums)
            info = p.get_image_info(xrefs=True)
            boxes = []
            for im in info:
                box = pdf.Rect(im["bbox"])
                w,h = box.width*MM,box.height*MM
                if w>=35 and h>=20 and math.isfinite(w+h):
                    boxes.append(tuple(box))
                    images.append(dict(page=p.number+1,width_mm=round(w,4),height_mm=round(h,4),
                        aspect=round(h/w,5),dpi=round(im["width"]*25.4/w,3),
                        column=CLASSES[0 if w<=95 else 1 if w<=135 else 2]))
            if nums or info or len(p.get_cdrawings())>=25:
                candidates.append((0 if nums else 1 if boxes else 2 if not info else 3,p.number,boxes))
        selected = {i:b for _,i,b in sorted(candidates)[:8]}
        for p in doc:
            sampled = p.number in selected
            if sampled:
                current = set()
                for path in p.get_drawings():
                    for kind in ("color","fill"):
                        rgb = path.get(kind)
                        if rgb and path.get("stroke_opacity" if kind=="color" else "fill_opacity",1)!=0:
                            c = chromatic(tuple(rgb))
                            if c:
                                colors[c]+=1
                                current.add(c)
                    w = path.get("width")
                    if path.get("color") and w and w>0 and math.isfinite(w) and path.get("stroke_opacity",1)!=0:
                        widths[round(w,6)]+=1
                page_colors[str(p.number+1)] = sorted(current)
            for m,spans in lines(p):
                for s in spans:
                    z = round(s["size"],3)
                    if not s["text"].strip() or not 0<z<200:
                        continue
                    l,t,u,v = s["bbox"]
                    x,y = (l+u)/2,(t+v)/2
                    inside = any(x0<=x<=x1 and y0<=y<=y1 for x0,y0,x1,y1 in selected.get(p.number,()))
                    if m and sampled:
                        role="caption_start"
                    elif sampled and (inside or 5<=z<=9.5):
                        role="figure_proxy"
                    else:
                        role=None
                    if role:
                        sizes[role][z]+=1
                        fonts[role][font(s["font"])]+=1
                    if not m and not inside and 8<=z<=13 and len(s["text"].strip())>=30 and .07*p.cropbox.height<y<.93*p.cropbox.height:
                        role="body"
                    else:
                        continue
                    sizes[role][z]+=1
                    fonts[role][font(s["font"])]+=1
    w,h = np.median(geometry,axis=0)
    a.update(pages=len(geometry),width_mm=round(float(w),4),height_mm=round(float(h),4),
             sampled_pages=sorted(i+1 for i in selected),eligible_pages=len(candidates),
             figure_count=len(captions),caption_numbers=sorted(captions),rasters=images,
             stroke_histogram_pt=widths,colors=colors,page_colors=page_colors,font_counts=fonts,size_histograms_pt=sizes)
    return a

def extract():
    rows=index()
    with ProcessPoolExecutor(max_workers=min(6,os.cpu_count() or 1)) as pool:
        papers=[]
        for i,a in enumerate(pool.map(measure,rows),1):
            papers.append(a)
            if i%20==0 or i==272:
                print(f"Processed {i}/272",flush=True)
    return papers


# Machado et al. (2009), maximal severity, applied to linear sRGB.
VISION = {
    "normal":np.eye(3),
    "deuteranopia":np.array([[.367322,.860646,-.227968],[.280085,.672501,.047413],[-.011820,.042940,.968881]]),
    "protanopia":np.array([[.152286,1.052583,-.204868],[.114503,.786281,.099216],[-.003882,-.048116,1.051998]]),
    "grayscale":np.tile([.2126,.7152,.0722],(3,1))
}

def lab(hexes,mode="normal"):
    rgb=np.array([list(bytes.fromhex(c[1:])) for c in hexes])/255
    linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    simulated=np.clip(linear @ VISION[mode].T,0,1)
    xyz=simulated @ np.array([[.4124564,.3575761,.1804375],[.2126729,.7151522,.072175],
                              [.0193339,.119192,.9503041]]).T/[.95047,1,1.08883]
    x,y,z=np.where(xyz>(6/29)**3,np.cbrt(xyz),xyz*841/108+4/29).T
    return np.stack([116*y-16,500*(x-y),200*(y-z)],axis=1)

def audit(colors):
    if len(colors)<2:
        return None
    i,j=np.triu_indices(len(colors),1)
    result={}
    for mode in VISION:
        pts=lab(colors,mode)
        d=np.linalg.norm(pts[i]-pts[j],axis=1)
        k=d.argmin()
        result[mode]=dict(min_delta_e76=round(float(d[k]),2),pair=[colors[i[k]],colors[j[k]]],
                          pairs_below_10=int(sum(d<10)))
    return result

def palette(rows):
    hits,docs=Counter(),Counter()
    for r in rows:
        hits.update(r["colors"])
        docs.update(r["colors"].keys())
    keys=sorted(hits,key=lambda c:(-docs[c],-hits[c],c))
    if not keys:
        return []
    pts=lab(keys)
    remaining=np.ones(len(keys),bool)
    clusters=[]
    for i,c in enumerate(keys):
        if not remaining[i]:
            continue
        mask=remaining & (np.linalg.norm(pts-pts[i],axis=1)<12)
        members={keys[k] for k in np.flatnonzero(mask)}
        remaining[mask]=False
        clusters.append(dict(hex=c,papers=sum(not members.isdisjoint(r["colors"]) for r in rows),
                             occurrences=sum(hits[x] for x in members)))
    return sorted(clusters,key=lambda a:(-a["papers"],-a["occurrences"],a["hex"]))[:10]

def stats(hist):
    if not hist:
        return {"n":0}
    values,counts=zip(*sorted((float(k),v) for k,v in hist.items()))
    cum=np.cumsum(counts)
    n=int(cum[-1])
    def quantile(p):
        pos=(n-1)*p
        lo,hi=np.searchsorted(cum,[math.floor(pos),math.ceil(pos)],side="right")
        return round(values[lo]+(values[hi]-values[lo])*(pos%1),4)
    return dict(n=n,**{k:quantile(p) for k,p in zip(("p10","q1","median","q3","p90"),(.1,.25,.5,.75,.9))},
                iqr=round(quantile(.75)-quantile(.25),4))

def distribution(rows,key):
    return stats(Counter(r[key] for r in rows))

def example(r):
    return {**{k:r[k] for k in ("corpus_id","journal_name","publication_year","doi","family","figure_count")},
            "raster_count":len(r["rasters"]),"median_dpi":distribution(r["rasters"],"dpi").get("median"),
            "colors":[x["hex"] for x in palette([r])[:6]]}

def richness(r):
    return (min(8,r["figure_count"])+min(6,len(r["rasters"]))+min(6,len(r["colors"])),
            len(r["sampled_pages"]),min(100,len(r["colors"])))

def summary(rows):
    rasters=[im for r in rows for im in r["rasters"]]
    colors=palette(rows)
    strokes=Counter()
    for r in rows:
        strokes.update(r["stroke_histogram_pt"])
    typography={}
    for role in ROLES:
        counts,sizes=Counter(),Counter()
        for r in rows:
            counts.update(r["font_counts"][role])
            sizes.update(r["size_histograms_pt"][role])
        typography[role]=dict(top_fonts=dict(counts.most_common(10)),size_pt=stats(sizes),
              papers=sum(bool(r["font_counts"][role]) for r in rows))
    vision=audit([c["hex"] for c in colors[:6]])
    for item in (vision or {}).values():
        item["exact_pair_pages"]=sum(set(item["pair"]).issubset(cs) for r in rows for cs in r["page_colors"].values())
    return dict(papers=len(rows),journals=dict(sorted(Counter(r["journal_name"] for r in rows).items())),
        pages=sum(r["pages"] for r in rows),sampled_pages=sum(len(r["sampled_pages"]) for r in rows),
        eligible_pages=sum(r["eligible_pages"] for r in rows),figure_count=sum(r["figure_count"] for r in rows),
        papers_with_captions=sum(bool(r["figure_count"]) for r in rows),
        page_geometry={k:distribution(rows,k) for k in ("width_mm","height_mm")},
        stroke_pt=stats(strokes),papers_with_strokes=sum(bool(r["stroke_histogram_pt"]) for r in rows),
        raster=dict(papers=sum(bool(r["rasters"]) for r in rows),placements=len(rasters),
            columns={k:sum(im["column"]==k for im in rasters) for k in CLASSES},
            **{k:distribution(rasters,k) for k in ("width_mm","height_mm","aspect","dpi")}),
        typography=typography,palette=colors,papers_with_color=sum(bool(r["colors"]) for r in rows),
        vision=vision,exemplar=example(max(rows,key=richness)))

def build(papers):
    return dict(corpus=summary(papers),families={k:summary([r for r in papers if r["family"]==k]) for k in GROUPS},
        domains={k:summary([r for r in papers if r["domain_title"]==k]) for k in sorted({r["domain_title"] for r in papers})},
        exemplars=list(map(example,sorted(papers,key=richness,reverse=True)[:12])),papers=papers)


METHODS = [
    "The index defines the 2024-2026 Q1-Q2 cohort. Family assignments follow the requested analytical groups, including Biometrics under Wiley. The Wiley group also includes Cochrane. The residual group combines multiple publishers. JAMA represents one article.",
    "Page dimensions are medians within papers, then across papers (25.4 mm per 72 pt). All pages contribute to raster detection and caption counts. A figure is estimated by a distinct number following a line-initial Figure or Fig. label within a paper. Some references may match, and unnumbered, outlined or rasterized captions can be missed.",
    "Up to eight pages per paper contribute vector and figure-text measurements. Priority follows caption matches, qualifying images, image-free pages with at least 25 paths, then other image pages, in document order within tiers. Page numbers are one-based.",
    "Raster placements have bounding boxes at least 35 mm wide and 20 mm high. Repeated placements and individual panels count separately. Horizontal effective dpi equals pixel width divided by displayed width in inches. Single-column widths are at most 95 mm, intermediate widths exceed 95 through 135 mm, and double-column widths exceed 135 mm.",
    "Positive visible stroke widths are pooled by path. Text is pooled by nonempty span. Body candidates contain at least 30 characters at 8-13 pt in the central 86% of page height, excluding caption starts and sampled raster interiors. Caption starts comprise matched first lines. Other sampled spans centered within qualifying images or measuring 5-9.5 pt form the figure proxy. The proxy can overlap body text and include tables and footnotes. Raster lettering is inaccessible. Encoded font labels do not identify a typeface.",
    "Vector paints require RGB range above 0.08 and weighted sRGB intensity strictly between 0.06 and 0.94 (weights 0.2126, 0.7152, 0.0722). Eight-bit colors are clustered within 12 CIELAB units of each seed, prioritizing document frequency, paint count, then hexadecimal order. Clusters are reranked by the same criteria. Seed colors are observed values. Page furniture and branding can contribute to both strokes and palettes.",
    "The audit uses Euclidean CIELAB distance (Delta E 1976, D65) for all 15 pairs of six seeds. Full-severity Machado matrices operate on linear sRGB with gamut clipping. Grayscale preserves relative luminance. A minimum below 10 is an exploratory warning, without a claim of accessibility compliance. Clustering enforces normal-vision separation. Exact co-occurrence on a page does not establish use in the same plot.",
    "Quantiles use linear interpolation across observations. Papers with many paths, spans or raster placements have greater influence on their respective summaries. Exemplar scores sum distinct caption numbers, raster placements and distinct colors capped at 8, 6 and 6 respectively. Ties favor more sampled pages, then more colors up to 100, then index order."
]

def report(data):
    c=data["corpus"]
    fam=data["families"]
    ras=c["raster"]
    out=["# Graphic design in epidemiology, biostatistics and public health",
         "## Corpus and principal findings",
         f"The analysis covered {c['papers']} articles from {len(c['journals'])} journals across seven domains. Of {c['pages']:,} pages, {c['eligible_pages']:,} met the sampling criteria and {c['sampled_pages']:,} contributed to vector and figure-text analysis. Caption matching identified {c['figure_count']} distinct numbered figures across {c['papers_with_captions']} articles.",
         f"Among {ras['placements']} raster placements in {ras['papers']} articles, {ras['columns']['double']} ({100*ras['columns']['double']/ras['placements']:.1f}%) exceeded 135 mm. Median width was {ras['width_mm']['median']:.1f} mm and median horizontal resolution was {ras['dpi']['median']:.0f} dpi. The measurements describe published PDFs and cannot establish submission requirements."]
    def table(header,rows):
        out.append("\n".join(["| "+" | ".join(map(str,row))+" |" for row in [header,["---"]*len(header),*rows]]))
    def fmt(v):
        return "NA" if v is None else f"{v:.3f}".rstrip("0").rstrip(".")
    def quant(s):
        return [f"{s['n']:,}"]+[fmt(s.get(k)) for k in ("p10","q1","median","q3","p90","iqr")]
    def med(s):
        return fmt(s.get("median"))
    def label(k):
        return "Other" if k.startswith("EHP") else k.replace("_Group","").replace("_"," / ")
    def fonts(t):
        return ", ".join(f"{k} ({v:,})" for k,v in list(t["top_fonts"].items())[:4])
    out.append("## Physical dimensions and typography")
    metrics=[("Page width (mm)",c["page_geometry"]["width_mm"]),("Page height (mm)",c["page_geometry"]["height_mm"]),
             ("Raster width (mm)",ras["width_mm"]),("Raster height (mm)",ras["height_mm"]),("Height / width",ras["aspect"]),
             ("Horizontal dpi",ras["dpi"]),("Stroke width (pt)",c["stroke_pt"])]
    roles=["Body","Figure proxy","Caption start"]
    metrics.extend((name+" (pt)",c["typography"][k]["size_pt"]) for k,name in zip(ROLES,roles))
    table(["Measure","N","P10","Q1","Median","Q3","P90","IQR"],[[k,*quant(s)] for k,s in metrics])
    table(["Text sample","Articles","Leading PDF font labels (spans)"],[[name,c["typography"][k]["papers"],fonts(c["typography"][k])] for k,name in zip(ROLES,roles)])
    out.append(f"Positive stroke widths were available in {c['papers_with_strokes']} articles. Thin rules may originate in tables or page layout. The extraction cannot assign a stroke to a gridline, axis or data series.")
    for section,groups in [("Venue families",fam),("Research domains",data["domains"])]:
        out.extend(["## "+section,"Dimensions, resolution, stroke widths and type sizes are medians. S / M / D gives single, intermediate and double-column placement counts."])
        rows=[]
        for k,g in groups.items():
            r=g["raster"]
            rows.append([label(k),g["papers"],g["figure_count"],r["placements"]," / ".join(str(r["columns"][key]) for key in CLASSES),
                         *[med(r[key]) for key in ("width_mm","height_mm","aspect","dpi")],med(g["stroke_pt"]),
                         *[med(g["typography"][key]["size_pt"]) for key in ROLES]])
        table(["Group","Papers","Fig. est.","Rasters","S / M / D","W (mm)","H (mm)","H/W","dpi","Stroke (pt)","Body (pt)","Proxy (pt)","Caption (pt)"],rows)
    out.append("## Recurring vector colors")
    out.append("Counts in parentheses denote articles containing a member of the color cluster. The six colors may come from different articles.")
    table(["Family","Articles with color","Ranked colors (articles)"],[[label(k),g["papers_with_color"]," ".join(f"`{x['hex']}` ({x['papers']})" for x in g["palette"][:6])] for k,g in fam.items()])
    out.append("## Color discrimination")
    out.append("Each cell gives the minimum Delta E and the two color ranks in the preceding table. Bold values fall below the exploratory threshold of 10.")
    def cell(g,v):
        a=g["vision"][v]
        d=a["min_delta_e76"]
        ids=[x["hex"] for x in g["palette"]]
        return (f"**{d:.2f}**" if d<10 else f"{d:.2f}")+" ("+"/".join(str(ids.index(h)+1) for h in a["pair"])+")"
    table(["Family","Normal","Deuteranopia","Protanopia","Grayscale"],[[label(k),*[cell(g,v) for v in VISION]] for k,g in fam.items()])
    a=fam["Nature_Springer_BMC"]["vision"]["protanopia"]
    out.append(f"The Nature / Springer / BMC pair {' and '.join(a['pair'])} reached Delta E {a['min_delta_e76']:.2f} under simulated protanopia. Both exact colors occurred on {a['exact_pair_pages']} sampled pages. Lancet and Oxford retained minima above 10 in both dichromacy simulations. Every family had at least one grayscale warning.")
    out.append("For categorical comparisons, replace weakly separated hues with colors of contrasting lightness and repeat the audit on the actual figure. Use distinct markers, line styles or direct labels when red and green encode different groups.")
    out.append("## Visually rich articles")
    table(["Corpus ID","Journal","Year","DOI","Fig. est.","Rasters","Median dpi","Vector colors"],[[r["corpus_id"],r["journal_name"],r["publication_year"],r["doi"],r["figure_count"],r["raster_count"],fmt(r["median_dpi"])," ".join(r["colors"])] for r in data["exemplars"]])
    return "\n\n".join(out+["## Methods and interpretation",*METHODS])+"\n"

def verify(data):
    refs={r["corpus_id"]:r for r in index()}
    assert len(data["papers"])==272 and {r["corpus_id"] for r in data["papers"]}==set(refs)
    examples=data["exemplars"].copy()
    for group,n in (("families",8),("domains",7)):
        groups=data[group]
        assert len(groups)==n and sum(g["papers"] for g in groups.values())==272
        examples.extend(g["exemplar"] for g in groups.values())
        for key in ("pages","sampled_pages","figure_count"):
            assert sum(g[key] for g in groups.values())==data["corpus"][key]
    for r in data["papers"]+examples:
        assert all(r[k]==refs[r["corpus_id"]][k] for k in ("journal_name","publication_year","doi"))
    for r in data["papers"]:
        assert len(r["sampled_pages"])<=8 and r["pages"]>0
    assert all(len(g["palette"])>=6 for g in data["families"].values())
    assert json.dumps(data,ensure_ascii=False).isascii()

def main():
    data=build(extract())
    data["methods"]=METHODS
    verify(data)
    md=report(data)
    assert md.isascii()
    JSON.write_text(json.dumps(data,allow_nan=False,indent=2)+"\n",encoding="ascii")
    JSON.with_suffix(".md").write_text(md,encoding="ascii")
    verify(json.loads(JSON.read_text(encoding="ascii")))
    print("Verified 272/272 articles, all exemplars and ASCII output.")

if __name__=="__main__":
    main()
