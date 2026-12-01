"""
HW7 Part A item 5: build data/growth_extract.csv for the Claude prototypes.

Run from the repo root (C:\\MIS3060\\mis3060-bi-ai):
    python hw07/scripts/00_make_extract.py

What it does
------------
Reads ONLY the CSVs in hw07/data/source/ (never Power BI) and writes one row per
year x client tier x region (5 years x 3 tiers x 5 regions = 75 rows):

    year, client_tier, region   the grain
    ending_aum                  BALANCE: total aum on that year's December snapshot (dated YYYY-12-01)
    ending_aum_ly               BALANCE: the same tier x region on the prior year's December
                                snapshot (blank for 2020)
    net_flows                   FLOW: Deposits minus Withdrawals over the calendar year,
                                including post-departure transactions (as Power BI's Net Flows does)
    market_change               ending_aum - ending_aum_ly - net_flows (blank for 2020);
                                same definition as the assignment's DAX [Market Change]
    new_client_aum              BALANCE (information only): this December's AUM of clients who had
                                no snapshot in the prior December (blank for 2020)
    lost_client_aum             BALANCE (information only): prior December's AUM of clients who have
                                no snapshot this December (blank for 2020)

new_client_aum and lost_client_aum do NOT change market_change. They show how much of
market_change comes from clients arriving or leaving rather than from investment performance.

How tier and region are assigned (to match the Power BI model)
--------------------------------------------------------------
- Tier comes from dim_client, joined on the fact row's client_id.
- Region comes from dim_advisor, joined on the FACT row's advisor_id
  (snapshot advisor_id for AUM, transaction advisor_id for flows), because
  fact -> dim_advisor is the active relationship in the model.
"""

from pathlib import Path

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
# Paths are relative to the repo root. We locate the repo root from this file's
# own location (hw07/scripts/ -> two levels up), so the script also works if
# VS Code happens to start it from a different folder.
REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = REPO_ROOT / "hw07" / "data" / "source"
OUTPUT_FILE = REPO_ROOT / "hw07" / "data" / "growth_extract.csv"

YEARS = [2020, 2021, 2022, 2023, 2024]
EXPECTED_ROWS = 75  # 5 years x 3 tiers x 5 regions
TOLERANCE = 0.01    # dollars; allows for floating-point rounding only


def dec_snapshot_date(year: int) -> pd.Timestamp:
    """The December snapshot is dated the 1st of December (e.g. 2024-12-01)."""
    return pd.Timestamp(f"{year}-12-01")


def assert_no_blanks(df: pd.DataFrame, column: str, table: str) -> None:
    """Stop if a text column has missing or empty values.

    This must run BEFORE astype(str): astype(str) turns a missing value into the
    text "nan", which would then look like a real tier, region or txn_type.
    """
    as_text = df[column].astype("string")  # keeps missing values as <NA>
    blank = as_text.isna() | (as_text.str.strip() == "")
    assert not blank.any(), f"{table}.{column} has {blank.sum()} blank values"


# ---------------------------------------------------------------------------
# 1. Load the source tables
# ---------------------------------------------------------------------------
print(f"Reading source CSVs from {SOURCE_DIR}")

snapshots = pd.read_csv(SOURCE_DIR / "fact_portfolio_snapshot.csv",
                        parse_dates=["snapshot_date"])
transactions = pd.read_csv(SOURCE_DIR / "fact_transactions.csv",
                           parse_dates=["txn_date"])
clients = pd.read_csv(SOURCE_DIR / "dim_client.csv")
advisors = pd.read_csv(SOURCE_DIR / "dim_advisor.csv")

# Blank-value checks first, then tidy the text columns so stray spaces can't split a group.
assert_no_blanks(clients, "client_tier", "dim_client")
assert_no_blanks(advisors, "region", "dim_advisor")
assert_no_blanks(transactions, "txn_type", "fact_transactions")

clients["client_tier"] = clients["client_tier"].astype(str).str.strip()
advisors["region"] = advisors["region"].astype(str).str.strip()
transactions["txn_type"] = transactions["txn_type"].astype(str).str.strip()

# Dimension keys must be unique, or a join would duplicate fact rows and inflate totals.
assert clients["client_id"].is_unique, "dim_client has duplicate client_id values"
assert advisors["advisor_id"].is_unique, "dim_advisor has duplicate advisor_id values"

TIERS = sorted(clients["client_tier"].unique())
REGIONS = sorted(advisors["region"].unique())
print(f"Tiers:   {TIERS}")
print(f"Regions: {REGIONS}")
assert len(TIERS) == 3, f"Expected 3 client tiers, found {len(TIERS)}"
assert len(REGIONS) == 5, f"Expected 5 regions, found {len(REGIONS)}"

