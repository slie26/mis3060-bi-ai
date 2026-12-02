"""Prototype PNGs for the 2024 AUM-growth split (net flows vs market change).

Usage: python3 -I make_prototypes.py <growth_extract.csv> <out_dir>
"""
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

src, out = sys.argv[1], sys.argv[2]

# ---- palette (validated: blue/orange pass CVD + normal-vision; orange <3:1 -> visible labels) ----
FLOW, MKT = "#257de0", "#f47230"
TOTAL = "#8c8c8c"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK,
    "axes.edgecolor": "#bdbdbd", "figure.facecolor": "white", "axes.facecolor": "white",
})

# ---- data ----
d = pd.read_csv(src)
d = d[d.year == 2024].copy()
M = 1e6
tot = d[["ending_aum_ly", "net_flows", "market_change", "ending_aum"]].sum() / M
growth = tot.net_flows + tot.market_change
assert abs(tot.ending_aum_ly + growth - tot.ending_aum) < 0.01

TIERS = ["Retail", "HNW", "UHNW"]
REGIONS = ["Northeast", "Mid-Atlantic", "Southeast", "West", "Midwest"]  # by growth, desc


def grp(key, order):
    g = d.groupby(key)[["ending_aum_ly", "net_flows", "market_change"]].sum() / M
    g["growth"] = g.net_flows + g.market_change
    return g.loc[order]


tier, region = grp("client_tier", TIERS), grp("region", REGIONS)


def money(v):
    return f"${v/1000:,.2f}B" if abs(v) >= 1000 else f"${v:,.1f}M"


def pct(x):
    return f"{x:.1%}" if x < 0.1 else f"{x:.0%}"


def style(ax, xgrid=True):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_visible(False)
    if xgrid:
        ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def title(fig, t, sub):
    fig.text(0.03, 0.965, t, fontsize=14, weight="bold", va="top")
    fig.text(0.03, 0.915, sub, fontsize=10, color=INK2, va="top")


def save(fig, name):
    fig.savefig(f"{out}/{name}", dpi=200)
    plt.close(fig)


rows = ([("Total", tot.net_flows, tot.market_change, tot.ending_aum_ly)]
        + [(t, *tier.loc[t, ["net_flows", "market_change", "ending_aum_ly"]]) for t in TIERS]
        + [(r, *region.loc[r, ["net_flows", "market_change", "ending_aum_ly"]]) for r in REGIONS])
panels = [("Firm total", rows[:1]), ("By client tier", rows[1:4]), ("By region", rows[4:])]

# =========================== Option 1: waterfall ===========================
steps = ([("Dec 2023\nAUM", tot.ending_aum_ly, "total")]
         + [(t, tier.loc[t, "net_flows"], "flow") for t in TIERS]
         + [(t, tier.loc[t, "market_change"], "mkt") for t in TIERS]
         + [("Dec 2024\nAUM", tot.ending_aum, "total")])
fig, ax = plt.subplots(figsize=(11, 6.2))
fig.subplots_adjust(left=0.08, right=0.98, top=0.80, bottom=0.17)
title(fig, "Option 1 · Waterfall: Dec 2023 → Dec 2024 AUM bridge",
      f"Growth of {money(growth)}: net flows {money(tot.net_flows)} ({tot.net_flows/growth:.1%}), "
      f"market change {money(tot.market_change)} ({tot.market_change/growth:.1%}). Steps broken down by client tier.")
run, BASE = 0.0, 10_000
for i, (lab, v, kind) in enumerate(steps):
    if kind == "total":
        bottom, h, c = BASE, v - BASE, TOTAL
        run = v
    else:
        bottom, h, c = run, v, FLOW  # Power BI colours waterfall steps by sign (Increase), not by component
        run += v
    ax.bar(i, h, bottom=bottom, color=c, width=0.7, edgecolor="white", lw=2)
    top = bottom + h
    ax.text(i, top + 25, money(v) if kind != "total" else f"${v/1000:,.2f}B",
            ha="center", va="bottom", fontsize=9, color=INK)
    if i < len(steps) - 1:
        ax.plot([i + 0.35, i + 0.65], [top, top], color="#9e9e9e", lw=0.8)
ax.set_xticks(range(len(steps)), [s[0] for s in steps])
ax.set_ylim(BASE, 13_000)
ax.yaxis.set_major_formatter(lambda v, p: f"${v/1000:,.1f}B")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)
for x0, x1, lab in [(0.6, 3.4, "Net flows  ·  " + money(tot.net_flows)),
                    (3.6, 6.4, "Market change  ·  " + money(tot.market_change))]:
    ax.annotate("", xy=(x0, -0.13), xytext=(x1, -0.13), xycoords=("data", "axes fraction"),
                arrowprops=dict(arrowstyle="-", color=INK2, lw=1))
    ax.text((x0 + x1) / 2, -0.19, lab, transform=ax.get_xaxis_transform(), ha="center",
            va="top", fontsize=10, weight="bold")
