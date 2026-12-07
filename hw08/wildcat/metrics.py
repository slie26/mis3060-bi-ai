"""KPI functions for the Wildcat Streamlit app.

Each function takes an already-filtered build_monthly() DataFrame and
returns one number (growth_split returns a small dictionary of numbers).
No Streamlit code here.

Rules:
- Balances (ending AUM, clients, AUM-weighted alpha) use the last month
  only; they are never summed across months.
- Flows (fees, net flows) are summed across months.
- Rates are always recomputed from sums, never averaged.
"""

import math

import pandas as pd

NAN = float("nan")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _last_month(df):
    """Rows of df in the last month that has AUM above 0 (empty if none)."""
    with_aum = df[df["ending_aum"] > 0]
    if with_aum.empty:
        return df.iloc[0:0]
    return df[df["month"] == with_aum["month"].max()]


def _divide(top, bottom):
    """top / bottom, or NaN if bottom is 0 or missing."""
    if bottom == 0 or pd.isna(bottom):
        return NAN
    return top / bottom


# ---------------------------------------------------------------------------
# Kept from ICE 13
# ---------------------------------------------------------------------------

def ending_aum(df):
    """Sum of ending_aum in the last month of df with AUM above 0 (0 if none)."""
    return _last_month(df)["ending_aum"].sum()


def total_fees(df):
    """Sum of fee dollars in df."""
    return df["fees"].sum()


def net_flows(df):
    """Sum of deposits minus withdrawals in df."""
    return df["net_flows"].sum()


def effective_fee_rate_bps(df):
    """Sum of fees x 12 x 10,000 / sum of fee_basis (NaN if fee_basis is 0)."""
    return _divide(df["fees"].sum() * 12 * 10_000, df["fee_basis"].sum())


# ---------------------------------------------------------------------------
# New KPIs
# ---------------------------------------------------------------------------

def ending_clients(df):
    """Sum of clients in the last month of df with AUM above 0 (0 if none)."""
    return int(_last_month(df)["clients"].sum())


def avg_aum_per_client(df):
    """ending_aum / ending_clients (NaN if 0 clients)."""
    return _divide(ending_aum(df), ending_clients(df))


def fee_yield_bps(df):
    """Sum of fees x 12 x 10,000 / sum of monthly ending_aum (NaN if 0)."""
    return _divide(df["fees"].sum() * 12 * 10_000, df["ending_aum"].sum())


def growth_split(df, year):
    """Dict of ending_aum, ending_aum_ly, aum_yoy, net_flows, market_change, organic_growth for year (NaN where no prior year)."""
    this_year = df[df["year"] == year]
    last_year = df[df["year"] == year - 1]

    end_aum = ending_aum(this_year)
    flows = net_flows(this_year)

    # No prior-year AUM (e.g. 2020, the first year) -> NaN, not 0.
    if _last_month(last_year).empty:
        end_aum_ly = NAN
    else:
        end_aum_ly = ending_aum(last_year)

    return {
        "ending_aum": end_aum,
        "ending_aum_ly": end_aum_ly,
        "aum_yoy": _divide(end_aum, end_aum_ly) - 1,
        "net_flows": flows,
        "market_change": (end_aum - end_aum_ly) - flows,
        "organic_growth": _divide(flows, end_aum_ly),
    }


def weighted_alpha(df):
    """Sum of alpha_num / sum of alpha_den in the last month of df with AUM above 0 (NaN if alpha_den is 0)."""
    last = _last_month(df)
    return _divide(last["alpha_num"].sum(), last["alpha_den"].sum())


def alpha_signal(alpha):
    """"Outperforming" if alpha >= 0.02, "Lagging" if alpha <= -0.02, "In line" otherwise, "n/a" if missing."""
    if alpha is None or pd.isna(alpha):
        return "n/a"
    if alpha >= 0.02:
        return "Outperforming"
    if alpha <= -0.02:
        return "Lagging"
    return "In line"


# ---------------------------------------------------------------------------
# Formatting
# ---------------------------------------------------------------------------

def money(x):
    """Dollar text: "$12.73B", "$48.7M" or "$512K"; sign first ("-$1.2M"); "n/a" if missing."""
    if x is None or pd.isna(x):
        return "n/a"
    sign = "-" if x < 0 else ""
    x = abs(x)
    if x >= 1e9:
        return f"{sign}${x / 1e9:.2f}B"
    if x >= 1e6:
        return f"{sign}${x / 1e6:.1f}M"
    return f"{sign}${x / 1e3:.0f}K"