# Deposit and Withdrawal amounts are stored positive; the sign comes from txn_type.
# A zero, negative or missing amount would mean the sign convention is broken.
found_types = set(transactions["txn_type"].unique())
assert {"Deposit", "Withdrawal"} <= found_types, \
    f"Expected Deposit and Withdrawal in txn_type, found {sorted(found_types)}"
dep_wd = transactions["txn_type"].isin(["Deposit", "Withdrawal"])
assert "is_post_departure_txn" in transactions.columns, \
    "fact_transactions has no is_post_departure_txn column"

bad_amounts = transactions.loc[dep_wd, "amount"]
bad_amounts = bad_amounts[bad_amounts.isna() | (bad_amounts <= 0)]
assert bad_amounts.empty, \
    f"{len(bad_amounts)} Deposit/Withdrawal rows have an amount that is missing or not > 0"


# ---------------------------------------------------------------------------
# 2. Attach tier (via client_id) and region (via the fact row's advisor_id)
# ---------------------------------------------------------------------------
def add_tier_and_region(fact: pd.DataFrame, name: str) -> pd.DataFrame:
    """Join client_tier from dim_client and region from dim_advisor onto a fact table.

    Every fact row must find a match in both dimensions; otherwise its amount would
    silently drop out of the extract, so we stop with an error instead.
    """
    out = fact.merge(clients[["client_id", "client_tier"]],
                     on="client_id", how="left", validate="many_to_one")
    out = out.merge(advisors[["advisor_id", "region"]],
                    on="advisor_id", how="left", validate="many_to_one")

    missing_tier = out["client_tier"].isna().sum()
    missing_region = out["region"].isna().sum()
    assert missing_tier == 0, f"{name}: {missing_tier} rows have a client_id not in dim_client"
    assert missing_region == 0, f"{name}: {missing_region} rows have an advisor_id not in dim_advisor"
    assert len(out) == len(fact), f"{name}: the joins changed the row count"
    return out


def advisor_match_rate(fact: pd.DataFrame) -> float:
    """% of fact rows whose advisor_id equals the client's advisor_id in dim_client.

    If this is 100%, it makes no difference whether region comes from the fact's
    advisor or the client's advisor. If it is lower, the two paths would give
    different regional numbers, and this extract follows the fact's advisor
    (the active relationship in Power BI).
    """
    joined = fact[["client_id", "advisor_id"]].merge(
        clients[["client_id", "advisor_id"]].rename(columns={"advisor_id": "client_advisor_id"}),
        on="client_id", how="left")
    return (joined["advisor_id"] == joined["client_advisor_id"]).mean() * 100


snap_match = advisor_match_rate(snapshots)
txn_match = advisor_match_rate(transactions)
print(f"\nAdvisor check: fact advisor_id = dim_client.advisor_id on "
      f"{snap_match:.2f}% of snapshot rows and {txn_match:.2f}% of transaction rows")
if snap_match < 100 or txn_match < 100:
    print("  WARNING: not 100%. Region here follows the FACT advisor_id, as in the Power BI model.")

snapshots = add_tier_and_region(snapshots, "fact_portfolio_snapshot")
transactions = add_tier_and_region(transactions, "fact_transactions")


# ---------------------------------------------------------------------------
# 3. Ending AUM: the December snapshot (dated YYYY-12-01) of each year
#    A BALANCE: we take one snapshot per year; we never add months together.
# ---------------------------------------------------------------------------
# We filter on snapshot_date itself rather than the year/month columns.
december = snapshots[snapshots["snapshot_date"].isin([dec_snapshot_date(y) for y in YEARS])].copy()
december["year"] = december["snapshot_date"].dt.year

# Every year needs a December snapshot, and each client should appear once per snapshot.
missing_years = sorted(set(YEARS) - set(december["year"]))
assert not missing_years, f"No December snapshot (dated YYYY-12-01) found for {missing_years}"
assert not december.duplicated(["year", "client_id"]).any(), \
    "A client appears more than once in a December snapshot"

ending_aum = (december.groupby(["year", "client_tier", "region"])["aum"]
              .sum().rename("ending_aum"))


# ---------------------------------------------------------------------------
# 4. New-client and lost-client AUM (information only; market_change is unchanged)
# ---------------------------------------------------------------------------
# For each year from 2021:
#   new  = clients on this December's snapshot who were NOT on the prior December's,
#          valued at this December's aum, grouped by this December's tier x region
#   lost = clients on the prior December's snapshot who are NOT on this December's,
#          valued at the prior December's aum, grouped by the prior December's tier x region
new_parts, lost_parts = [], []
for y in YEARS[1:]:
    this_dec = december[december["year"] == y]
    prior_dec = december[december["year"] == y - 1]

    new = this_dec[~this_dec["client_id"].isin(prior_dec["client_id"])]
    lost = prior_dec[~prior_dec["client_id"].isin(this_dec["client_id"])].copy()
    lost["year"] = y  # report the loss in the year it happened

    new_parts.append(new.groupby(["year", "client_tier", "region"])["aum"].sum())
    lost_parts.append(lost.groupby(["year", "client_tier", "region"])["aum"].sum())

