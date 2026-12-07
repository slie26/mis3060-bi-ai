"""Growth Overview: where did this year's AUM growth come from, new money or markets?

Rebuilds Power BI Page 1 "Growth Drivers". Every number comes from wildcat/metrics.py.
The data was already filtered by tier and region in streamlit_app.py.
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from wildcat.metrics import growth_split, money

ACCENT = "#118DFF"   # Net Flows (the one accent color)
GREY = "#C8C8C8"     # Market Change and balances
DARK_GREY = "#6E6E6E"  # a negative Market Change in the waterfall
LIGHT_GREY = "#E3E3E3"  # the two total bars in the waterfall


def pct(x, decimals=2):
    """0.1958 -> '19.58%'; 'n/a' if missing."""
    if x is None or pd.isna(x):
        return "n/a"
    return f"{x:.{decimals}%}"


def share(part, whole):
    """part / whole, or NaN if whole is 0 or negative (no growth to share)."""
    if pd.isna(whole) or whole <= 0:
        return float("nan")
    return part / whole


# ---------------------------------------------------------------------------
# Data from the app shell
# ---------------------------------------------------------------------------

year = st.session_state["year"]
filtered = st.session_state["filtered"]

st.title("Growth Overview")
st.caption(st.session_state["filter_caption"])

# Empty state: no tier or no region selected, or no rows for this year.
if filtered.empty or filtered[filtered["year"] == year].empty:
    st.warning("No data for these filters. Pick at least one client tier and one region in the sidebar.")
    st.stop()


# ---------------------------------------------------------------------------
# KPI cards
# ---------------------------------------------------------------------------

split = growth_split(filtered, year)
no_prior_year = pd.isna(split["ending_aum_ly"])

col1, col2, col3, col4 = st.columns(4)
col1.metric(
    "Ending AUM",
    money(split["ending_aum"]),
    delta=None if no_prior_year else f"{split['aum_yoy']:+.2%} YoY",
    border=True,
)
col2.metric("Net Flows", money(split["net_flows"]), border=True)
col3.metric("Market Change", money(split["market_change"]), border=True)
col4.metric("Organic Growth Rate", pct(split["organic_growth"]), border=True)

if no_prior_year:
    st.info(
        f"{year} is the first year in the data, so there is no prior-year AUM. "
        "The growth split (Market Change, Organic Growth Rate and the charts) starts in 2021."
    )
    st.stop()


# ---------------------------------------------------------------------------
# Firm-total waterfall: Ending AUM LY -> + Net Flows -> + Market Change -> Ending AUM
# ---------------------------------------------------------------------------

growth = split["ending_aum"] - split["ending_aum_ly"]
market_share = share(split["market_change"], growth)
if pd.isna(market_share):
    waterfall_title = (
        f"AUM fell {money(-growth)} in {year}; net flows were {money(split['net_flows'])}"
    )
elif split["market_change"] < 0:
    waterfall_title = (
        f"New money drove all of {year} growth ({money(split['net_flows'])}); "
        f"markets subtracted {money(-split['market_change'])}"
    )
elif split["net_flows"] < 0:
    waterfall_title = (
        f"Markets drove all of {year} growth; clients withdrew {money(-split['net_flows'])} net"
    )
elif market_share >= 0.5:
    waterfall_title = (
        f"Markets drove {market_share:.0%} of {year} growth; "
        f"new money added only {money(split['net_flows'])}"
    )
else:
    waterfall_title = (
        f"New money drove {1 - market_share:.0%} of {year} growth "
        f"({money(split['net_flows'])}); markets added {money(split['market_change'])}"
    )

# Built from floating bars (go.Bar with a base) instead of go.Waterfall, because
# go.Waterfall gives every increase the same color. This way each step keeps the
# page's color rule: Net Flows blue, Market Change grey, totals lighter grey.
ly, nf, mc, end = (split["ending_aum_ly"], split["net_flows"],
                   split["market_change"], split["ending_aum"])
steps = [
    # label,            bar starts at, bar height, color
    ("Ending AUM LY",   0,             ly,         LIGHT_GREY),
    ("+ Net Flows",     ly,            nf,         ACCENT),
    ("+ Market Change", ly + nf,       mc,         GREY if mc >= 0 else DARK_GREY),
    ("Ending AUM",      0,             end,        LIGHT_GREY),
]
waterfall = go.Figure(
    go.Bar(
        x=[s[0] for s in steps],
        base=[s[1] / 1e9 for s in steps],  # plot in $ billions
        y=[s[2] / 1e9 for s in steps],
        marker_color=[s[3] for s in steps],
        text=[money(s[2]) for s in steps],
        textposition="outside",
        textangle=0,
        hovertemplate="%{x}: %{text}<extra></extra>",
    )
)
# Thin connector lines from the top of one step to the start of the next.
running = [ly, ly + nf, end]
for i, level in enumerate(running):
    waterfall.add_shape(
        type="line", x0=i + 0.4, x1=i + 0.6, y0=level / 1e9, y1=level / 1e9,
        line={"color": "#999999", "width": 1},
    )
waterfall.update_layout(
    title=waterfall_title,
    yaxis={
        # y-axis starts at $0; top fits the tallest step, even when AUM fell
        "range": [0, max(ly, ly + nf, end) / 1e9 * 1.15],
        "tickprefix": "$", "ticksuffix": "B", "tickformat": ".0f",
        "title": None,
    },
    showlegend=False,
    height=380,
    margin={"t": 60, "b": 30},
)
st.plotly_chart(waterfall, width="stretch")


# ---------------------------------------------------------------------------
# Split by client tier and by region: horizontal stacked bars
# ---------------------------------------------------------------------------

def split_by(column):
    """One row per value of column with net_flows, market_change and total growth for the year."""
    rows = []
    for value in sorted(filtered[column].dropna().unique()):
        s = growth_split(filtered[filtered[column] == value], year)
        if pd.isna(s["ending_aum_ly"]):
            continue  # no prior year for this group, no split possible
        rows.append({
            column: value,
            "net_flows": s["net_flows"],
            "market_change": s["market_change"],
            "total": s["net_flows"] + s["market_change"],
        })
    return pd.DataFrame(rows)


def split_bar(df, column, title):
    """Stacked horizontal bar: Net Flows (blue) + Market Change (grey), largest total on top."""
    df = df.sort_values("total")  # Plotly draws the first row at the bottom
    fig = go.Figure()
    fig.add_bar(
        name="Net Flows", y=df[column], x=df["net_flows"] / 1e9, orientation="h",
        marker_color=ACCENT,
        customdata=[money(v) for v in df["net_flows"]],
        hovertemplate="%{y}<br>Net Flows: %{customdata}<extra></extra>",
    )
    fig.add_bar(
        name="Market Change", y=df[column], x=df["market_change"] / 1e9, orientation="h",
        marker_color=GREY,
        text=[money(v) for v in df["market_change"]],
        textposition="inside", insidetextanchor="middle", textangle=0,  # never rotate
        customdata=[money(v) for v in df["market_change"]],
        hovertemplate="%{y}<br>Market Change: %{customdata}<extra></extra>",
    )
    # Total label at the end of each bar.
    for _, row in df.iterrows():
        fig.add_annotation(
            x=max(row["total"], 0) / 1e9, y=row[column], text=money(row["total"]),
            showarrow=False, xanchor="left", xshift=6,
        )
    low = min(0, df[["net_flows", "market_change"]].clip(upper=0).sum(axis=1).min())
    high = max(df["total"].max(), 0)
    fig.update_layout(
        title=title,
        barmode="relative",
        uniformtext={"minsize": 10, "mode": "hide"},  # hide labels that don't fit
        xaxis={
            "range": [low / 1e9 * 1.1, high / 1e9 * 1.2],  # starts at $0 unless a group shrank
            "tickprefix": "$", "ticksuffix": "B", "tickformat": ".1f",
        },
        yaxis={"title": None},
        legend={"orientation": "h", "y": -0.15},
        height=360,
        margin={"t": 60, "b": 30},
    )
    return fig


firm_growth = growth  # total growth for the filtered firm

# --- By client tier ---
tiers = split_by("client_tier")
if not tiers.empty:
    top = tiers.sort_values("total").iloc[-1]
    top_share = share(top["total"], firm_growth)
    top_market = share(top["market_change"], top["total"])
    if pd.isna(top_market):
        how = ""
    elif top["market_change"] < 0:
        how = "all from new money"
    elif top["net_flows"] < 0:
        how = "all from markets"
    elif top_market >= 0.9:
        how = "almost all from markets"
    else:
        how = f"{top_market:.0%} from markets"
    if pd.notna(top_share):
        amount = "all" if top_share >= 1 else f"{top_share:.0%}"
        tier_title = f"{top['client_tier']} drove {amount} of growth, {how}".rstrip(", ")
    else:
        tier_title = f"{top['client_tier']} had the largest change: {money(top['total'])}"
    tier_fig = split_bar(tiers, "client_tier", tier_title)

# --- By region ---
regions = split_by("region")
if not regions.empty:
    top_r = regions.sort_values("total").iloc[-1]
    mostly_markets = (
        (regions["total"] > 0) & (regions["market_change"] > regions["net_flows"])
    ).all()
    lead = f"{top_r['region']} led with {money(top_r['total'])}"
    # <br> puts the second half on its own line so the title fits narrow columns.
    region_title = (f"Every region grew mostly from markets;<br>{lead}"
                    if mostly_markets
                    else f"AUM change by region: net flows and market change;<br>{lead}")
    region_fig = split_bar(regions, "region", region_title)

left, right = st.columns(2)
with left:
    if tiers.empty:
        st.info("No tier has a prior year to compare with.")
    else:
        st.plotly_chart(tier_fig, width="stretch")
with right:
    if regions.empty:
        st.info("No region has a prior year to compare with.")
    else:
        st.plotly_chart(region_fig, width="stretch")


# ---------------------------------------------------------------------------
# AUM trend: Ending AUM by month, all years
# ---------------------------------------------------------------------------
# Sum across rows WITHIN each month (tiers x advisors). Never across months.

trend = filtered.groupby("month", as_index=False)["ending_aum"].sum()
trend = trend[trend["ending_aum"] > 0]
first, last = trend.iloc[0], trend.iloc[-1]
change = share(last["ending_aum"] - first["ending_aum"], first["ending_aum"])
verb = "grew" if last["ending_aum"] >= first["ending_aum"] else "fell"
trend_title = (
    f"AUM {verb} from {money(first['ending_aum'])} in {first['month']:%b %Y} "
    f"to {money(last['ending_aum'])} in {last['month']:%b %Y}"
    + (f" ({change:+.0%})" if pd.notna(change) else "")
)

trend_fig = go.Figure(
    go.Scatter(
        x=trend["month"], y=trend["ending_aum"] / 1e9, mode="lines",
        line={"color": ACCENT, "width": 2.5},
        customdata=[money(v) for v in trend["ending_aum"]],
        hovertemplate="%{x|%b %Y}: %{customdata}<extra></extra>",
    )
)
# Light shading on the selected year so it is easy to find.
trend_fig.add_vrect(
    x0=pd.Timestamp(year, 1, 1), x1=pd.Timestamp(year, 12, 31),
    fillcolor=GREY, opacity=0.25, line_width=0,
    annotation_text=str(year), annotation_position="top left",
)
trend_fig.update_layout(
    title=trend_title,
    yaxis={
        "range": [0, trend["ending_aum"].max() / 1e9 * 1.1],  # y-axis starts at $0
        "tickprefix": "$", "ticksuffix": "B", "tickformat": ".0f",
    },
    height=340,
    margin={"t": 60, "b": 30},
)
st.plotly_chart(trend_fig, width="stretch")


st.caption(
    "Market Change = (Ending AUM − Ending AUM LY) − Net Flows: investment performance "
    "plus fees and other cash effects, not a pure market return."
)
