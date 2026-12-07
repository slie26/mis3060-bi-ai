"""About: where do these numbers come from, and how are they calculated?

Static text only: no data loading, no API calls.

Careful with dollar signs: Streamlit Markdown reads "$...$" as math, so any
text with "$" that goes through Markdown (st.markdown, st.info, ...) is shown
with every "$" escaped as "\\$". Tables (st.dataframe) are not Markdown and
need no escaping.
"""

import pandas as pd
import streamlit as st


def no_math(text):
    """Escape every $ so Streamlit Markdown shows it as a dollar sign, not math."""
    return text.replace("$", "\\$")


# ---------------------------------------------------------------------------
# 1. Intro
# ---------------------------------------------------------------------------

st.title("About")
st.markdown(
    "**Wildcat Capital Insights** shows how the firm, each advisor and each client "
    "is doing, so the managing director and advisors can trust the numbers. "
    "It rebuilds my Assignment 7 Power BI report (Page 1 \"Growth Drivers\" and "
    "Page 2 \"Segment Detail\") as a 4-page Streamlit app: Growth Overview, "
    "Advisor Explorer, Client Explorer and this About page. Every KPI is computed "
    "by one function in `wildcat/metrics.py` and checked by tests in "
    "`tests/test_metrics.py`."
)


# ---------------------------------------------------------------------------
# 2. KPI definitions
# ---------------------------------------------------------------------------

st.header("KPI definitions")

kpis = pd.DataFrame(
    [
        ("Ending AUM", "Sum of client AUM in the last month of the period (snapshot).",
         "Balance", "ending_aum"),
        ("Ending Clients", "Number of clients with a snapshot in the last month of the period.",
         "Balance", "ending_clients"),
        ("Avg AUM per Client", "Ending AUM ÷ Ending Clients.",
         "Rate", "avg_aum_per_client"),
        ("Total Fees", "Sum of fee dollars over the months of the period.",
         "Flow", "total_fees"),
        ("Net Flows", "Deposits minus withdrawals, summed over the months of the period.",
         "Flow", "net_flows"),
        ("Effective Fee Rate (bps)", "Sum of fees × 12 × 10,000 ÷ sum of fee basis (monthly fees annualized).",
         "Rate", "effective_fee_rate_bps"),
        ("Fee Yield (bps)", "Sum of fees × 12 × 10,000 ÷ sum of monthly Ending AUM.",
         "Rate", "fee_yield_bps"),
        ("Market Change", "(Ending AUM − Ending AUM last year) − Net Flows. A residual.",
         "Flow (derived)", "growth_split → market_change"),
        ("Organic Growth Rate", "Net Flows ÷ Ending AUM last year.",
         "Rate", "growth_split → organic_growth"),
        ("AUM YoY %", "Ending AUM ÷ Ending AUM last year − 1.",
         "Rate", "growth_split → aum_yoy"),
        ("AUM-Weighted Alpha", "Sum of AUM × active alpha YTD ÷ sum of AUM, last month only, suspect returns excluded.",
         "Balance (rate)", "weighted_alpha"),
        ("Alpha Signal", "\"Outperforming\" if alpha ≥ +2%, \"Lagging\" if alpha ≤ −2%, \"In line\" otherwise.",
         "Label", "alpha_signal"),
    ],
    columns=["KPI", "Definition", "Type", "metrics.py function"],
)
st.dataframe(
    kpis,
    width="stretch",
    hide_index=True,
    column_config={
        "KPI": st.column_config.TextColumn(width="medium"),
        "Definition": st.column_config.TextColumn(width="large"),
        "Type": st.column_config.TextColumn("Balance / flow / rate", width="small"),
        "metrics.py function": st.column_config.TextColumn(width="medium"),
    },
)
st.caption(
    "Balances use the last month of the period and are never summed across months. "
    "Flows are summed across months. Rates are always recomputed from sums, never averaged."
)


# ---------------------------------------------------------------------------
# 3. Data limitations
# ---------------------------------------------------------------------------

