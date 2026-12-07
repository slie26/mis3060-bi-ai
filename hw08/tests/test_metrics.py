"""Tests for the Wildcat KPI functions (wildcat/metrics.py) on the real data.

Expected values are the verified numbers from Assignment 6 (Power BI).
Run from the hw08 folder:  python -m pytest tests/test_metrics.py -v
"""

import math

import pandas as pd
import pytest

from wildcat import metrics
from wildcat.data import build_monthly, load_tables

DOLLARS = 0.01   # tolerance for dollar amounts
RATE = 0.0001    # tolerance for rates


# ---------------------------------------------------------------------------
# Fixtures: the CSV files are read only once for this whole test file.
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def tables():
    """The raw Wildcat tables, loaded once."""
    return load_tables()


@pytest.fixture(scope="module")
def df(tables):
    """The monthly table: build_monthly(load_tables())."""
    return build_monthly(tables)


@pytest.fixture(scope="module")
def df_2024(df):
    """The monthly table for 2024, all tiers and regions."""
    return df[df["year"] == 2024]


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_firm_2024_kpis(df_2024):
    """Firm-level 2024 AUM, fees, net flows and fee rate match Assignment 6."""
    assert metrics.ending_aum(df_2024) == pytest.approx(12729572078.86, abs=DOLLARS)
    assert metrics.total_fees(df_2024) == pytest.approx(48714005.93, abs=DOLLARS)
    assert metrics.net_flows(df_2024) == pytest.approx(77513055.26, abs=DOLLARS)
    assert metrics.effective_fee_rate_bps(df_2024) == pytest.approx(45.5323, abs=0.01)


def test_growth_split_2024(df):
    """2024 growth splits into market change and net flows exactly as in Assignment 6."""
    split = metrics.growth_split(df, 2024)
    assert split["market_change"] == pytest.approx(2007087286.60, abs=DOLLARS)
    assert split["organic_growth"] == pytest.approx(0.0072816591, abs=RATE)
    assert split["ending_aum_ly"] == pytest.approx(10644971737.00, abs=DOLLARS)
    assert split["aum_yoy"] == pytest.approx(0.1958295798, abs=RATE)


def test_segment_uhnw_2024(df_2024):
    """KPIs for the UHNW tier in 2024 match the Power BI drill-through page."""
    uhnw = df_2024[df_2024["client_tier"] == "UHNW"]
    assert metrics.ending_aum(uhnw) == pytest.approx(9647598426.64, abs=DOLLARS)
    assert metrics.ending_clients(uhnw) == 244
    assert metrics.fee_yield_bps(uhnw) == pytest.approx(36.1422, abs=0.01)
    alpha = metrics.weighted_alpha(uhnw)
    assert alpha == pytest.approx(0.0140966253, abs=RATE)
    assert metrics.alpha_signal(alpha) == "In line"


def test_segment_region_northeast_2024(df_2024):
    """Filtering by region gives the Northeast AUM and net flows from Assignment 6."""
    northeast = df_2024[df_2024["region"] == "Northeast"]
    assert metrics.ending_aum(northeast) == pytest.approx(4.53e9, abs=0.005e9)
    assert metrics.net_flows(northeast) == pytest.approx(32200393.44, abs=DOLLARS)


def test_trap_ending_aum_is_not_sum_of_months(df_2024):
    """Ending AUM uses the last month only, not the sum of all 12 monthly balances."""
    naive_sum = df_2024["ending_aum"].sum()
    assert naive_sum == pytest.approx(135459843783.73, abs=DOLLARS)

    result = metrics.ending_aum(df_2024)
    assert result != pytest.approx(naive_sum, abs=DOLLARS)
    assert result == pytest.approx(12729572078.86, abs=DOLLARS)


def test_first_year_has_no_prior_year(df):
    """2020 has no prior year, so the prior-year numbers are NaN, not 0."""
    split = metrics.growth_split(df, 2020)
    for key in ["ending_aum_ly", "aum_yoy", "market_change", "organic_growth"]:
        assert math.isnan(split[key]), f"{key} should be NaN for 2020"


def test_money_format():
    """money() puts the sign first, picks the right unit and shows n/a for missing."""
    assert metrics.money(-1234567) == "-$1.2M"
    assert metrics.money(float("nan")) == "n/a"
    assert metrics.money(12729572078.86) == "$12.73B"


def test_alpha_excludes_suspect_returns(tables, df):
    """weighted_alpha() matches a recomputation from raw snapshots without suspect rows."""
    snap = tables["fact_portfolio_snapshot"]
    dec = snap[snap["snapshot_date"] == pd.Timestamp("2024-12-01")]
    clean = dec[dec["is_return_suspect"] == 0]

    # The month must contain suspect rows, or this test proves nothing.
    assert (dec["is_return_suspect"] == 1).any()

    expected = (clean["aum"] * clean["active_alpha_ytd"]).sum() / clean["aum"].sum()
    with_suspect = (dec["aum"] * dec["active_alpha_ytd"]).sum() / dec["aum"].sum()

    dec_monthly = df[df["month"] == pd.Timestamp("2024-12-01")]
    result = metrics.weighted_alpha(dec_monthly)

    assert result == pytest.approx(expected, abs=RATE)
    assert with_suspect != pytest.approx(expected, abs=1e-12)


def test_firm_alpha_2024(df_2024):
    """Firm-wide 2024 AUM-weighted alpha (suspect returns excluded) is 1.45%, "In line"."""
    alpha = metrics.weighted_alpha(df_2024)
    assert alpha == pytest.approx(0.0144799468, abs=RATE)
    assert metrics.alpha_signal(alpha) == "In line"


def test_advisor_pricing_flags_2024(df_2024):
    """6 of 25 advisors price more than 3 bps away from the firm rate; Jeffrey Lawrence is furthest (+8.2 bps)."""
    firm_rate = metrics.effective_fee_rate_bps(df_2024)
    gaps = {
        advisor: metrics.effective_fee_rate_bps(rows) - firm_rate
        for advisor, rows in df_2024.groupby("advisor")
    }
    assert len(gaps) == 25
    assert sum(abs(gap) > 3 for gap in gaps.values()) == 6

    furthest = max(gaps, key=lambda advisor: abs(gaps[advisor]))
    assert furthest == "Jeffrey Lawrence"
    assert gaps[furthest] == pytest.approx(8.2, abs=0.05)
