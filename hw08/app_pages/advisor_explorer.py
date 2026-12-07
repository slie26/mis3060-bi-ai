"""Advisor Explorer: how does each advisor's book and pricing compare with the firm?

Part 1: a scorecard for ALL advisors (selected year, sidebar filters applied).
Part 2: drill into one advisor (KPI cards, AUM trend, Top 10 clients).

Every KPI comes from wildcat/metrics.py. The small helpers below only
build tables and titles; they do not invent new formulas.
The data was already filtered by tier and region in streamlit_app.py.
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from wildcat.metrics import (
    alpha_signal,
    avg_aum_per_client,
    effective_fee_rate_bps,
    ending_aum,
    ending_clients,
    fee_yield_bps,
    growth_split,
    money,
    weighted_alpha,
)

ACCENT = "#118DFF"  # the one accent color
GREY = "#C8C8C8"    # shading for the selected year
FLAG_GAP_BPS = 3    # flag advisors whose rate is more than 3 bps away from the firm
FLAG_BELOW = "▼ below firm"
FLAG_ABOVE = "▲ above firm"


# ---------------------------------------------------------------------------
# Page helpers (tables and titles only; the KPIs come from metrics.py)
# ---------------------------------------------------------------------------

def bps(x):
    """45.53 -> '45.5 bps'; 'n/a' if missing."""
    if x is None or pd.isna(x):
        return "n/a"
    return f"{x:.1f} bps"


def flag_text(gap):
    """'▼ below firm' if gap < -3 bps, '▲ above firm' if gap > +3 bps, else ''.

    A NaN gap (no fee basis) is not flagged: both comparisons are False.
    """
    if gap < -FLAG_GAP_BPS:
        return FLAG_BELOW
    if gap > FLAG_GAP_BPS:
        return FLAG_ABOVE
    return ""


def build_scorecard(year_df, firm_rate):
    """One row per advisor for the selected year, largest Ending AUM first."""
    rows = []
    for (advisor_id, advisor, region), adv in year_df.groupby(
        ["advisor_id", "advisor", "region"]
    ):
        rate = effective_fee_rate_bps(adv)
        gap = rate - firm_rate
        rows.append({
            "advisor_id": advisor_id,
            "advisor": advisor,
            "region": region,
            "ending_aum": ending_aum(adv),
            "clients": ending_clients(adv),
            "fee_rate_bps": rate,
            "gap_bps": gap,
            "flag": flag_text(gap),
        })
    card = pd.DataFrame(rows)
    return card.sort_values("ending_aum", ascending=False).reset_index(drop=True)


def top_clients(clients, advisor_id, tiers, regions, year):
    """Top 10 clients of one advisor by Ending AUM at the last month of year, with AUM YoY %."""
    # Last month of the selected year and of the prior year in the client table.
    this_month = clients.loc[clients["year"] == year, "month"].max()
    prior_month = clients.loc[clients["year"] == year - 1, "month"].max()

    now = clients[
        (clients["month"] == this_month)
        & (clients["advisor_id"] == advisor_id)      # advisor on the snapshot row
        & clients["client_tier"].isin(tiers)
        & clients["region"].isin(regions)
    ]
    now = now[["client_id", "client", "client_tier", "risk_profile", "aum"]]

    # The same client's AUM at the last month of the prior year (any advisor).
    if pd.isna(prior_month):
        prior = pd.DataFrame(columns=["client_id", "aum_ly"])
    else:
        prior = clients.loc[clients["month"] == prior_month, ["client_id", "aum"]]
        prior = prior.groupby("client_id", as_index=False)["aum"].sum()
        prior = prior.rename(columns={"aum": "aum_ly"})

    top = now.merge(prior, on="client_id", how="left")
    # Shown as a percent number (12.3 means 12.3%); empty if no prior-year AUM.
    has_ly = top["aum_ly"] > 0
    top["aum_yoy_pct"] = (top["aum"] / top["aum_ly"] - 1).where(has_ly) * 100
    top = top.sort_values("aum", ascending=False).head(10)
    return top[["client", "client_tier", "risk_profile", "aum", "aum_yoy_pct"]]


# ---------------------------------------------------------------------------
# Data from the app shell
# ---------------------------------------------------------------------------

year = st.session_state["year"]
filtered = st.session_state["filtered"]
clients = st.session_state["clients"]
tiers = st.session_state["tiers"]
regions = st.session_state["regions"]

st.title("Advisor Explorer")
st.caption(st.session_state["filter_caption"])

year_df = filtered[filtered["year"] == year]

# Empty state: no tier or no region selected, or no rows for this year.
if year_df.empty:
    st.warning("No data for these filters. Pick at least one client tier and one region in the sidebar.")
    st.stop()


# ---------------------------------------------------------------------------
# 1. Scorecard for ALL advisors
# ---------------------------------------------------------------------------

firm_rate = effective_fee_rate_bps(year_df)  # same filtered year, all advisors
scorecard = build_scorecard(year_df, firm_rate)

n_flagged = int((scorecard["flag"] != "").sum())
n_advisors = len(scorecard)
if n_flagged == 0:
    score_title = (f"No advisor prices more than 3 bps away from the firm's "
                   f"{bps(firm_rate)} in {year}")
else:
    score_title = (f"{n_flagged} of {n_advisors} advisors price more than 3 bps "
                   f"away from the firm's {bps(firm_rate)} in {year}")
st.subheader(score_title)

st.dataframe(
    scorecard.drop(columns="advisor_id"),
    width="stretch",
    hide_index=True,
    column_config={
        "advisor": st.column_config.TextColumn("Advisor"),
        "region": st.column_config.TextColumn("Region"),
        "ending_aum": st.column_config.NumberColumn("Ending AUM", format="$%,.0f"),
        "clients": st.column_config.NumberColumn("Clients", format="%d"),
        "fee_rate_bps": st.column_config.NumberColumn("Effective fee rate (bps)", format="%.1f"),
        "gap_bps": st.column_config.NumberColumn("Gap vs. firm (bps)", format="%+.1f"),
        "flag": st.column_config.TextColumn("Flag"),
    },
)
st.caption(
    f"Effective fee rate = fees × 12 × 10,000 ÷ fee basis, for {year}. "
    f"Gap = advisor rate − firm rate ({bps(firm_rate)}). "
    f"Flag: {FLAG_BELOW} if the gap is below −3 bps, {FLAG_ABOVE} if it is above +3 bps, "
    f"empty otherwise."
)


# ---------------------------------------------------------------------------
# 2. Drill into one advisor
# ---------------------------------------------------------------------------

st.divider()
st.header("Drill into one advisor")

advisor_options = scorecard["advisor"].tolist()  # largest Ending AUM first
# Default = largest Ending AUM. If the saved advisor is no longer in the list
# (e.g. the region filter changed), fall back to the default.
if st.session_state.get("advisor") not in advisor_options:
    st.session_state["advisor"] = advisor_options[0]
advisor = st.selectbox("Advisor", advisor_options, key="advisor")

advisor_id = scorecard.loc[scorecard["advisor"] == advisor, "advisor_id"].iloc[0]
adv_all = filtered[filtered["advisor_id"] == advisor_id]  # all years (YoY and trend)
adv_year = adv_all[adv_all["year"] == year]

# --- KPI cards ---
split = growth_split(adv_all, year)
alpha = weighted_alpha(adv_year)
avg_client = avg_aum_per_client(adv_year)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric(
    "Ending AUM",
    money(split["ending_aum"]),
    delta=None if pd.isna(split["aum_yoy"]) else f"{split['aum_yoy']:+.1%} YoY",
    border=True,
)
c2.metric("Ending Clients", f"{ending_clients(adv_year):,}", border=True)
c3.metric("Avg AUM per Client", money(avg_client), border=True)
c4.metric("Fee Yield", bps(fee_yield_bps(adv_year)), border=True)
c5.metric(
    "AUM-Weighted Alpha",
    "n/a" if pd.isna(alpha) else f"{alpha:.2%}",
    delta=alpha_signal(alpha),
    delta_color="off",
    delta_arrow="off",  # a label, not a change: no up/down arrow
    border=True,
)

# --- AUM trend: the advisor's Ending AUM by month, all years ---
# Sum across tiers WITHIN each month. Never across months.
trend = adv_all.groupby("month", as_index=False)["ending_aum"].sum()
trend = trend[trend["ending_aum"] > 0]

if trend.empty:
    st.info(f"{advisor} has no AUM for these filters.")
else:
    first, last = trend.iloc[0], trend.iloc[-1]
    verb = "grew" if last["ending_aum"] >= first["ending_aum"] else "fell"
    change = last["ending_aum"] / first["ending_aum"] - 1
    trend_title = (
        f"{advisor}'s AUM {verb} from {money(first['ending_aum'])} in {first['month']:%b %Y} "
        f"to {money(last['ending_aum'])} in {last['month']:%b %Y} ({change:+.0%})"
    )
    trend_fig = go.Figure(
        go.Scatter(
            x=trend["month"], y=trend["ending_aum"] / 1e6, mode="lines",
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
            "range": [0, trend["ending_aum"].max() / 1e6 * 1.1],  # y-axis starts at $0
            "tickprefix": "$", "ticksuffix": "M", "tickformat": ",.0f",
        },
        height=340,
        margin={"t": 60, "b": 30},
    )
    st.plotly_chart(trend_fig, width="stretch")

# --- Top 10 clients ---
st.subheader("Top 10 clients by Ending AUM")
top10 = top_clients(clients, advisor_id, tiers, regions, year)
if top10.empty:
    st.info(f"{advisor} has no clients at the end of {year} for these filters.")
else:
    st.dataframe(
        top10,
        width="stretch",
        hide_index=True,
        column_config={
            "client": st.column_config.TextColumn("Client"),
            "client_tier": st.column_config.TextColumn("Client tier"),
            "risk_profile": st.column_config.TextColumn("Risk profile"),
            "aum": st.column_config.NumberColumn("Ending AUM", format="$%,.0f"),
            "aum_yoy_pct": st.column_config.NumberColumn("AUM YoY %", format="%+.1f%%"),
        },
    )
    st.caption(
        f"Ending AUM at the last month of {year}. AUM YoY % compares with the same client's "
        f"AUM at the last month of {year - 1}; empty if the client had no AUM then."
    )