st.header("Data limitations")
st.markdown(
    "- **Synthetic data.** Wildcat Capital is a fictional firm; the data is generated for coursework.\n"
    "- **Market Change is a residual.** It is what is left after net flows: investment "
    "performance plus fees and other cash effects. It is not a pure market return.\n"
    "- **Suspect returns.** Rows with `is_return_suspect = 1` are excluded from AUM-weighted "
    "alpha, and can be excluded on the Client Explorer with the \"Exclude suspect returns\" box.\n"
    "- **Month-end timing.** \"December\" AUM is the snapshot dated the 1st of the month "
    "(e.g. 2024-12-01), while fees and flows cover the whole month.\n"
    "- **Region** comes from the advisor on each fact row (via the advisor table), not from the client.\n"
    "- **2020 has no prior year**, so Market Change, Organic Growth Rate and AUM YoY % "
    "start in 2021."
)


# ---------------------------------------------------------------------------
# 4. Summary for the managing director
# ---------------------------------------------------------------------------

SUMMARY = (
    "Wildcat Capital's 2024 growth came from markets, not new money. Assets under "
    "management ended the year at $12.73B, up 19.58% from $10.64B at the end of 2023, "
    "an increase of $2.08B. Market Change supplied $2.01B, or 96% of that increase, "
    "while net flows added only $77.5M, an organic growth rate of 0.73%. The firm earned "
    "$48.7M in fees, an effective fee rate of 45.5 bps, and 6 of our 25 advisors price "
    "more than 3 bps away from that firm rate. UHNW clients hold $9.65B of our assets, "
    "and their AUM-weighted alpha of 1.41% is in line with their benchmarks, as is the "
    "firm-wide 1.45% (suspect returns excluded). The Northeast is our largest region, "
    "with $4.53B in AUM and $32.2M in net flows. One limitation: Market Change is a "
    "residual that includes performance plus fees and other cash effects, so it is not "
    "a pure market return."
)

st.header("Summary for the managing director")
st.markdown("**AI-assisted (drafted by Claude), edited and audited by Sarah Lie**")
st.info(no_math(SUMMARY))  # every $ escaped so it is not read as math


# ---------------------------------------------------------------------------
# 5. Audit table: every number in the summary -> function -> test -> Assignment 6
# ---------------------------------------------------------------------------

st.header("Audit table")

audit = pd.DataFrame(
    [
        ("$12.73B", "ending_aum", "test_firm_2024_kpis", "$12,729,572,078.86"),
        ("19.58% and $10.64B", "growth_split → aum_yoy / ending_aum_ly",
         "test_growth_split_2024", "19.58% / $10,644,971,737.00"),
        ("$2.08B", "growth_split → ending_aum − ending_aum_ly",
         "test_growth_split_2024", "$2,084,600,341.86"),
        ("$2.01B and 96%", "growth_split → market_change, and market_change ÷ increase",
         "test_growth_split_2024", "$2,007,087,286.60 / 96.3%"),
        ("$77.5M", "net_flows", "test_firm_2024_kpis", "$77,513,055.26"),
        ("0.73%", "growth_split → organic_growth", "test_growth_split_2024", "0.73%"),
        ("$48.7M", "total_fees", "test_firm_2024_kpis", "$48,714,005.93"),
        ("45.5 bps", "effective_fee_rate_bps", "test_firm_2024_kpis", "45.53 bps"),
        ("6 of 25", "effective_fee_rate_bps per advisor (|gap| > 3 bps)",
         "test_advisor_pricing_flags_2024", "New in the app (no Power BI value)"),
        ("$9.65B and 1.41%", "ending_aum, weighted_alpha on UHNW",
         "test_segment_uhnw_2024", "$9,647,598,426.64 / 1.41%"),
        ("1.45%", "weighted_alpha", "test_firm_alpha_2024", "1.45%"),
        ("$4.53B and $32.2M", "ending_aum, net_flows on Northeast",
         "test_segment_region_northeast_2024", "$4.53B / $32,200,393.44"),
    ],
    columns=["Number in summary", "metrics.py function", "Test in tests/test_metrics.py",
             "Assignment 6 value"],
)
audit["Status"] = "Verified"

st.dataframe(audit, width="stretch", hide_index=True)
st.caption(
    "Status \"Verified\" means the test passes with python -m pytest -q. "
    "$2.08B and 96% are computed from Ending AUM, Ending AUM LY and Market Change, "
    "which test_growth_split_2024 and test_firm_2024_kpis check."
    .replace("$", "\\$")
)
