"""Wildcat Capital Insights: entry point of the multi-page Streamlit app.

Run from the hw08 folder:
    streamlit run streamlit_app.py

This file runs on EVERY page view. It:
1. loads the data once (cached),
2. draws the shared sidebar filters,
3. filters the data in ONE place and stores the result in st.session_state,
4. hands over to the page the user picked (st.navigation).
"""

import streamlit as st

from wildcat.data import build_monthly, client_snapshots, load_tables

st.set_page_config(page_title="Wildcat Capital Insights", layout="wide")


# ---------------------------------------------------------------------------
# 1. Load the data once
# ---------------------------------------------------------------------------

@st.cache_data
def load_data():
    """Read the CSVs and build the two app tables. Cached: runs once, not on every click."""
    tables = load_tables()
    monthly = build_monthly(tables)
    clients = client_snapshots(tables)
    return monthly, clients


monthly, clients = load_data()
st.session_state["monthly"] = monthly
st.session_state["clients"] = clients


# ---------------------------------------------------------------------------
# 2. Shared sidebar filters
# ---------------------------------------------------------------------------

year_options = sorted(monthly["year"].unique().tolist())
tier_options = sorted(monthly["client_tier"].dropna().unique().tolist())
region_options = sorted(monthly["region"].dropna().unique().tolist())

# Defaults go in BEFORE the widgets are drawn. setdefault only sets a value
# the first time, so a choice the user made survives page switches.
st.session_state.setdefault("year", year_options[-1])  # latest year
st.session_state.setdefault("tiers", tier_options)      # all tiers
st.session_state.setdefault("regions", region_options)  # all regions

with st.sidebar:
    st.header("Filters")
    st.selectbox("Year", year_options, key="year")
    st.multiselect("Client tier", tier_options, key="tiers")
    st.multiselect("Region", region_options, key="regions")


# ---------------------------------------------------------------------------
# 3. Apply the tier and region filters in ONE place
# ---------------------------------------------------------------------------
# Keep ALL years: growth_split needs the prior year, and the trend shows every year.

filtered = monthly[
    monthly["client_tier"].isin(st.session_state["tiers"])
    & monthly["region"].isin(st.session_state["regions"])
]
st.session_state["filtered"] = filtered


def describe(selected, options):
    """'all', 'none', or the selected values joined with commas."""
    if len(selected) == 0:
        return "none"
    if set(selected) == set(options):
        return "all"
    return ", ".join(selected)


st.session_state["filter_caption"] = (
    f"Filters: {st.session_state['year']} · "
    f"Tiers: {describe(st.session_state['tiers'], tier_options)} · "
    f"Regions: {describe(st.session_state['regions'], region_options)}"
)


# ---------------------------------------------------------------------------
# 4. Pages
# ---------------------------------------------------------------------------

pages = [
    st.Page("app_pages/growth_overview.py", title="Growth Overview", default=True),
    st.Page("app_pages/advisor_explorer.py", title="Advisor Explorer"),
    st.Page("app_pages/client_explorer.py", title="Client Explorer"),
    st.Page("app_pages/about.py", title="About"),
]
st.navigation(pages).run()