ax.text(0.0, 1.02, "Y-axis starts at $10B (not zero) so the steps are visible", transform=ax.transAxes,
        fontsize=8.5, color=INK2)
save(fig, "option1_waterfall.png")

# ===================== Option 2: stacked bar (absolute $) =====================
fig = plt.figure(figsize=(11, 6.8))
gs = fig.add_gridspec(3, 1, height_ratios=[1, 3, 5], hspace=0.55, left=0.15, right=0.86, top=0.80, bottom=0.08)
title(fig, "Option 2 · Stacked bar: AUM growth in $, split into net flows and market change",
      "Same $ axis in every panel, so bar length = size of contribution. Label = total growth (net-flow share of it).")
xmax = growth * 1.0
axes = []
for k, (name, rs) in enumerate(panels):
    ax = fig.add_subplot(gs[k]); axes.append(ax); style(ax)
    ys = range(len(rs))[::-1]
    for y, (lab, f, m, start) in zip(ys, rs):
        ax.barh(y, f, color=FLOW, height=0.62, edgecolor="white", lw=2)
        ax.barh(y, m, left=f, color=MKT, height=0.62, edgecolor="white", lw=2)
        ax.text(f + m + xmax * 0.01, y, f"{money(f+m)}  ({pct(f/(f+m))} flows)", va="center", fontsize=9)
    ax.set_yticks(list(ys), [r[0] for r in rs])
    ax.set_xlim(0, xmax * 1.0)
    ax.set_xticks([0, 500, 1000, 1500, 2000])
    ax.xaxis.set_major_formatter(lambda v, p: f"${v/1000:,.1f}B" if v >= 1000 else f"${v:,.0f}M")
    ax.set_title(name, loc="left", fontsize=10, weight="bold", color=INK, pad=4)
    ax.set_clip_on(False)
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=FLOW, label="Net flows"), Patch(color=MKT, label="Market change")],
           loc="upper left", bbox_to_anchor=(0.03, 0.875), ncol=2, frameon=False)
save(fig, "option2_stacked_bar.png")

# ===================== Option 3: 100% stacked bar =====================
fig = plt.figure(figsize=(11, 6.8))
gs = fig.add_gridspec(3, 1, height_ratios=[1, 3, 5], hspace=0.55, left=0.15, right=0.86, top=0.80, bottom=0.08)
title(fig, "Option 3 · 100% stacked bar: what share of each segment's growth came from new money?",
      "Every bar sums to 100% of that segment's 2024 growth; size is lost, so growth $ is shown at the right.")
for k, (name, rs) in enumerate(panels):
    ax = fig.add_subplot(gs[k]); style(ax)
    ys = range(len(rs))[::-1]
    for y, (lab, f, m, start) in zip(ys, rs):
        g = f + m
        ax.barh(y, f / g, color=FLOW, height=0.62, edgecolor="white", lw=2)
        ax.barh(y, m / g, left=f / g, color=MKT, height=0.62, edgecolor="white", lw=2)
        ax.text(f / g + 0.012, y, f"{f/g:.1%}", va="center", fontsize=9, color=INK, weight="bold")
        ax.text(1.02, y, money(g), va="center", fontsize=9, color=INK2)
    ax.set_yticks(list(ys), [r[0] for r in rs])
    ax.set_xlim(0, 1)
    ax.set_xticks([0, .25, .5, .75, 1])
    ax.xaxis.set_major_formatter(lambda v, p: f"{v:.0%}")
    ax.set_title(name, loc="left", fontsize=10, weight="bold", pad=4)
    if k == 0:
        ax.text(1.02, 1.25, "Growth", transform=ax.get_yaxis_transform(), fontsize=8.5, color=INK2)
fig.legend(handles=[Patch(color=FLOW, label="Net flows (label = share)"), Patch(color=MKT, label="Market change")],
           loc="upper left", bbox_to_anchor=(0.03, 0.875), ncol=2, frameon=False)
save(fig, "option3_100pct_stacked_bar.png")

