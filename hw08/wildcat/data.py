"""Data layer for the Wildcat multi-page Streamlit app.

Loads the Wildcat CSV files and builds the two tables the app uses:
- build_monthly():    one row per month x client_tier x advisor_id
- client_snapshots(): one row per client per month

Pandas only: no Streamlit code here. Caching happens in streamlit_app.py.

Business rule: AUM is a balance. Summing AUM across clients within one
month is correct; never sum it across months.
"""

from pathlib import Path

import pandas as pd

# data.py sits in hw08/wildcat/, so go up one folder to hw08/ and then
# into data/wildcat. Built from this file's own location, so it works
# on any computer.
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "wildcat"

# The six files we need, and which columns in each are dates.
TABLE_DATE_COLUMNS = {
    "dim_client": [],
    "dim_advisor": [],
    "dim_benchmark": [],
    "fact_portfolio_snapshot": ["snapshot_date"],
    "fact_fees": ["fee_date"],
    "fact_transactions": ["txn_date"],
}

KEYS = ["month", "client_tier", "advisor_id"]


def load_tables():
    """Return a dictionary of the six Wildcat tables, keyed by file name without ".csv"."""
    tables = {}
    for name, date_cols in TABLE_DATE_COLUMNS.items():
        tables[name] = pd.read_csv(DATA_DIR / f"{name}.csv", parse_dates=date_cols)

    # Full advisor name, e.g. "Danielle Johnson".
    advisors = tables["dim_advisor"]
    advisors["advisor"] = advisors["first_name"] + " " + advisors["last_name"]

    # Full client name, e.g. "Cassie Shelton".
    clients = tables["dim_client"]
    clients["client"] = clients["first_name"] + " " + clients["last_name"]

    return tables


def build_monthly(tables):
    """Return one row per month x client_tier x advisor_id with AUM, clients, fees, flows and alpha parts.

    Columns: month, year, client_tier, advisor_id, advisor, region,
    ending_aum, clients, fees, fee_basis, net_flows, alpha_num, alpha_den.

    AUM-weighted alpha for any filtered set of rows (one month only, it is
    a balance) = alpha_num.sum() / alpha_den.sum().
    """
    client_tier = tables["dim_client"][["client_id", "client_tier"]]

    # a. Snapshots -> ending AUM, number of clients, and the two alpha parts.
    snap = tables["fact_portfolio_snapshot"].merge(client_tier, on="client_id", how="left")
    snap["month"] = snap["snapshot_date"]
    # Alpha parts count only rows whose return is NOT suspect; other rows get 0.
    clean = snap["is_return_suspect"] == 0
    snap["alpha_num_part"] = (snap["aum"] * snap["active_alpha_ytd"]).where(clean, 0)
    snap["alpha_den_part"] = snap["aum"].where(clean, 0)
    snap_monthly = snap.groupby(KEYS, as_index=False).agg(
        ending_aum=("aum", "sum"),
        clients=("client_id", "nunique"),
        alpha_num=("alpha_num_part", "sum"),
        alpha_den=("alpha_den_part", "sum"),
    )

    # b. Fees -> total fees and the AUM they were charged on.
    fees = tables["fact_fees"].merge(client_tier, on="client_id", how="left")
    fees["month"] = fees["fee_date"]
    fee_monthly = fees.groupby(KEYS, as_index=False).agg(
        fees=("amount", "sum"),
        fee_basis=("aum_basis", "sum"),
    )

    # c. Transactions -> net flows (deposits minus withdrawals).
    txn = tables["fact_transactions"]
    txn = txn[txn["txn_type"].isin(["Deposit", "Withdrawal"])].copy()
    txn = txn.merge(client_tier, on="client_id", how="left")
    # First day of the month, same date type as snapshot_date and fee_date.
    txn["month"] = txn["txn_date"].dt.to_period("M").dt.to_timestamp()
    txn["signed_amount"] = txn["amount"].where(txn["txn_type"] == "Deposit", -txn["amount"])
    flow_monthly = txn.groupby(KEYS, as_index=False).agg(
        net_flows=("signed_amount", "sum"),
    )

    # d. Combine a, b and c; keep every row that appears in any of them.
    monthly = (
        snap_monthly
        .merge(fee_monthly, on=KEYS, how="outer")
        .merge(flow_monthly, on=KEYS, how="outer")
    )
    number_cols = [
        "ending_aum", "clients", "fees", "fee_basis", "net_flows",
        "alpha_num", "alpha_den",
    ]
    monthly[number_cols] = monthly[number_cols].fillna(0)
    monthly["clients"] = monthly["clients"].astype(int)

    advisors = tables["dim_advisor"][["advisor_id", "advisor", "region"]]
    monthly = monthly.merge(advisors, on="advisor_id", how="left")
    monthly["year"] = monthly["month"].dt.year

    columns = [
        "month", "year", "client_tier", "advisor_id", "advisor", "region",
        "ending_aum", "clients", "fees", "fee_basis", "net_flows",
        "alpha_num", "alpha_den",
    ]
    return monthly[columns].sort_values(KEYS).reset_index(drop=True)


def client_snapshots(tables):
    """Return one row per client per month with client, advisor, benchmark, AUM and return columns."""
    snap = tables["fact_portfolio_snapshot"]

    clients = tables["dim_client"][["client_id", "client", "client_tier", "risk_profile"]]
    advisors = tables["dim_advisor"][["advisor_id", "advisor", "region"]]
    benchmarks = tables["dim_benchmark"][["benchmark_id", "name"]].rename(
        columns={"name": "benchmark"}
    )

    # The snapshot file has its own whole-number "month" column (1-12);
    # drop it so "month" can become the snapshot date instead.
    df = (
        snap.drop(columns=["month"])
        .merge(clients, on="client_id", how="left")
        .merge(advisors, on="advisor_id", how="left")  # advisor on the snapshot row
        .merge(benchmarks, on="benchmark_id", how="left")
    )
    df["month"] = df["snapshot_date"]

    columns = [
        "month", "year", "client_id", "client", "client_tier", "risk_profile",
        "advisor_id", "advisor", "region", "benchmark",
        "aum", "return_ytd", "benchmark_return_ytd", "active_alpha_ytd",
        "is_return_suspect",
    ]
    return df[columns].sort_values(["client_id", "month"]).reset_index(drop=True)