new_client_aum = pd.concat(new_parts).rename("new_client_aum")
lost_client_aum = pd.concat(lost_parts).rename("lost_client_aum")


# ---------------------------------------------------------------------------
# 5. Net flows: Deposits minus Withdrawals over the calendar year (a FLOW)
# ---------------------------------------------------------------------------
# Amounts are stored positive, so we give Withdrawals a minus sign.
# Buys, Sells, Dividends and Advisory Fees are not client money in or out, so they are excluded.
# Post-departure transactions are deliberately KEPT, because the Power BI Net Flows measure
# includes them; dropping them here would break the reconciliation.
flows = transactions[transactions["txn_type"].isin(["Deposit", "Withdrawal"])].copy()
flows["signed_amount"] = np.where(flows["txn_type"] == "Deposit",
                                  flows["amount"], -flows["amount"])
flows["year"] = flows["txn_date"].dt.year
flows = flows[flows["year"].isin(YEARS)]

net_flows = (flows.groupby(["year", "client_tier", "region"])["signed_amount"]
             .sum().rename("net_flows"))


# ---------------------------------------------------------------------------
# 6. Build the full 75-row grid and derive the prior-year and market columns
# ---------------------------------------------------------------------------
grid = pd.MultiIndex.from_product([YEARS, TIERS, REGIONS],
                                  names=["year", "client_tier", "region"])
extract = (pd.DataFrame(index=grid)
           .join(ending_aum)
           .join(net_flows)
           .join(new_client_aum)
           .join(lost_client_aum)
           .reset_index()
           .sort_values(["year", "client_tier", "region"])
           .reset_index(drop=True))

# Balances are NOT filled with 0: every tier x region must have December AUM in every year.
# If one is missing, the script stops here and lists the combinations, rather than
# writing a fake 0 balance that would turn into a fake market change.
no_aum = extract[extract["ending_aum"].isna() | (extract["ending_aum"] == 0)]
assert no_aum.empty, (
    "These year x tier x region combinations have no (or zero) December snapshot AUM:\n"
    + no_aum[["year", "client_tier", "region"]].to_string(index=False))

# A FLOW with no Deposit or Withdrawal rows really is 0, so filling net_flows with 0 is correct.
extract["net_flows"] = extract["net_flows"].fillna(0.0)

# New/lost AUM: from 2021 on, a missing value means "no clients arrived/left", i.e. 0.
# For 2020 there is no prior December to compare with, so they stay blank.
is_2020 = extract["year"] == 2020
for col in ["new_client_aum", "lost_client_aum"]:
    extract.loc[~is_2020, col] = extract.loc[~is_2020, col].fillna(0.0)
    extract.loc[is_2020, col] = np.nan

# Prior-year balance: shift ending_aum down one year within each tier x region.
# Because the grid has every year, the previous row in each group is exactly last year.
extract["ending_aum_ly"] = (extract.groupby(["client_tier", "region"])["ending_aum"]
                            .shift(1))

# Market change, exactly as the assignment's DAX measure:
#   Market Change = ([Ending AUM] - [Ending AUM LY]) - [Net Flows]
# Blank for 2020 automatically, because ending_aum_ly is blank there.
extract["market_change"] = (extract["ending_aum"] - extract["ending_aum_ly"]
                            - extract["net_flows"])

extract = extract[["year", "client_tier", "region",
                   "ending_aum", "ending_aum_ly", "net_flows", "market_change",
                   "new_client_aum", "lost_client_aum"]]


# ---------------------------------------------------------------------------
# 7. Checks: stop the script if anything is wrong
# ---------------------------------------------------------------------------
assert len(extract) == EXPECTED_ROWS, f"Expected {EXPECTED_ROWS} rows, got {len(extract)}"
assert not extract.duplicated(["year", "client_tier", "region"]).any(), \
    "Duplicate year x tier x region rows"

blank_in_2020 = ["ending_aum_ly", "market_change", "new_client_aum", "lost_client_aum"]
assert extract.loc[is_2020, blank_in_2020].isna().all().all(), \
    f"2020 rows should have blank {blank_in_2020}"
assert extract.loc[~is_2020, blank_in_2020].notna().all().all(), \
    f"2021-2024 rows should all have {blank_in_2020}"

