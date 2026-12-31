# Reproducible figures for EPB reviews

Run the shared setup once in the chosen language from the repository root, then run the corresponding block for [selection](#1-selection), [forest](#2-forest), [dose response](#3-dose-response), [funnel](#4-funnel), [bias](#5-bias), [causal structure](#6-causal-structure), [survival](#7-survival) or [temporal patterns](#8-temporal-patterns).

Use UTF-8 CSV files with the exact headers below. Each row represents a verified analysis record. Use unrounded numeric values, unique identifiers and prespecified display order. Reconcile record counts before and after rendering. Reject missing required fields, invalid intervals and duplicate keys. Replace the output stem for each version to preserve prior results. The code renders analyses supplied by the investigators. It performs no model fitting or inference.

## Shared setup

Python also requires pandas. The fixed canvas preserves the [journal dimensions](empirical_visual_specs.md). The R examples use ggplot2 3.4 or later, patchwork for aligned panels, svglite for SVG and a Cairo-enabled build for PDF. Confirm Arial availability or substitute an approved installed family. Recheck all secondary text against the selected venue.

```python
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scripts.epb_pub_theme import (apply_epb_theme, get_figure_size,
    PALETTES, format_forest_axes, add_panel_label)

venue = "lancet"
apply_epb_theme(venue, "okabe_ito", base_font_pt=8)
mpl.rcParams.update({"savefig.bbox": None, "path.simplify": False})
blue, gold, green, red = PALETTES["okabe_ito"][:4]
ink = "#262626"

def read(name):
    d = pd.read_csv(name + ".csv", keep_default_na=False)
    if d.empty or d.eq("").any().any() or d.isna().any().any():
        raise ValueError("Check required fields in " + name)
    return d

def canvas(aspect=.684, **kw):
    return plt.subplots(figsize=get_figure_size(venue, "double", aspect),
                        layout="constrained", **kw)

def export(fig, stem, dpi=600):
    for fmt in ("pdf", "svg", "png"):
        fig.savefig(stem + "." + fmt, dpi=dpi, facecolor="white")
    plt.close(fig)
```

```r
library(ggplot2)
library(patchwork)
source("scripts/epb_pub_theme.R")
venue <- "lancet"
stopifnot(capabilities("cairo"))
style <- theme_epb(base_size = 8, base_family = "Arial", grid = "none")
pal <- EPB_PALETTES[["okabe_ito"]]
blue <- pal[1]
ink <- "#262626"
txt <- 8 / 2.845
read_epb <- function(name) {
  d <- read.csv(paste0(name, ".csv"), stringsAsFactors = FALSE,
                na.strings = "", check.names = FALSE)
  stopifnot(nrow(d) > 0, !anyNA(d))
  d
}
export <- function(p, stem, aspect = 0.684, dpi = 600) {
  save_epb_figure(p, stem, journal = venue, width = "double",
                  aspect = aspect, dpi = dpi, formats = c("pdf", "svg", "png"))
}
```

Inspect every export with the [release sheet](../templates/figure_spec_sheet.md). The examples use the Lancet preset. Change the device, typography and delivery resolution together when changing journals.

## 1. Selection

Use the [PRISMA 2020 flow templates](https://www.prisma-statement.org/prisma-2020-flow-diagram) to select the appropriate branches. This compact layout covers a new review of databases and registers. Supply one row in `flow.csv` with `databases,registers,duplicates,automation,other,screened,excluded,sought,unavailable,assessed,reason1,n1,reason2,n2,reports,studies`. Use two short, mutually exclusive exclusion reasons here. Add rows or enlarge boxes for further reasons. Extend the graph for other sources or updated reviews. Verify linkage between reports and studies independently.

```python
flow = read("flow")
assert len(flow) == 1
f = flow.iloc[0]
total = f.databases + f.registers
assert total - f.duplicates - f.automation - f.other == f.screened
assert f.screened - f.excluded == f.sought
assert f.sought - f.unavailable == f.assessed
assert f.assessed - f.n1 - f.n2 == f.reports
left = [f"Databases ({f.databases})\nRegisters ({f.registers})",
        f"Records screened ({f.screened})", f"Reports sought ({f.sought})",
        f"Reports assessed ({f.assessed})",
        f"Studies included ({f.studies})\nReports included ({f.reports})"]
right = [f"Duplicates ({f.duplicates})\nAutomation ({f.automation})\nOther removals ({f.other})",
         f"Records excluded ({f.excluded})", f"Reports unavailable ({f.unavailable})",
         f"Reports excluded\n{f.reason1} ({f.n1})\n{f.reason2} ({f.n2})"]
fig, ax = canvas(.95)
ax.set(xlim=(-.48, 1.48), ylim=(-.5, 4.5))
ax.axis("off")
for x, labels in enumerate([left, right]):
    for i, label in enumerate(labels):
        y = 4 - i
        ax.add_patch(plt.Rectangle((x-.41, y-.34), .82, .68,
                     ec=ink, fc="white", lw=.75))
        ax.text(x, y, label, ha="center", va="center")
for y in range(1, 5):
    for start, end in [((0, y-.34), (0, y-.66)), ((.41, y), (.59, y))]:
        ax.annotate("", end, start, arrowprops=dict(arrowstyle="-|>", color=ink,
                    lw=.8, shrinkA=0, shrinkB=0))
export(fig, "selection")
```

```r
f <- read_epb("flow")
stopifnot(nrow(f) == 1)
with(f, {
  stopifnot(databases + registers - duplicates - automation - other == screened,
            screened - excluded == sought, sought - unavailable == assessed,
            assessed - n1 - n2 == reports)
  boxes <- data.frame(x = rep(0:1, c(5,4)), y = c(4:0,4:1),
    label = c(sprintf("Databases (%d)\nRegisters (%d)", databases, registers),
      sprintf("Records screened (%d)", screened), sprintf("Reports sought (%d)", sought),
      sprintf("Reports assessed (%d)", assessed),
      sprintf("Studies included (%d)\nReports included (%d)", studies, reports),
      sprintf("Duplicates (%d)\nAutomation (%d)\nOther removals (%d)", duplicates, automation, other),
      sprintf("Records excluded (%d)", excluded), sprintf("Reports unavailable (%d)", unavailable),
      sprintf("Reports excluded\n%s (%d)\n%s (%d)", reason1, n1, reason2, n2)))
  edges <- data.frame(x = rep(c(0,.41), each = 4), x2 = rep(c(0,.59), each = 4),
                      y = c(1:4-.34,1:4), y2 = c(1:4-.66,1:4))
  p <- ggplot() + style + theme_void(base_family = "Arial", base_size = 8) +
    geom_rect(data = boxes, aes(xmin=x-.41, xmax=x+.41, ymin=y-.34, ymax=y+.34),
              fill="white", colour=ink, linewidth=.3) +
    geom_text(data=boxes, aes(x,y,label=label), size=txt, family="Arial") +
    geom_segment(data=edges, aes(x,y,xend=x2,yend=y2), linewidth=.3,
                 arrow=grid::arrow(length=grid::unit(2,"mm"), type="closed"))
  export(p, "selection", .95)
})
```

## 2. Forest

Supply `forest.csv` in top-to-bottom order with `label,kind,rr,lo,hi,weight`. Use `study`, `subgroup`, `overall` and `pi` as row types. Name each subgroup, include a diamond for its estimate and end with a separately labeled overall 95% PI. Supply positive risk ratios, 95% CI bounds for studies and means, and actual prediction limits for the PI row. Store the pooled center in its rr field. Use overall random-effects weights in percent for studies and zero as a nondisplayed placeholder elsewhere. Supply `heterogeneity.csv` with one row of `i2,tau2` in percent and squared log units, respectively. Confirm the variance estimator, PI method and subgroup definitions against the model. Split long tables when the height cap would crowd rows.

```python
d = read("forest")
h = read("heterogeneity").iloc[0]
assert (d.lo > 0).all() and d.rr.between(d.lo, d.hi).all()
assert np.isclose(d.loc[d.kind == "study", "weight"].sum(), 100, atol=.1)
fig, ax = canvas(max(.6, .065*len(d)+.2))
format_forest_axes(ax)
labels = []
for y, r in enumerate(d.itertuples()):
    label = r.label
    if r.kind == "study":
        ax.plot([r.lo, r.hi], [y, y], color=ink, lw=.85)
        ax.scatter(r.rr, y, s=2*r.weight, marker="s", color=blue, zorder=3)
        label += f"  ({r.weight:.1f}%)"
    elif r.kind in ("subgroup", "overall"):
        ax.fill([r.lo, r.rr, r.hi, r.rr], [y, y-.24, y, y+.24],
                fc=ink if r.kind == "overall" else "white", ec=ink, lw=.9)
    else:
        assert r.kind == "pi"
        ax.plot([r.lo, r.hi], [y, y], "|--", color=ink, ms=7)
    labels.append(label)
ax.set_yticks(range(len(d)), labels)
ax.set_ylim(len(d)-.5, -.5)
ticks = np.geomspace(min(d.lo.min(), 1), max(d.hi.max(), 1), 5)
ax.set_xticks(sorted(set([1, *[float(f"{v:.2g}") for v in ticks if abs(np.log(v))>.09]])))
ax.set_xlabel(f"Risk ratio (95% CI)     I² = {h.i2:g}%     τ² = {h.tau2:g}")
export(fig, "forest")
```

```r
d <- read_epb("forest")
h <- read_epb("heterogeneity")
d$y <- rev(seq_len(nrow(d)))
s <- subset(d, kind=="study")
m <- subset(d, kind %in% c("subgroup","overall"))
pr <- subset(d, kind=="pi")
stopifnot(all(d$lo>0 & d$lo<=d$rr & d$rr<=d$hi),
          abs(sum(s$weight)-100)<.1, nrow(pr)==1, nrow(m)>1)
poly <- do.call(rbind, lapply(seq_len(nrow(m)), function(i) {
  a <- m[i,]
  data.frame(x=c(a$lo,a$rr,a$hi,a$rr), y=a$y+c(0,.24,0,-.24),
             id=i, fill=ifelse(a$kind=="overall",ink,"white"))
}))
labs_y <- ifelse(d$kind=="study", sprintf("%s  (%.1f%%)",d$label,d$weight),d$label)
p <- ggplot() + style + geom_vline(xintercept=1, linetype=2, linewidth=.3) +
  geom_segment(data=s, aes(lo,y,xend=hi,yend=y), linewidth=.3) +
  geom_point(data=s, aes(rr,y,size=weight), shape=15, colour=blue) +
  scale_size_area(max_size=3.5, guide="none") +
  geom_polygon(data=poly, aes(x,y,group=id,fill=fill), colour=ink, linewidth=.35) +
  scale_fill_identity() +
  geom_segment(data=pr, aes(lo,y,xend=hi,yend=y), linetype=2) +
  geom_point(data=pr, aes(lo,y), shape="|", size=3) +
  geom_point(data=pr, aes(hi,y), shape="|", size=3) +
  scale_x_log10() + scale_y_continuous(breaks=d$y, labels=labs_y) +
  labs(x=sprintf("Risk ratio (95%% CI)     I² = %g%%     τ² = %g",h$i2,h$tau2), y=NULL)
export(p, "forest", max(.6,.065*nrow(d)+.2))
```

## 3. Dose response

Use predictions from a fitted restricted cubic spline (RCS). Supply `spline.csv` with `dose,rr,lo,hi` for the fitted ratio and pointwise 95% CI relative to a prespecified reference dose. Supply observed doses in `exposure.csv` under `dose`. Document knots, units, reference, covariance-based contrasts and support. Retain all rug marks. Display no extrapolation beyond the supported range.

```python
d = read("spline").sort_values("dose")
x = read("exposure").dose
assert d.dose.is_unique and d.dose.between(x.min(), x.max()).all()
assert (d.lo > 0).all() and d.rr.between(d.lo, d.hi).all()
fig, ax = canvas()
ax.axhline(1, ls="--", color=ink, lw=.75)
ax.fill_between(d.dose, d.lo, d.hi, color=blue, alpha=.18, lw=0, label="95% CI")
ax.plot(d.dose, d.rr, color=blue, label="Fitted risk ratio")
ax.plot(x, np.full(len(x), .025), "|", transform=ax.get_xaxis_transform(),
        color=ink, ms=4, mew=.6)
ax.margins(y=.14)
ax.set(xlabel="Exposure (mg/day)", ylabel="Risk ratio")
ax.legend()
export(fig, "spline_fit")
```

```r
d <- read_epb("spline")
x <- read_epb("exposure")
d <- d[order(d$dose),]
stopifnot(!anyDuplicated(d$dose), all(d$lo>0 & d$lo<=d$rr & d$rr<=d$hi),
          min(d$dose)>=min(x$dose), max(d$dose)<=max(x$dose))
p <- ggplot(d, aes(dose,rr)) + style +
  geom_hline(yintercept=1, linetype=2, linewidth=.3) +
  geom_ribbon(aes(ymin=lo,ymax=hi), fill=blue, alpha=.18) +
  geom_line(colour=blue, linewidth=.45) +
  geom_rug(data=x, aes(x=dose), inherit.aes=FALSE, sides="b", linewidth=.25) +
  scale_y_continuous(expand=expansion(mult=c(.12,.05))) +
  labs(x="Exposure (mg/day)", y="Fitted risk ratio (95% CI)")
export(p, "spline_fit")
```

## 4. Funnel

Use `funnel.csv` with independent study estimates `log_rr,se` and `egger.csv` with one field `annotation` containing the verified Egger intercept, 95% CI and P value or a reason for omission. Check suitability for the effect measure and number of studies. Two-sided normal contours use the null log ratio of zero. The vertical axis increases downward. Asymmetry alone cannot identify publication bias.

```python
from statistics import NormalDist
d = read("funnel")
note = read("egger").annotation.iloc[0]
assert (d.se > 0).all()
top = 1.08*d.se.max()
limit = max(2.7*top, 1.06*d.log_rr.abs().max())
fig, ax = canvas()
ax.set_facecolor("#C9C9C9")
for p, shade, line in [(.01,"#DFDFDF",":"), (.05,"#EFEFEF","--"), (.10,"white","-.")]:
    edge = NormalDist().inv_cdf(1-p/2)*top
    ax.fill_betweenx([0,top], [0,-edge], [0,edge], color=shade, lw=0)
    ax.plot([-edge,0,edge], [top,0,top], ls=line, lw=.8, color=ink, label=f"p = {p:.2f}")
ax.axvline(0, color=ink, lw=.75)
ax.scatter(d.log_rr, d.se, color=blue, edgecolor=ink, linewidth=.5, s=20)
ax.set(xlim=(-limit,limit), ylim=(top,0), xlabel="Log risk ratio\n"+note,
       ylabel="Standard error")
ax.legend(loc="center left", bbox_to_anchor=(1,.5))
export(fig, "funnel_plot")
```

```r
d <- read_epb("funnel")
note <- read_epb("egger")$annotation[1]
stopifnot(all(d$se>0))
top <- 1.08*max(d$se)
lim <- max(2.7*top,1.06*max(abs(d$log_rr)))
cuts <- c(.01,.05,.10)
p <- ggplot() + style + theme(panel.background=element_rect(fill="#C9C9C9", colour=NA))
for (i in seq_along(cuts)) {
  edge <- qnorm(1-cuts[i]/2)*top
  tri <- data.frame(x=c(-edge,0,edge), y=c(top,0,top),
                    level=sprintf("p = %.2f",cuts[i]))
  p <- p + geom_polygon(data=tri, aes(x,y), fill=c("#DFDFDF","#EFEFEF","white")[i]) +
    geom_path(data=tri, aes(x,y,linetype=level), linewidth=.3)
}
p <- p + scale_linetype_manual(values=c(3,2,4), name=NULL) +
  geom_vline(xintercept=0, linewidth=.3) +
  geom_point(data=d, aes(log_rr,se), shape=21, fill=blue, size=2) +
  scale_y_reverse(limits=c(top,0), expand=c(0,0)) +
  scale_x_continuous(limits=c(-lim,lim), expand=c(0,0)) +
  labs(x=paste("Log risk ratio",note,sep="\n"), y="Standard error")
export(p, "funnel_plot")
```

The bands progress from p ≥ 0.10 through 0.05 ≤ p < 0.10 and 0.01 ≤ p < 0.05 to p < 0.01. Distinguish contour boundaries by line style. Retain the original precision of the reported test.

## 5. Bias

Use `bias.csv` with `study,domain,judgment,weight`, one complete row per study and domain, including an independently adjudicated overall domain if available. Use compact domain codes. Supply positive prespecified study weights repeated across domains and state the weighting basis. For RoB 2 use `Low`, `Some concerns`, `High`. For the original ROBINS-I categories use `Low`, `Moderate`, `Serious`, `Critical`, `No information`. Set the switch in the chosen block to the applicable instrument. Preserve version-specific judgments. Never infer overall bias by averaging domains.

```python
robins = False
levels = (["Low","Moderate","Serious","Critical","No information"] if robins
          else ["Low","Some concerns","High"])
colors = [blue,gold,red,"#6A6599","#BBBBBB"][:len(levels)]
codes = list("LMSCN" if robins else "LCH")
d = read("bias")
studies, domains = map(list, [d.study.unique(), d.domain.unique()])
assert not d.duplicated(["study","domain"]).any() and len(d)==len(studies)*len(domains)
assert d.judgment.isin(levels).all() and (d.weight>0).all()
assert d.groupby("study").weight.nunique().eq(1).all()
fig, (a,b) = canvas(.88, ncols=2, gridspec_kw={"width_ratios":[1.3,1]})
for r in d.itertuples():
    i,j,k = domains.index(r.domain), studies.index(r.study), levels.index(r.judgment)
    a.scatter(i,j,s=130,facecolor=colors[k],edgecolor=ink,lw=.6)
    a.text(i,j,codes[k],ha="center",va="center",fontsize=7,
           color="white" if k in (0,3) else ink)
a.set_xticks(range(len(domains)), domains)
a.set_yticks(range(len(studies)), studies)
a.set(xlim=(-.5,len(domains)-.5), ylim=(len(studies)-.5,-.5))
w = d.pivot_table(index="domain",columns="judgment",values="weight",aggfunc="sum")
w = w.reindex(index=domains,columns=levels).fillna(0)
w = w.div(w.sum(axis=1),axis=0)*100
start = np.zeros(len(domains))
for k, level in enumerate(levels):
    b.barh(range(len(domains)),w[level],left=start,color=colors[k],edgecolor=ink,lw=.55,
           hatch=["","//","xx","..","++"][k],label=codes[k]+" = "+level)
    start += w[level].to_numpy()
b.set_yticks(range(len(domains)),domains)
b.invert_yaxis()
b.set(xlim=(0,100), xlabel="Weight (%)")
b.legend(loc="upper center",bbox_to_anchor=(.5,-.16))
for ax,tag in zip((a,b),"AB"):
    add_panel_label(ax,tag,x=0,y=1.02)
export(fig,"bias_plot")
```

```r
robins <- FALSE
lev <- if (robins) c("Low","Moderate","Serious","Critical","No information") else
  c("Low","Some concerns","High")
code <- if (robins) c("L","M","S","C","N") else c("L","C","H")
cols <- setNames(c(pal[c(1,2,4)],"#6A6599","#BBBBBB")[seq_along(lev)],lev)
d <- read_epb("bias")
stopifnot(all(table(d$study,d$domain)==1), all(d$judgment %in% lev), all(d$weight>0),
          all(tapply(d$weight,d$study,function(x) length(unique(x)))==1))
d$study <- factor(d$study,levels=rev(unique(d$study)))
d$domain <- factor(d$domain,levels=unique(d$domain))
d$j <- factor(d$judgment,levels=lev)
d$symbol <- code[as.integer(d$j)]
d$textink <- ifelse(as.integer(d$j) %in% c(1,4),"white",ink)
key <- scale_fill_manual(values=cols, limits=lev, labels=paste(code,lev,sep=" = "), name=NULL)
a <- ggplot(d,aes(domain,study)) + style +
  geom_point(aes(fill=j),shape=21,size=4.5) +
  geom_text(aes(label=symbol,colour=textink),size=7/2.845) +
  scale_colour_identity() + key + guides(fill="none") + labs(x=NULL,y=NULL,tag="A")
w <- aggregate(weight ~ domain + j, d, sum)
w <- w[order(w$domain,w$j),]
w$pct <- 100*w$weight/ave(w$weight,w$domain,FUN=sum)
w$mid <- ave(w$pct,w$domain,FUN=cumsum)-w$pct/2
w$symbol <- code[as.integer(w$j)]
w$textink <- ifelse(as.integer(w$j) %in% c(1,4),"white",ink)
b <- ggplot(w,aes(y=domain)) + style +
  geom_col(aes(x=pct,fill=j),position=position_stack(reverse=TRUE),
           orientation="y",colour=ink,linewidth=.25) +
  geom_text(aes(x=mid,label=symbol,colour=textink),size=7/2.845) +
  scale_colour_identity() + key + scale_y_discrete(limits=rev(levels(d$domain))) +
  scale_x_continuous(breaks=c(0,50,100),expand=c(0,0)) +
  labs(x="Weight (%)",y=NULL,tag="B") + theme(legend.position="bottom") +
  guides(fill=guide_legend(ncol=2))
export((a | b) + plot_layout(guides="collect") & theme(legend.position="bottom"),
       "bias_plot", .88)
```

Check that each bar totals 100% before rounding. Move labels for narrow segments outside the bar with leaders or provide a keyed numeric table. Split large matrices into aligned panels before symbols overlap.

## 6. Causal structure

This directed acyclic graph is an explicit hypothetical structure. Replace the named roles and edges with the approved causal assumptions. The common cause precedes both exposure and outcome. The mediator lies on an exposure–outcome pathway. Selection is a common effect of exposure and outcome. Check temporal ordering and acyclicity after editing. Do not condition on the collider or routinely adjust for the mediator when estimating a total effect.

```python
nodes = [(0,0,"Exposure","s",blue),(4,0,"Outcome","o",red),
         (2,2,"Confounder","D",ink),(2,0,"Mediator","^",ink),
         (2,-2,"Collider","X",ink)]
edges = [(2,0),(2,1),(0,3),(3,1),(0,4),(1,4)]
fig, ax = canvas()
ax.set(xlim=(-.8,4.8),ylim=(-2.7,2.7))
ax.axis("off")
for i,j in edges:
    ax.annotate("",nodes[j][:2],nodes[i][:2],
                arrowprops=dict(arrowstyle="-|>",shrinkA=8,shrinkB=8,lw=1,color=ink))
for x,y,name,shape,c in nodes:
    ax.scatter(x,y,s=105,marker=shape,color=c)
    ax.text(x,y+(.36 if y>0 else -.36),name,ha="center",va="center",
            bbox=dict(fc="white",ec="none",pad=1))
export(fig,"causal_graph")
```

```r
v <- data.frame(x=c(0,4,2,2,2),y=c(0,0,2,0,-2),
                role=c("Exposure","Outcome","Confounder","Mediator","Collider"),
                glyph=c(15,16,18,17,4),colour=c(blue,pal[4],rep(ink,3)))
i <- c(3,3,1,4,1,2)
j <- c(1,2,4,2,5,5)
e <- data.frame(x=v$x[i],y=v$y[i],dx=v$x[j]-v$x[i],dy=v$y[j]-v$y[i])
p <- ggplot(v,aes(x,y)) + style + theme_void(base_size=8,base_family="Arial") +
  geom_segment(data=e,aes(x=x+.08*dx,y=y+.08*dy,xend=x+.92*dx,yend=y+.92*dy),
               linewidth=.35,arrow=grid::arrow(length=grid::unit(2,"mm"),type="closed")) +
  geom_point(aes(shape=glyph,colour=colour),size=4) +
  scale_shape_identity() + scale_colour_identity() +
  geom_text(aes(y=y+ifelse(y>0,.4,-.4),label=role),size=txt,family="Arial") +
  coord_cartesian(xlim=c(-.8,4.8),ylim=c(-2.7,2.7))
export(p,"causal_graph")
```

## 7. Survival

Supply `survival.csv` with `group,time,estimate,lo,hi` for one or two groups. Include time zero and the last supported follow-up time for each group. Use right-continuous Kaplan–Meier estimates and pointwise 95% limits. Supply `risk.csv` with `group,time,n` at the same reporting times across groups, including zero. Use the analysis risk sets immediately before each time. Specify entry and censoring conventions. For competing risks supply cumulative incidence estimates and corresponding limits from the appropriate estimator, relabel the axis and check increasing steps. Avoid interpreting one minus Kaplan–Meier survival as cause-specific cumulative incidence.

```python
d, r = read("survival"), read("risk")
groups = list(d.group.unique())
times = np.sort(r.time.unique())
assert 1 <= len(groups) <= 2 and set(r.group)==set(groups)
assert not d.duplicated(["group","time"]).any()
assert d.estimate.between(d.lo,d.hi).all() and d.lo.ge(0).all() and d.hi.le(1).all()
fig, (a,b) = canvas(.77, nrows=2, sharex=True, gridspec_kw={"height_ratios":[4,1]})
for i,g in enumerate(groups):
    s = d[d.group==g].sort_values("time")
    q = r[r.group==g].sort_values("time")
    assert np.array_equal(q.time.to_numpy(),times) and s.time.min()==0
    c = [blue,red][i]
    a.fill_between(s.time,s.lo,s.hi,step="post",color=c,alpha=.15,lw=0)
    a.step(s.time,s.estimate,where="post",color=c,ls=["-","--"][i],label=str(g))
    for t,n in zip(q.time,q.n):
        b.text(t,i,str(n),ha="center",va="center")
a.set(ylim=(-.02,1.02),ylabel="Survival probability (95% CI)")
a.legend(loc="lower left")
b.set_yticks(range(len(groups)),groups)
b.set_xticks(times)
b.set(ylim=(len(groups)-.5,-.5), xlabel="Follow-up (months)", ylabel="At risk")
b.spines["left"].set_visible(False)
b.tick_params(axis="y",length=0)
b.set_xlim(-.05*max(times.max(),d.time.max()),1.05*max(times.max(),d.time.max()))
export(fig,"survival_plot")
```

```r
d <- read_epb("survival")
r <- read_epb("risk")
d$group <- as.character(d$group)
r$group <- as.character(r$group)
g <- unique(d$group)
stopifnot(length(g)<=2,setequal(g,r$group),all(table(r$group,r$time)==1),
          !anyDuplicated(d[c("group","time")]),
          all(d$lo>=0 & d$lo<=d$estimate & d$estimate<=d$hi & d$hi<=1))
d$group <- factor(d$group,levels=g)
r$group <- factor(r$group,levels=rev(g))
# Duplicate transition times to give confidence limits vertical steps.
band <- do.call(rbind,lapply(split(d,d$group),function(s) {
  s <- s[order(s$time),]
  k <- nrow(s)
  stopifnot(k>=2,s$time[1]==0)
  z <- s[rep(seq_len(k),each=2)[- (2*k)],]
  z$time <- rep(s$time,each=2)[-1]
  z
}))
cols <- setNames(pal[c(1,4)][seq_along(g)],g)
sx <- scale_x_continuous(limits=c(0,max(d$time,r$time)),breaks=sort(unique(r$time)),
                         expand=expansion(mult=.05))
a <- ggplot(d,aes(time,estimate,group=group)) + style +
  geom_ribbon(data=band,aes(ymin=lo,ymax=hi,fill=group),alpha=.15,
              stat="identity",position="identity",show.legend=FALSE) +
  geom_step(aes(colour=group,linetype=group),direction="hv",linewidth=.45) +
  scale_colour_manual(values=cols) + scale_fill_manual(values=cols) +
  scale_linetype_manual(values=c(1,2)) + sx + scale_y_continuous(limits=c(0,1)) +
  labs(x=NULL,y="Survival probability (95% CI)",colour=NULL,linetype=NULL) +
  theme(axis.text.x=element_blank(),legend.position="bottom")
b <- ggplot(r,aes(time,group,label=n)) + style + geom_text(size=txt) + sx +
  labs(x="Follow-up (months)",y="At risk") +
  theme(axis.line.y=element_blank(),axis.ticks.y=element_blank())
export((a / b) + plot_layout(heights=c(4,1)), "survival_plot", .77)
```

Verify vertical alignment from each tick to the corresponding risk counts. Inspect whether the legend masks a curve. Show censoring marks when required using observed censoring times and the corresponding step heights.

## 8. Temporal patterns

Use `rates.csv` with `panel,region,year,rate,lo,hi` for two panels of annual incidence per 100,000 person-years and 95% CIs. Use the same standard population, case definition and interval method throughout. This compact example assumes complete grids with short labels and approximately four years per panel. Expand or split dense grids. For incomplete grids reserve explicit labeled cells for missing or suppressed estimates. Never replace them with zero.

```python
d = read("rates")
panels, rows, years = list(d.panel.unique()), list(d.region.unique()), sorted(d.year.unique())
assert len(panels)==2 and not d.duplicated(["panel","region","year"]).any()
assert len(d)==2*len(rows)*len(years) and d.rate.between(d.lo,d.hi).all()
assert d.rate.min()>=0 and d.rate.max()>0
cmap = LinearSegmentedColormap.from_list("epb",PALETTES["sequential_viridis"])
norm = mpl.colors.Normalize(0,d.rate.max())
fig, axes = canvas(.72,ncols=2)
for ax, group, tag in zip(axes,panels,"AB"):
    z = d[d.panel==group]
    for r in z.itertuples():
        x,y = years.index(r.year),rows.index(r.region)
        ax.add_patch(plt.Rectangle((x-.5,y-.5),1,1,facecolor=cmap(norm(r.rate)),
                                  edgecolor="white",lw=.75))
        ax.text(x,y,f"{r.rate:.1f}\n({r.lo:.1f}–{r.hi:.1f})",fontsize=7,
                ha="center",va="center",color=ink,
                bbox=dict(facecolor="white",edgecolor="none",pad=.8))
    ax.set_xticks(range(len(years)),years)
    ax.set_yticks(range(len(rows)),rows)
    ax.set(xlim=(-.5,len(years)-.5),ylim=(len(rows)-.5,-.5),xlabel=group)
    add_panel_label(ax,tag,x=0,y=1.02)
fig.colorbar(mpl.cm.ScalarMappable(norm=norm,cmap=cmap),ax=axes,location="bottom",
             label="Incidence per 100,000 person-years (95% CI)")
export(fig,"rate_panels")
```

```r
d <- read_epb("rates")
stopifnot(length(unique(d$panel))==2,all(table(d$panel,d$region,d$year)==1),
          all(d$rate>=0 & d$lo<=d$rate & d$rate<=d$hi),max(d$rate)>0)
d$region <- factor(d$region,levels=rev(unique(d$region)))
d$year <- factor(d$year,levels=sort(unique(d$year)))
d$value <- sprintf("%.1f\n(%.1f–%.1f)",d$rate,d$lo,d$hi)
plots <- lapply(unique(d$panel),function(id) {
  ggplot(d[d$panel==id,],aes(year,region)) + style +
    geom_tile(aes(fill=rate),colour="white",linewidth=.3) +
    geom_label(aes(label=value),fill="white",size=7/2.845,
               label.padding=grid::unit(.06,"lines"),linewidth=0) +
    scale_fill_gradientn(colours=EPB_PALETTES[["sequential_viridis"]],
                         limits=c(0,max(d$rate)),
                         name="Incidence per 100,000 person-years (95% CI)") +
    labs(x=id,y=NULL)
})
p <- (wrap_plots(plots,nrow=1,guides="collect") + plot_annotation(tag_levels="A")) &
  theme(legend.position="bottom",plot.tag=element_text(face="bold",size=10))
export(p,"rate_panels",.72)
```

Use identical precision across panels. Check whether rounding conceals small differences or turns a positive limit into apparent zero. Compare the printed cells against their source records and inspect the final-size color key.