# ===================== Option 4: decomposition tree (mock-up) =====================
retail_reg = (d[d.client_tier == "Retail"].groupby("region").net_flows.sum() / M).sort_values(ascending=False)
levels = [
    ("AUM growth", [("Total", growth, TOTAL)], 0),
    ("Component", [("Market change", tot.market_change, MKT), ("Net flows", tot.net_flows, FLOW)], 1),
    ("Client tier", [(t, tier.loc[t, "net_flows"], FLOW) for t in
                     tier.net_flows.sort_values(ascending=False).index], 0),
    ("Region", [(r, v, FLOW) for r, v in retail_reg.items()], None),
]
fig, ax = plt.subplots(figsize=(12, 6.6))
fig.subplots_adjust(left=0.02, right=0.98, top=0.82, bottom=0.03)
title(fig, "Option 4 · Decomposition tree: drill AUM growth → component → tier → region",
      "Path shown: Total growth → Net flows → Retail → regions. Each level's bars are scaled to the largest node in that level.")
ax.set_xlim(0, 4); ax.set_ylim(0, 1); ax.axis("off")
COLW, BARW = 1.0, 0.62
prev_anchor = None
for li, (lname, nodes, sel) in enumerate(levels):
    x0 = li * COLW + 0.08
    ax.text(x0, 0.97, lname, fontsize=10, weight="bold", color=INK2, va="top")
    n = len(nodes)
    ytop, gap = 0.86, 0.14
    ys = [ytop - i * gap for i in range(n)]
    vmax = max(v for _, v, _ in nodes)
    for i, ((lab, v, c), y) in enumerate(zip(nodes, ys)):
        is_sel = (i == sel)
        if is_sel:
            ax.add_patch(FancyBboxPatch((x0 - 0.03, y - 0.055), BARW + 0.2, 0.1,
                                        boxstyle="round,pad=0.005,rounding_size=0.01",
                                        fc="#f2f2f2", ec="#bdbdbd", lw=0.8))
        ax.text(x0, y + 0.018, lab, fontsize=9.5, va="bottom", weight="bold" if is_sel else "normal")
        ax.text(x0 + BARW + 0.15, y + 0.018, money(v), fontsize=9.5, va="bottom", ha="right")
        ax.add_patch(plt.Rectangle((x0, y - 0.03), BARW + 0.15, 0.03, fc="#ededed", ec="none"))
        ax.add_patch(plt.Rectangle((x0, y - 0.03), (BARW + 0.15) * v / vmax, 0.03, fc=c, ec="none"))
        if prev_anchor is not None:
            ax.plot([prev_anchor[0], x0 - 0.05], [prev_anchor[1], y - 0.015], color="#b0b0b0", lw=0.9)
        if is_sel:
            anchor = (x0 + BARW + 0.17, y - 0.015)
    prev_anchor = anchor if sel is not None else None
ax.text(0.08, 0.05, "In Power BI the user clicks any node (e.g. Market change, or UHNW) to open a different "
        "branch; '+' adds the next level; AI splits can pick the level automatically.",
        fontsize=8.5, color=INK2)
save(fig, "option4_decomposition_tree.png")

# ===================== Option 5: clustered bar (growth rates) =====================
fig = plt.figure(figsize=(11, 6.8))
gs = fig.add_gridspec(3, 1, height_ratios=[1, 3, 5], hspace=0.55, left=0.15, right=0.95, top=0.80, bottom=0.08)
title(fig, "Option 5 · Clustered bar: organic growth rate vs market return, as % of Dec 2023 AUM",
      "Normalises for segment size: net flows ÷ starting AUM (organic growth) next to market change ÷ starting AUM.")
for k, (name, rs) in enumerate(panels):
    ax = fig.add_subplot(gs[k]); style(ax)
    ys = list(range(len(rs)))[::-1]
    h = 0.36
    for y, (lab, f, m, start) in zip(ys, rs):
        ax.barh(y + h / 2, f / start, height=h, color=FLOW, edgecolor="white", lw=1.5)
        ax.barh(y - h / 2, m / start, height=h, color=MKT, edgecolor="white", lw=1.5)
        ax.text(f / start + 0.003, y + h / 2, f"{f/start:.1%}", va="center", fontsize=8.5)
        ax.text(m / start + 0.003, y - h / 2, f"{m/start:.1%}", va="center", fontsize=8.5)
    ax.set_yticks(ys, [r[0] for r in rs])
    ax.set_xlim(0, 0.22)
    ax.set_xticks([0, .05, .10, .15, .20])
    ax.xaxis.set_major_formatter(lambda v, p: f"{v:.0%}")
    ax.set_title(name, loc="left", fontsize=10, weight="bold", pad=4)
fig.legend(handles=[Patch(color=FLOW, label="Organic growth (net flows ÷ start AUM)"),
                    Patch(color=MKT, label="Market return (market change ÷ start AUM)")],
           loc="upper left", bbox_to_anchor=(0.03, 0.875), ncol=2, frameon=False)
save(fig, "option5_clustered_bar_rates.png")
print("done")
