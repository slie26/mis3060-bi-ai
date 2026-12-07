"""Client Explorer: how is each client doing against its benchmark?

Part 1: a list of every client at the end of the selected year (sidebar
filters + this page's filters), with a CSV download.
Part 2: drill into one client (KPI cards and return vs. benchmark chart).

Data: st.session_state["clients"] = client_snapshots(), one row per client
per month. Returns are stored as decimals (0.1234 = 12.34%).
"""

import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from wildcat.metrics import money

ACCENT = "#118DFF"  # the client (the one accent color)
GREY = "#8C8C8C"    # the benchmark


# ---------------------------------------------------------------------------
# Page helpers
# ---------------------------------------------------------------------------

def pct(x, decimals=2):
    """0.1234 -> '12.34%'; 'n/a' if missing."""
    if x is None or pd.isna(x):
        return "n/a"
    return f"{x:.{decimals}%}"


def points(x):
    """0.0123 -> '+1.23 pts' (percentage points); 'n/a' if missing."""
    if x is None or pd.isna(x):
        return "n/a"
    return f"{x * 100:+.2f} pts"


def describe(selected, options):
    """'all', 'none', or the selected values joined with commas."""
    if len(selected) == 0:
        return "none"
    if set(selected) == set(options):
        return "all"
    return ", ".join(selected)


# ---------------------------------------------------------------------------
# Data from the app shell
# ---------------------------------------------------------------------------

year = st.session_state["year"]
clients = st.session_state["clients"]
tiers = st.session_state["tiers"]
regions = st.session_state["regions"]

st.title("Client Explorer")
caption_slot = st.empty()  # filled below, once this page's filters are known
caption_slot.caption(st.session_state["filter_caption"])

# Base list: one row per client at the LAST month of the selected year,
# limited to the sidebar tiers and regions.
last_month = clients.loc[clients["year"] == year, "month"].max()
base = clients[
    (clients["month"] == last_month)
    & clients["client_tier"].isin(tiers)
    & clients["region"].isin(regions)
]

# No client at all for the sidebar filters: the slider below needs a min and
# max, so stop before drawing it.
if base.empty:
    st.warning("No clients for these filters. Pick at least one client tier and one region in the sidebar.")
    st.stop()


# ---------------------------------------------------------------------------
# Page-specific filters
# ---------------------------------------------------------------------------

risk_options = sorted(base["risk_profile"].dropna().unique().tolist())

# Slider bounds in $ millions, rounded outward to $0.1M so every client fits.
aum_low = math.floor(base["aum"].min() / 1e6 * 10) / 10
aum_high = math.ceil(base["aum"].max() / 1e6 * 10) / 10
if aum_high <= aum_low:  # only one client (or all the same AUM): slider needs a range
    aum_high = aum_low + 0.1

# Defaults and clean-up go in BEFORE the widgets are drawn.
# Risk: all profiles the first time; later keep only profiles that still exist.
if "risk" not in st.session_state:
    st.session_state["risk"] = risk_options
else:
    st.session_state["risk"] = [r for r in st.session_state["risk"] if r in risk_options]

# AUM range: reset to the full range if the saved range no longer fits
# (e.g. the sidebar filters changed the min or max). Otherwise the slider errors.
saved = st.session_state.get("aum_range")
if saved is None or saved[0] < aum_low or saved[1] > aum_high or saved[0] > saved[1]:
    st.session_state["aum_range"] = (aum_low, aum_high)

st.session_state.setdefault("exclude_suspect", True)

col1, col2, col3 = st.columns([2, 2, 1])
with col1:
    st.multiselect("Risk profile", risk_options, key="risk")
with col2:
    st.slider(
        "Ending AUM ($ millions)",
        min_value=aum_low, max_value=aum_high, step=0.1,
        format="$%.1fM", key="aum_range",
    )
with col3:
    st.write("")  # push the checkbox down to line up with the other widgets
    st.checkbox("Exclude suspect returns", key="exclude_suspect")

risk = st.session_state["risk"]
low, high = st.session_state["aum_range"]
exclude_suspect = st.session_state["exclude_suspect"]

shown = base[
    base["risk_profile"].isin(risk)
    & (base["aum"] >= low * 1e6)
    & (base["aum"] <= high * 1e6)
]
if exclude_suspect:
    shown = shown[shown["is_return_suspect"] == 0]

caption_slot.caption(
    f"{st.session_state['filter_caption']} · "
    f"Risk: {describe(risk, risk_options)} · "
    f"AUM: ${low:,.1f}M–${high:,.1f}M · "
    f"Suspect returns: {'excluded' if exclude_suspect else 'included'}"
    .replace("$", "\\$")  # every $ escaped so Markdown does not read it as math
)

# Empty state: the page filters removed every client.
if shown.empty:
    st.warning("No clients match these filters. Widen the AUM range or pick more risk profiles.")
    st.stop()


# ---------------------------------------------------------------------------
# 1. Client list
# ---------------------------------------------------------------------------