# Independent checks: re-read the raw fact tables (no joins, no grouping, no shifting)
# and compare yearly totals with the extract.
raw_snap = pd.read_csv(SOURCE_DIR / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"])
raw_txn = pd.read_csv(SOURCE_DIR / "fact_transactions.csv", parse_dates=["txn_date"])
raw_txn["txn_type"] = raw_txn["txn_type"].astype(str).str.strip()

raw_dec_total = {y: raw_snap.loc[raw_snap["snapshot_date"] == dec_snapshot_date(y), "aum"].sum()
                 for y in YEARS}

for y in YEARS:
    rows = extract[extract["year"] == y]

    # (a) ending_aum: the extract's total = the raw December snapshot (dated y-12-01) total.
    assert abs(rows["ending_aum"].sum() - raw_dec_total[y]) <= TOLERANCE, \
        f"{y}: extract ending_aum {rows['ending_aum'].sum():,.2f} != " \
        f"raw December snapshot total {raw_dec_total[y]:,.2f}"

    # (b) net_flows: the extract's total = raw Deposits - raw Withdrawals for the calendar year.
    in_year = raw_txn["txn_date"].dt.year == y
    raw_dep = raw_txn.loc[in_year & (raw_txn["txn_type"] == "Deposit"), "amount"].sum()
    raw_wd = raw_txn.loc[in_year & (raw_txn["txn_type"] == "Withdrawal"), "amount"].sum()
    assert abs(rows["net_flows"].sum() - (raw_dep - raw_wd)) <= TOLERANCE, \
        f"{y}: extract net_flows {rows['net_flows'].sum():,.2f} != " \
        f"raw Deposits - Withdrawals {raw_dep - raw_wd:,.2f}"

    if y == YEARS[0]:
        continue

    # (c) ending_aum_ly: the extract's total = the raw PRIOR December snapshot total.
    #     This tests the year shift, which (a) cannot catch.
    assert abs(rows["ending_aum_ly"].sum() - raw_dec_total[y - 1]) <= TOLERANCE, \
        f"{y}: extract ending_aum_ly {rows['ending_aum_ly'].sum():,.2f} != " \
        f"raw {y - 1} December snapshot total {raw_dec_total[y - 1]:,.2f}"

    # (d) market_change: the extract's total = the same formula on the raw firm totals.
    raw_market = raw_dec_total[y] - raw_dec_total[y - 1] - (raw_dep - raw_wd)
    assert abs(rows["market_change"].sum() - raw_market) <= TOLERANCE, \
        f"{y}: extract market_change {rows['market_change'].sum():,.2f} != " \
        f"raw firm-level market change {raw_market:,.2f}"

print("\nAll checks passed.")


# ---------------------------------------------------------------------------
# 8. Save and summarise
# ---------------------------------------------------------------------------
# Blank cells are written as empty strings, so the 2020 columns are truly blank.
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
extract.round(2).to_csv(OUTPUT_FILE, index=False, na_rep="")
print(f"Wrote {len(extract)} rows to {OUTPUT_FILE}")

money_cols = ["ending_aum", "ending_aum_ly", "net_flows", "market_change"]
pd.options.display.float_format = "{:,.0f}".format
yearly = extract.groupby("year")[money_cols + ["new_client_aum", "lost_client_aum"]].sum(min_count=1)

# Post-departure Deposits and Withdrawals, per year.
post = flows[pd.to_numeric(flows["is_post_departure_txn"], errors="coerce") == 1]
post_summary = (post.pivot_table(index="year", columns="txn_type", values="amount",
                                 aggfunc="sum", fill_value=0)
                .reindex(index=YEARS, columns=["Deposit", "Withdrawal"], fill_value=0))
post_summary["net"] = post_summary["Deposit"] - post_summary["Withdrawal"]
post_summary["rows"] = post.groupby("year").size().reindex(YEARS, fill_value=0)

print("\nPost-departure transactions (is_post_departure_txn = 1), Deposits and Withdrawals")
print("These are INCLUDED in net_flows on purpose, to match the Power BI Net Flows measure.")
print(post_summary.to_string())

print("\nClient acquisition and loss per year (information only; already inside market_change)")
print("new_client_aum  = December snapshot AUM of clients with no snapshot in the prior December")
print("lost_client_aum = prior December snapshot AUM of clients with no snapshot this December")
print(yearly[["market_change", "new_client_aum", "lost_client_aum"]].to_string())

y24 = extract[extract["year"] == 2024]
print("\n2024 firm totals (ending_aum = December snapshot dated 2024-12-01)")
for col in money_cols + ["new_client_aum", "lost_client_aum"]:
    print(f"  {col:<16} {y24[col].sum():>18,.2f}")

print("\n2024 by client tier")
print(y24.groupby("client_tier")[money_cols].sum().to_string())
print("\n2024 by region")
print(y24.groupby("region")[money_cols].sum().to_string())