shown = shown.sort_values("aum", ascending=False)

n_clients = len(shown)
n_beat = int((shown["active_alpha_ytd"] > 0).sum())
st.subheader(
    f"{n_beat:,} of {n_clients:,} clients beat their benchmark year-to-date in {year}"
)

# The table people see AND download: readable column names, returns in percent
# (12.34 means 12.34%), so the CSV matches what is on screen.
table = pd.DataFrame({
    "Client": shown["client"],
    "Client tier": shown["client_tier"],
    "Risk profile": shown["risk_profile"],
    "Advisor": shown["advisor"],
    "Region": shown["region"],
    "Benchmark": shown["benchmark"],
    "Ending AUM": shown["aum"].round(0),
    "Return YTD (%)": (shown["return_ytd"] * 100).round(2),
    "Benchmark YTD (%)": (shown["benchmark_return_ytd"] * 100).round(2),
    "Alpha YTD (pts)": (shown["active_alpha_ytd"] * 100).round(2),
})

st.dataframe(
    table,
    width="stretch",
    hide_index=True,
    column_config={
        "Ending AUM": st.column_config.NumberColumn(format="$%,.0f"),
        "Return YTD (%)": st.column_config.NumberColumn("Return YTD", format="%.2f%%"),
        "Benchmark YTD (%)": st.column_config.NumberColumn("Benchmark YTD", format="%.2f%%"),
        "Alpha YTD (pts)": st.column_config.NumberColumn("Alpha YTD", format="%+.2f pts"),
    },
)
st.download_button(
    "Download client list (CSV)",
    data=table.to_csv(index=False).encode("utf-8"),
    file_name=f"wildcat_clients_{year}.csv",
    mime="text/csv",
)
st.caption(
    f"One row per client at {last_month:%b %Y}. Returns are year-to-date. "
    "Alpha = client return − benchmark return, in percentage points. "
    "A client beats its benchmark when alpha is above 0."
)


# ---------------------------------------------------------------------------
# 2. Drill into one client
# ---------------------------------------------------------------------------

st.divider()
st.header("Drill into one client")

# Options are client IDs (some names repeat); the label shows the name.
client_options = shown["client_id"].tolist()  # largest Ending AUM first
labels = dict(zip(shown["client_id"], shown["client"]))
# Default = first row. Fall back to it if the saved client is no longer listed.
if st.session_state.get("client") not in client_options:
    st.session_state["client"] = client_options[0]
client_id = st.selectbox(
    "Client", client_options, key="client",
    format_func=lambda cid: f"{labels[cid]} (ID {cid})",
)

row = shown[shown["client_id"] == client_id].iloc[0]
name, benchmark = row["client"], row["benchmark"]

# --- KPI cards ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Ending AUM", money(row["aum"]), border=True)
c2.metric("Return YTD", pct(row["return_ytd"]), border=True)
c3.metric(f"Benchmark YTD ({benchmark})", pct(row["benchmark_return_ytd"]), border=True)
c4.metric("Alpha YTD", points(row["active_alpha_ytd"]), border=True)

# --- Return vs. benchmark by month, selected year ---
history = clients[(clients["client_id"] == client_id) & (clients["year"] == year)]
if exclude_suspect:
    history = history[history["is_return_suspect"] == 0]
history = history.sort_values("month")

if history.empty:
    st.info(f"No months to chart for {name} in {year} with suspect returns excluded.")
else:
    end = history.iloc[-1]
    gap = end["active_alpha_ytd"] * 100  # percentage points
    through = "" if end["month"].month == 12 else f" through {end['month']:%b}"
    if gap > 0.05:
        chart_title = f"{name} beat the {benchmark} by {gap:.1f} points in {year}{through}"
    elif gap < -0.05:
        chart_title = f"{name} trailed the {benchmark} by {-gap:.1f} points in {year}{through}"
    else:
        chart_title = f"{name} matched the {benchmark} in {year}{through}"

    fig = go.Figure()
    fig.add_scatter(
        x=history["month"], y=history["benchmark_return_ytd"], mode="lines+markers",
        name=benchmark, line={"color": GREY, "width": 2},
        hovertemplate="%{x|%b %Y}: %{y:.2%}<extra>" + benchmark + "</extra>",
    )
    fig.add_scatter(
        x=history["month"], y=history["return_ytd"], mode="lines+markers",
        name=name, line={"color": ACCENT, "width": 2.5},
        hovertemplate="%{x|%b %Y}: %{y:.2%}<extra>" + name + "</extra>",
    )
    fig.add_hline(y=0, line={"color": "#999999", "width": 1})  # zero line
    fig.update_layout(
        title=chart_title,
        yaxis={"tickformat": ".0%", "title": "Return YTD"},
        xaxis={"tickformat": "%b"},
        legend={"orientation": "h", "y": -0.15},
        height=360,
        margin={"t": 60, "b": 30},
    )
    st.plotly_chart(fig, width="stretch")
    if exclude_suspect:
        st.caption("Months flagged as suspect returns are left out of the chart.")
