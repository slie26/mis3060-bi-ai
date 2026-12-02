"""
HW7 Part D - Reconcile the Page 1 and Page 2 KPIs against pandas, then check
that data/growth_extract.csv agrees with the reconciliation.

Extended from the HW6 script (hw06/scripts/01_reconcile_measures.py). Same
output columns and the same tolerances; new for HW7: region slices, the
Market Change measure, and the extract check.

What this script does, in order:
  0. Runs a small self-test on hand-built rows, so the trickiest logic
     (pinned last date, suspect exclusion, blank alpha, region taken from the
     FACT row's advisor, Market Change) is proven before any real number is
     trusted.
  1. Loads the Wildcat Capital CSVs from hw07/data/source/ and checks the data
     assumptions the measures depend on.
  2. PART 1 - Recomputes every KPI for every 2024 slice in pandas. Nothing from
     Power BI is read during this step, so the pandas numbers are independent.
  3. Only then reads hw07/reports/powerbi_values.csv (measure, slice, value),
     compares row by row and writes hw07/reports/kpi_reconciliation.csv
     (measure, slice, powerbi_value, pandas_value, abs_diff, match).
  4. PART 2 - Reads hw07/data/growth_extract.csv, checks each 2024 tier x
     region pair appears exactly once, sums the 2024 rows to each tier, each
     region and the firm, compares them with the tier, region and firm rows of
     the reconciliation (BOTH the Power BI and the pandas value) and writes
     hw07/reports/extract_check.csv
     (level, group, measure, extract_value, reconciliation_value, abs_diff, match).
  5. Prints a summary and exits with code 1 if anything does not match.

Run from the repo root (C:\\MIS3060\\mis3060-bi-ai):
    python hw07/scripts/01_reconcile_kpis.py

"Blank" below means the same thing as BLANK() in DAX. In pandas we use None.

How tier and region are assigned (matches the Power BI model and 00_make_extract.py):
  - Tier:   fact row's client_id  -> dim_client.client_tier
  - Region: fact row's advisor_id -> dim_advisor.region
            (snapshot advisor for AUM, transaction advisor for flows, fee
            advisor for fees). This is NOT necessarily the client's current
            advisor in dim_client.
"""

import math
import sys
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# File locations. Paths are built from this script's own location, so the
# script works whether you run it from the repo root or from hw07/scripts.
# ---------------------------------------------------------------------------
HW_DIR = Path(__file__).resolve().parent.parent          # .../hw07
SOURCE_DIR = HW_DIR / "data" / "source"
EXTRACT_FILE = HW_DIR / "data" / "growth_extract.csv"
REPORTS_DIR = HW_DIR / "reports"
PBI_FILE = REPORTS_DIR / "powerbi_values.csv"
OUT_FILE = REPORTS_DIR / "kpi_reconciliation.csv"
EXTRACT_CHECK_FILE = REPORTS_DIR / "extract_check.csv"

YEAR = 2024  # every slice in this assignment is for 2024

# ---------------------------------------------------------------------------
# Tolerances (same as HW6): currency measures may differ by up to one cent;
# ratios, % and bps by up to 0.0001. Ending Clients (a count) and Alpha
# Signal (text) must match exactly.
# ---------------------------------------------------------------------------
CURRENCY_TOL = 0.01
RATIO_TOL = 0.0001

CURRENCY_MEASURES = {
    "Ending AUM",
    "Ending AUM LY",
    "Net Flows",
    "Market Change",
    "Avg AUM per Client",
}
EXACT_MEASURES = {"Ending Clients", "Alpha Signal"}
# Everything else (AUM YoY %, Organic Growth Rate, Fee Yield (bps),
# AUM-Weighted Alpha) is a ratio.

# Which measures must be reconciled for which kind of slice (Part D item 2).
FIRM_MEASURES = ["Ending AUM", "Ending AUM LY", "AUM YoY %", "Net Flows",
                 "Market Change", "Organic Growth Rate"]
SPLIT_MEASURES = ["Ending AUM", "Ending AUM LY", "Net Flows", "Market Change"]
PAGE2_MEASURES = ["Ending AUM", "Ending Clients", "Avg AUM per Client",
                  "Fee Yield (bps)", "AUM-Weighted Alpha", "Alpha Signal"]

TIERS = ["HNW", "Retail", "UHNW"]
REGIONS = ["Mid-Atlantic", "Midwest", "Northeast", "Southeast", "West"]
PAGE2_TIER = "UHNW"  # the one tier chosen for the Page 2 cards

# Extract check: which reconciliation measure lives in which extract column.
EXTRACT_COLUMNS = {
    "Ending AUM": "ending_aum",
    "Ending AUM LY": "ending_aum_ly",
    "Net Flows": "net_flows",
    "Market Change": "market_change",
}


def require(condition, message):
    """Like assert, but it still runs when Python is started with -O."""
    if not condition:
        raise AssertionError(message)


# ===========================================================================
# Step 1 - Load and prepare the data
# ===========================================================================
def to_flag(series, name):
    """Turn a 0/1 column into a clean True/False column.
    Any other value (blank, 2, "yes", ...) stops the script, because we
    could not tell whether that row is suspect or not."""
    numbers = pd.to_numeric(series, errors="coerce")   # text and blanks -> NaN
    bad = series[~numbers.isin([0, 1])]
    require(bad.empty,
            f"{name}: {len(bad)} value(s) are not 0 or 1 "
            f"(e.g. {bad.head(3).tolist()}).")
    return numbers == 1


def prepare_data(snap, fees, txns, clients, advisors, dates):
    """Clean the raw tables and attach tier and region to every fact row, so
    any slice can be filtered the same way the dim_client and dim_advisor
    relationships filter the fact tables in Power BI. The self-test uses this
    same function, so it tests the real preparation code."""
    snap, fees, txns, dates = snap.copy(), fees.copy(), txns.copy(), dates.copy()

    # Drop any time-of-day part so date comparisons are by calendar day only.
    snap["snapshot_date"] = pd.to_datetime(snap["snapshot_date"]).dt.normalize()
    fees["fee_date"] = pd.to_datetime(fees["fee_date"]).dt.normalize()
    txns["txn_date"] = pd.to_datetime(txns["txn_date"]).dt.normalize()
    dates["date"] = pd.to_datetime(dates["date"]).dt.normalize()

    # Dimension keys must be unique, otherwise a lookup would be ambiguous.
    require(clients["client_id"].is_unique, "dim_client has duplicate client_id values.")
    require(advisors["advisor_id"].is_unique, "dim_advisor has duplicate advisor_id values.")

    # Check for missing or empty tier/region text BEFORE any astype(str):
    # astype(str) turns a missing value into the text "nan", which would then
    # look like a real tier or region and form its own group.
    for table, df, col in (("dim_client", clients, "client_tier"),
                           ("dim_advisor", advisors, "region")):
        text = df[col].astype("string")              # keeps missing values as <NA>
        blank = text.isna() | (text.str.strip() == "")
        require(not blank.any(), f"{table}.{col} has {int(blank.sum())} missing or empty value(s).")

    # Trim stray spaces so " UHNW" and "UHNW" are the same group.
    tier_lookup = clients.set_index("client_id")["client_tier"].astype(str).str.strip()
    region_lookup = advisors.set_index("advisor_id")["region"].astype(str).str.strip()

    # Tier from the client; region from the advisor ON THE FACT ROW.
    # dim_client.advisor_id (the client's current advisor) is deliberately NOT
    # used for region; the self-test proves that.
    for df in (snap, fees, txns):
        df["client_tier"] = df["client_id"].map(tier_lookup)
        df["region"] = df["advisor_id"].map(region_lookup)

    snap["is_suspect"] = to_flag(snap["is_return_suspect"], "fact_portfolio_snapshot.is_return_suspect")

    # Trim spaces and ignore upper/lower case, so " Deposit" and "deposit"
    # both count as Deposit.
    txns["txn_type_clean"] = txns["txn_type"].astype(str).str.strip().str.lower()

    return {"snap": snap, "fees": fees, "txns": txns, "dates": dates}


def load_data():
    """Read the CSVs from hw07/data/source/ and prepare them."""
    snap = pd.read_csv(SOURCE_DIR / "fact_portfolio_snapshot.csv")
    fees = pd.read_csv(SOURCE_DIR / "fact_fees.csv")
    txns = pd.read_csv(SOURCE_DIR / "fact_transactions.csv")
    # advisor_id is loaded only so the real data has the same shape as the
    # self-test data; region never comes from it.
    clients = pd.read_csv(SOURCE_DIR / "dim_client.csv",
                          usecols=["client_id", "client_tier", "advisor_id"])
    advisors = pd.read_csv(SOURCE_DIR / "dim_advisor.csv", usecols=["advisor_id", "region"])
    dates = pd.read_csv(SOURCE_DIR / "dim_date.csv")
    return prepare_data(snap, fees, txns, clients, advisors, dates)


def validate_data(data):
    """Stop with a clear message if the data breaks an assumption the
    measures depend on, instead of producing quietly wrong numbers."""
    txns = data["txns"]

    # Net Flows = Deposits - Withdrawals only works if both are stored as
    # positive amounts (the sign comes from txn_type). A negative withdrawal
    # would be subtracted twice; a negative deposit would reduce flows.
    for txn_type in ("deposit", "withdrawal"):
        amounts = txns.loc[txns["txn_type_clean"] == txn_type, "amount"]
        bad = amounts[~(amounts > 0)]  # also catches missing amounts
        require(bad.empty,
                f"{len(bad)} {txn_type.title()} row(s) have an amount that is not > 0 "
                f"(e.g. {bad.head(3).tolist()}).")

    # Every fact row (snapshots, fees AND transactions) must find its tier and
    # its region. A row that does not would vanish from every tier or region
    # slice without any warning.
    for table in ("snap", "fees", "txns"):
        for col, dim in (("client_tier", "dim_client"), ("region", "dim_advisor")):
            missing = int(data[table][col].isna().sum())
            require(missing == 0,
                    f"{table}: {missing} row(s) have no {col} (key not found in {dim}).")

    # The tiers and regions in the data must be exactly the ones we report on,
    # otherwise the tier/region slices would not add up to the firm.
    for table in ("snap", "fees", "txns"):
        found_tiers = set(data[table]["client_tier"])
        found_regions = set(data[table]["region"])
        require(found_tiers <= set(TIERS),
                f"{table}: unexpected tiers in the data: {sorted(found_tiers - set(TIERS))}")
        require(found_regions <= set(REGIONS),
                f"{table}: unexpected regions in the data: {sorted(found_regions - set(REGIONS))}")

    # A fact row outside dim_date's range would be dropped silently in Power
    # BI, so check that none exist.
    first_day, last_day = data["dates"]["date"].min(), data["dates"]["date"].max()
    for table, col in [("snap", "snapshot_date"), ("fees", "fee_date"), ("txns", "txn_date")]:
        values = data[table][col]
        missing = int(values.isna().sum())
        outside = int(((values < first_day) | (values > last_day)).sum())
        require(missing == 0, f"{table}.{col}: {missing} row(s) have no date.")
        require(outside == 0,
                f"{table}.{col}: {outside} row(s) fall outside dim_date "
                f"({first_day.date()} to {last_day.date()}).")


# ===========================================================================
# Step 2 - Define the slices
# A slice is a dict with a date range plus an optional tier and region.
# The labels match the "slice" column in powerbi_values.csv exactly.
# ===========================================================================
def year_slice(year, tier=None, region=None):
    return {"start": pd.Timestamp(year, 1, 1), "end": pd.Timestamp(year, 12, 31),
            "tier": tier, "region": region}


def define_slices():
    """Each label maps to (slice definition, list of measures to reconcile)."""
    slices = {f"{YEAR} firm": (year_slice(YEAR), FIRM_MEASURES)}
    for tier in TIERS:
        slices[f"{YEAR} tier {tier}"] = (year_slice(YEAR, tier=tier), SPLIT_MEASURES)
    for region in REGIONS:
        slices[f"{YEAR} region {region}"] = (year_slice(YEAR, region=region), SPLIT_MEASURES)
    slices[f"{YEAR} page2 {PAGE2_TIER}"] = (year_slice(YEAR, tier=PAGE2_TIER), PAGE2_MEASURES)
    return slices


def shift_back_one_year(slice_def):
    """Move a slice's date range back one year, keeping the same tier and
    region. This mirrors SAMEPERIODLASTYEAR: 2024-01-01..2024-12-31 becomes
    2023-01-01..2023-12-31."""
    shifted = dict(slice_def)
    shifted["start"] = slice_def["start"] - pd.DateOffset(years=1)
    shifted["end"] = slice_def["end"] - pd.DateOffset(years=1)
    return shifted


def filter_rows(df, date_col, slice_def):
    """Keep the rows of a fact table that fall inside the slice."""
    mask = (df[date_col] >= slice_def["start"]) & (df[date_col] <= slice_def["end"])
    if slice_def["tier"] is not None:
        mask &= df["client_tier"] == slice_def["tier"]
    if slice_def["region"] is not None:
        mask &= df["region"] == slice_def["region"]
    return df[mask]


# ===========================================================================
# Small helpers that copy DAX's behavior with blanks
# ===========================================================================
def is_blank(value):
    return value is None or (isinstance(value, float) and math.isnan(value))


def sum_or_blank(series):
    """SUM in DAX returns BLANK when there is nothing to add, not 0."""
    values = series.dropna()
    return None if values.empty else float(values.sum())


def safe_divide(numerator, denominator):
    """Same as DAX DIVIDE: blank if either side is blank or the denominator is 0."""
    if is_blank(numerator) or is_blank(denominator) or denominator == 0:
        return None
    return numerator / denominator


def dax_subtract(a, b):
    """a - b the way DAX does it: BLANK - BLANK is BLANK, but a single BLANK
    acts like 0 (e.g. 100 - BLANK = 100)."""
    if is_blank(a) and is_blank(b):
        return None
    return (0.0 if is_blank(a) else a) - (0.0 if is_blank(b) else b)


def last_snapshot_rows(snap_rows):
    """The rows on the latest snapshot_date inside the slice (the LASTNONBLANK
    idea). Returns None if the slice has no snapshot rows at all."""
    if snap_rows.empty:
        return None
    last_date = snap_rows["snapshot_date"].max()
    return snap_rows[snap_rows["snapshot_date"] == last_date]


def ending_aum(snap, slice_def):
    """Sum of aum on the last snapshot date in the slice."""
    rows = last_snapshot_rows(filter_rows(snap, "snapshot_date", slice_def))
    return None if rows is None else sum_or_blank(rows["aum"])


# ===========================================================================
# Step 3 - Compute all KPIs for one slice (pandas only)
# ===========================================================================
def compute_measures(data, slice_def):
    snap, fees, txns = data["snap"], data["fees"], data["txns"]

    snap_s = filter_rows(snap, "snapshot_date", slice_def)
    fees_s = filter_rows(fees, "fee_date", slice_def)
    txns_s = filter_rows(txns, "txn_date", slice_def)
    last_rows = last_snapshot_rows(snap_s)

    m = {}

    # Base measures. Net Flows = Deposits - Withdrawals (all other txn types,
    # like Buy, Sell or Dividend, are not client money in or out).
    m["Total Fees"] = sum_or_blank(fees_s["amount"])
    deposits = sum_or_blank(txns_s.loc[txns_s["txn_type_clean"] == "deposit", "amount"])
    withdrawals = sum_or_blank(txns_s.loc[txns_s["txn_type_clean"] == "withdrawal", "amount"])
    m["Net Flows"] = dax_subtract(deposits, withdrawals)

    # Balances at the last snapshot in the slice.
    if last_rows is None:
        m["Ending AUM"] = None
        m["Ending Clients"] = None
    else:
        m["Ending AUM"] = sum_or_blank(last_rows["aum"])
        m["Ending Clients"] = int(last_rows["client_id"].nunique())
    m["Avg AUM per Client"] = safe_divide(m["Ending AUM"], m["Ending Clients"])

    # Same balance one year earlier (same tier and region), and growth.
    m["Ending AUM LY"] = ending_aum(snap, shift_back_one_year(slice_def))
    m["AUM YoY %"] = safe_divide(
        None if is_blank(m["Ending AUM"]) or is_blank(m["Ending AUM LY"])
        else m["Ending AUM"] - m["Ending AUM LY"],
        m["Ending AUM LY"],
    )

    # NEW in HW7: Market Change = (Ending AUM - Ending AUM LY) - Net Flows.
    # The part of the year's AUM change NOT explained by net new money.
    m["Market Change"] = dax_subtract(dax_subtract(m["Ending AUM"], m["Ending AUM LY"]),
                                      m["Net Flows"])

    # Fee yield in basis points: monthly fees annualized (x 12) per dollar of
    # monthly AUM (all month-end balances in the slice added up), x 10,000.
    monthly_aum_total = sum_or_blank(snap_s["aum"])
    m["Fee Yield (bps)"] = safe_divide(
        None if is_blank(m["Total Fees"]) else m["Total Fees"] * 12 * 10_000,
        monthly_aum_total,
    )

    # Net new money relative to last year's ending balance.
    m["Organic Growth Rate"] = safe_divide(m["Net Flows"], m["Ending AUM LY"])

    # AUM-weighted alpha at the last snapshot. The last date is found BEFORE
    # dropping suspect rows; then suspects are excluded. A blank alpha adds
    # nothing to the numerator but its aum stays in the denominator, which is
    # what SUMX does with BLANK in DAX.
    if last_rows is None:
        m["AUM-Weighted Alpha"] = None
    else:
        clean = last_rows[~last_rows["is_suspect"]]
        weighted = (clean["aum"] * clean["active_alpha_ytd"]).dropna()
        numerator = None if weighted.empty else float(weighted.sum())
        m["AUM-Weighted Alpha"] = safe_divide(numerator, sum_or_blank(clean["aum"]))

    # Text label from the alpha.
    alpha = m["AUM-Weighted Alpha"]
    if is_blank(alpha):
        m["Alpha Signal"] = None
    elif alpha >= 0.02:
        m["Alpha Signal"] = "Outperforming"
    elif alpha <= -0.02:
        m["Alpha Signal"] = "Lagging"
    else:
        m["Alpha Signal"] = "In line"

    return m


# ===========================================================================
# Step 0 - Self-test on hand-built rows (runs before the real data)
# ===========================================================================
def self_test():
    """Build a tiny dataset where the right and wrong logic give different
    answers, and check that compute_measures gives the right ones.

    Advisors: advisor 1 is in "East", advisor 2 is in "West".

    Snapshot rows:
      - Client 1 (HNW) has by far the biggest balance, 1,000,000, but only on
        2024-11-01. It left before the last date (2024-12-01), so the pinned
        last date must leave it out of Ending AUM.
      - Clients 2-11 (HNW, advisor 1) on 2024-12-01: aum = 10 x client_id
        (20..110), alpha 0.01.
      - Client 12 (HNW, advisor 1) on 2024-12-01: aum 120, alpha BLANK. Its
        aum must stay in the alpha denominator but add nothing to the numerator.
      - Client 13 (HNW, advisor 1) on 2024-12-01: aum 10,000, alpha 0.50,
        is_return_suspect = 1. It counts in Ending AUM but must be left out of
        AUM-Weighted Alpha.
      - Client 20 (Retail, advisor 2) on 2024-12-01: aum 500, alpha BLANK, and
        on 2023-12-01: aum 400. Its slice has no alpha at all, so alpha and
        Alpha Signal must both be blank.
        In dim_client its advisor is advisor 1 (East), but its snapshot and
        transaction rows carry advisor 2 (West). It must land in WEST; if
        region ever came from dim_client.advisor_id, the West/East checks fail.

    Transaction rows (Retail client 20, advisor 2, 2024):
      Deposit 70, Withdrawal 20, Buy 999 (ignored)  -> Net Flows = 50
      Market Change for Retail = (500 - 400) - 50 = 50
    """
    nov, dec, dec23 = "2024-11-01", "2024-12-01", "2023-12-01"
    rows = [(1, 1, nov, 1_000_000.0, 0.10, 0)]
    rows += [(cid, 1, dec, cid * 10.0, 0.01, 0) for cid in range(2, 12)]
    rows += [(12, 1, dec, 120.0, float("nan"), 0),
             (13, 1, dec, 10_000.0, 0.50, 1),
             (20, 2, dec, 500.0, float("nan"), 0),
             (20, 2, dec23, 400.0, float("nan"), 0)]
    snap = pd.DataFrame(rows, columns=["client_id", "advisor_id", "snapshot_date", "aum",
                                       "active_alpha_ytd", "is_return_suspect"])
    # Every client's dim_client advisor is advisor 1 (East), INCLUDING client
    # 20, whose fact rows say advisor 2 (West).
    clients = pd.DataFrame({"client_id": list(range(1, 14)) + [20],
                            "client_tier": ["HNW"] * 13 + ["Retail"],
                            "advisor_id": [1] * 14})
    advisors = pd.DataFrame({"advisor_id": [1, 2], "region": ["East", "West"]})
    fees = pd.DataFrame({"fee_date": pd.to_datetime([]), "client_id": [],
                         "advisor_id": [], "amount": []})
    txns = pd.DataFrame({
        "txn_date": ["2024-03-01", "2024-06-01", "2024-07-01"],
        "client_id": [20, 20, 20],
        "advisor_id": [2, 2, 2],
        "txn_type": [" Deposit", "withdrawal", "Buy"],
        "amount": [70.0, 20.0, 999.0],
    })
    dates = pd.DataFrame({"date": pd.date_range("2023-01-01", "2024-12-31")})

    data = prepare_data(snap, fees, txns, clients, advisors, dates)

    def close(a, b):
        return a is not None and math.isclose(a, b, rel_tol=0, abs_tol=1e-12)

    # --- HNW slice: pinned last date, suspect exclusion, blank alpha ---
    hnw = compute_measures(data, year_slice(2024, tier="HNW"))
    ending = 650 + 120 + 10_000          # clients 2-11, 12 and 13; NOT client 1
    require(close(hnw["Ending AUM"], ending),
            f"Self-test: Ending AUM should be {ending}, got {hnw['Ending AUM']}")
    require(hnw["Ending Clients"] == 12,
            f"Self-test: Ending Clients should be 12, got {hnw['Ending Clients']}")
    alpha = (0.01 * 650) / (650 + 120)
    require(close(hnw["AUM-Weighted Alpha"], alpha),
            f"Self-test: AUM-Weighted Alpha should be {alpha:.6f}, "
            f"got {hnw['AUM-Weighted Alpha']}")
    require(hnw["Alpha Signal"] == "In line",
            f"Self-test: Alpha Signal should be 'In line', got {hnw['Alpha Signal']!r}")

    # --- Retail slice: blank alpha, Net Flows, Market Change ---
    retail = compute_measures(data, year_slice(2024, tier="Retail"))
    require(close(retail["Ending AUM"], 500.0),
            f"Self-test: Retail Ending AUM should be 500, got {retail['Ending AUM']}")
    require(close(retail["Ending AUM LY"], 400.0),
            f"Self-test: Retail Ending AUM LY should be 400, got {retail['Ending AUM LY']}")
    require(close(retail["Net Flows"], 50.0),
            f"Self-test: Retail Net Flows should be 50 (Buy ignored), got {retail['Net Flows']}")
    require(close(retail["Market Change"], 50.0),
            f"Self-test: Retail Market Change should be 50, got {retail['Market Change']}")
    require(retail["AUM-Weighted Alpha"] is None and retail["Alpha Signal"] is None,
            "Self-test: Retail alpha and Alpha Signal should both be blank")

    # --- Region comes from the FACT row's advisor, not dim_client ---
    require(data["snap"].loc[data["snap"]["client_id"] == 20, "region"].eq("West").all(),
            "Self-test: client 20's snapshot rows should be in West (fact advisor 2), "
            "not East (dim_client advisor 1)")
    west = compute_measures(data, year_slice(2024, region="West"))
    east = compute_measures(data, year_slice(2024, region="East"))
    require(close(west["Ending AUM"], 500.0) and close(west["Net Flows"], 50.0),
            f"Self-test: West should hold client 20 (AUM 500, flows 50), got "
            f"AUM {west['Ending AUM']}, flows {west['Net Flows']}")
    require(close(east["Ending AUM"], ending) and east["Net Flows"] is None,
            f"Self-test: East should hold only the HNW clients and no flows, got "
            f"AUM {east['Ending AUM']}, flows {east['Net Flows']}")

    print("Self-test passed (pinned last date, suspect exclusion, blank alpha, "
          "fact-advisor region, Market Change).")


# ===========================================================================
# Step 4 - Compare pandas with Power BI
# ===========================================================================
def measure_type(measure):
    if measure in EXACT_MEASURES:
        return "exact"
    if measure in CURRENCY_MEASURES:
        return "currency"
    return "ratio"


TOLERANCE = {"currency": CURRENCY_TOL, "ratio": RATIO_TOL, "exact": 0.0}


def compare(measure, pbi_text, pandas_value):
    """Return (abs_diff, match, reason).
    No 2024 KPI is allowed to be blank, so any blank is a failure."""
    pbi_blank = pbi_text is None or pbi_text.strip() == ""
    pandas_blank = is_blank(pandas_value)

    if pbi_blank and pandas_blank:
        return None, False, "blank on both sides (no 2024 KPI should be blank)"
    if pbi_blank or pandas_blank:
        return None, False, "blank on one side only"

    if measure == "Alpha Signal":  # text: exact comparison
        same = pbi_text.strip() == str(pandas_value).strip()
        return None, same, "" if same else "text differs"

    # float() reads values with a bare trailing dot, like "244." or
    # "10644971737.", as ordinary numbers (244.0 and 10644971737.0).
    try:
        pbi_number = float(pbi_text)
    except ValueError:
        return None, False, "Power BI value is not a number"

    diff = abs(pbi_number - float(pandas_value))
    ok = diff <= TOLERANCE[measure_type(measure)]
    return diff, ok, "" if ok else "outside tolerance"


def print_diff_summary(result):
    """For each measure: the largest absolute difference (with its tolerance
    and the row it came from) and the largest relative difference
    (abs_diff / |pandas value|). The relative difference is printed for
    information only; pass/fail still uses the absolute HW6 tolerances.
    Text and blank rows have no numeric difference."""
    print("\nLargest differences by measure (pass/fail uses max_abs_diff):")
    numeric = result.dropna(subset=["abs_diff"]).copy()
    pandas_size = numeric["pandas_value"].map(lambda v: abs(float(v)))
    # Relative difference is undefined when the pandas value is 0.
    numeric["rel_diff"] = (numeric["abs_diff"] / pandas_size).where(pandas_size > 0)

    for measure in result["measure"].drop_duplicates():
        rows = numeric[numeric["measure"] == measure]
        if rows.empty:
            print(f"  {measure:<20} no numeric rows (text or blank)")
            continue
        tol = TOLERANCE[measure_type(measure)]
        worst = rows.loc[rows["abs_diff"].idxmax()]
        rel = rows["rel_diff"].max()
        rel_text = "n/a" if pd.isna(rel) else f"{rel:.3e}"
        print(f"  {measure:<20} max_abs_diff = {worst['abs_diff']:.3e} (tolerance {tol:g})  "
              f"max_rel_diff = {rel_text}  worst row: {worst['slice']}")


def reconcile(pandas_results, slices):
    """Part 1: compare every Power BI row with pandas and write
    kpi_reconciliation.csv. Returns the result table (with a 'reason' column
    that is used for printing only)."""
    # dtype=str and keep_default_na=False keep blank cells as "" so we can
    # tell a true BLANK apart from a number, and keep "244." exactly as typed.
    pbi = pd.read_csv(PBI_FILE, dtype=str, keep_default_na=False)
    pbi["measure"] = pbi["measure"].str.strip()
    pbi["slice"] = pbi["slice"].str.strip()

    required = {(m, label) for label, (_, measures) in slices.items() for m in measures}

    # A (measure, slice) exported twice is a failure: we would not know which
    # value is right. The first copy is compared normally; every later copy is
    # written ONCE, marked as a failed duplicate, so it counts once in
    # "Rows checked" and still makes the run fail.
    is_duplicate = pbi.duplicated(["measure", "slice"], keep="first")

    output, reasons = [], []
    for idx, row in pbi.iterrows():
        measure, slice_label, pbi_text = row["measure"], row["slice"], row["value"]
        if (measure, slice_label) not in required:
            output.append([measure, slice_label, pbi_text, None, None, False])
            reasons.append("unknown measure or slice (check spelling)")
            continue
        pandas_value = pandas_results[slice_label][measure]
        if is_duplicate[idx]:
            output.append([measure, slice_label, pbi_text, pandas_value, None, False])
            reasons.append("duplicate row in powerbi_values.csv")
            continue
        abs_diff, match, reason = compare(measure, pbi_text, pandas_value)
        output.append([measure, slice_label, pbi_text, pandas_value, abs_diff, match])
        reasons.append(reason)

    # Any required row that Power BI did not export is a failure too.
    exported = set(zip(pbi["measure"], pbi["slice"]))
    for label, (_, measures) in slices.items():
        for measure in measures:
            if (measure, label) not in exported:
                output.append([measure, label, "(missing)",
                               pandas_results[label][measure], None, False])
                reasons.append("missing from powerbi_values.csv")

    result = pd.DataFrame(
        output,
        columns=["measure", "slice", "powerbi_value", "pandas_value", "abs_diff", "match"],
    )
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUT_FILE, index=False)
    result["reason"] = reasons  # used for printing only, not written to the CSV
    return result


# ===========================================================================
# Step 5 - Part 2: the extract check
# ===========================================================================
def extract_tolerance(rows_summed):
    """Each extract cell was rounded to cents, so each can be off by up to half
    a cent. Summing n cells can therefore add up to n x 0.005 of rounding.
    We allow that, but never less than the usual one cent."""
    return max(CURRENCY_TOL, 0.005 * rows_summed)


def extract_check(result):
    """Sum the 2024 extract rows to each tier, each region and the whole firm,
    and compare with the matching reconciliation rows ("2024 tier ...",
    "2024 region ..." and "2024 firm"). Each output row is one group x measure.
    reconciliation_value is the Power BI value; abs_diff is the LARGER of
    |extract - Power BI| and |extract - pandas|, and match is True only if the
    extract agrees with BOTH sides."""
    extract = pd.read_csv(EXTRACT_FILE)
    extract["client_tier"] = extract["client_tier"].astype(str).str.strip()
    extract["region"] = extract["region"].astype(str).str.strip()
    ext24 = extract[extract["year"] == YEAR]

    # Each 2024 tier x region pair must appear exactly once: a missing pair
    # would make a tier or region too small, a repeated one too big.
    counts = ext24.groupby(["client_tier", "region"]).size()
    expected_pairs = pd.MultiIndex.from_product([TIERS, REGIONS],
                                                names=["client_tier", "region"])
    counts_full = counts.reindex(expected_pairs, fill_value=0)
    wrong = counts_full[counts_full != 1]
    extra = counts.index.difference(expected_pairs)
    require(wrong.empty,
            f"growth_extract.csv: these {YEAR} tier x region pairs do not appear exactly "
            f"once (pair: count): {dict(wrong)}")
    require(extra.empty,
            f"growth_extract.csv: unexpected {YEAR} tier x region pairs: {list(extra)}")

    # Look up a reconciliation row by (measure, slice). For a duplicated
    # Power BI row, the first copy is the one that was compared.
    recon = result.drop_duplicates(["measure", "slice"]).set_index(["measure", "slice"])

    # Three levels: each tier, each region, and the whole firm (all 15 rows).
    levels = [("tier", "client_tier", TIERS),
              ("region", "region", REGIONS),
              ("firm", None, ["firm"])]

    rows, details = [], []
    for level, column, groups in levels:
        for group in groups:
            group_rows = ext24 if column is None else ext24[ext24[column] == group]
            slice_label = f"{YEAR} firm" if level == "firm" else f"{YEAR} {level} {group}"
            tol = extract_tolerance(len(group_rows))
            for measure, ext_col in EXTRACT_COLUMNS.items():
                # min_count=1: if every cell is blank, the sum is blank, not 0.
                ext_value = group_rows[ext_col].sum(min_count=1)

                pbi_value = pandas_value = None
                if (measure, slice_label) in recon.index:
                    rec = recon.loc[(measure, slice_label)]
                    try:
                        pbi_value = float(rec["powerbi_value"])
                    except (TypeError, ValueError):
                        pbi_value = None  # blank or "(missing)"
                    pandas_value = None if is_blank(rec["pandas_value"]) else float(rec["pandas_value"])

                if group_rows.empty or is_blank(ext_value) or pbi_value is None or pandas_value is None:
                    diff, ok = None, False
                    note = "a value is missing or blank"
                else:
                    diff_pbi = abs(ext_value - pbi_value)
                    diff_pandas = abs(ext_value - pandas_value)
                    diff = max(diff_pbi, diff_pandas)
                    ok = diff <= tol
                    note = (f"vs Power BI {diff_pbi:.4f}, vs pandas {diff_pandas:.4f}, "
                            f"tolerance {tol:g}")

                rows.append([level, group, measure,
                             None if is_blank(ext_value) else float(ext_value),
                             pbi_value, diff, ok])
                details.append(note)

    check = pd.DataFrame(rows, columns=["level", "group", "measure", "extract_value",
                                        "reconciliation_value", "abs_diff", "match"])
    check.to_csv(EXTRACT_CHECK_FILE, index=False)
    check["note"] = details  # printing only
    return check


# ===========================================================================
# Main
# ===========================================================================
def main():
    # --- Prove the tricky logic on hand-built data first ---
    self_test()

    # --- PART 1a: independent pandas calculation (Power BI is not touched) ---
    data = load_data()
    validate_data(data)
    slices = define_slices()
    pandas_results = {label: compute_measures(data, slice_def)
                      for label, (slice_def, _) in slices.items()}

    # Sanity check inside pandas: tiers and regions must each add up to the
    # firm for the four split measures. If not, a row lost its tier or region.
    firm = pandas_results[f"{YEAR} firm"]
    for level, groups in (("tier", TIERS), ("region", REGIONS)):
        for measure in SPLIT_MEASURES:
            # A blank anywhere means a slice has no data at all; say which one
            # instead of crashing with a TypeError when adding None.
            blank_labels = [label for label in [f"{YEAR} firm"] +
                            [f"{YEAR} {level} {g}" for g in groups]
                            if is_blank(pandas_results[label][measure])]
            require(not blank_labels,
                    f"pandas: {measure} is blank for {blank_labels}; cannot check that "
                    f"the {level} slices add up to the firm.")
            total = sum(pandas_results[f"{YEAR} {level} {g}"][measure] for g in groups)
            require(abs(total - firm[measure]) <= CURRENCY_TOL,
                    f"pandas: {measure} by {level} adds to {total:,.2f}, "
                    f"but the firm total is {firm[measure]:,.2f}.")

    # --- PART 1b: only now read the Power BI export and compare ---
    result = reconcile(pandas_results, slices)

    checked = len(result)
    matched = int(result["match"].sum())
    print(f"\nPart 1 - KPI reconciliation")
    print(f"  Rows checked: {checked}")
    print(f"  Rows matched: {matched}")
    print(f"  Mismatches:   {checked - matched}")
    print(f"  Written to:   {OUT_FILE}")
    print_diff_summary(result)

    bad = result[~result["match"]]
    if not bad.empty:
        print("\nMismatched KPI rows:")
        for _, r in bad.iterrows():
            print(f"  - {r['measure']} | {r['slice']}: Power BI = {r['powerbi_value']!r}, "
                  f"pandas = {r['pandas_value']!r}, abs_diff = {r['abs_diff']} "
                  f"[{r['reason']}]")

    # --- PART 2: extract check ---
    check = extract_check(result)
    ext_checked = len(check)
    ext_matched = int(check["match"].sum())
    print(f"\nPart 2 - Extract check (2024 rows of growth_extract.csv, summed)")
    print(f"  Rows checked: {ext_checked}  ({len(TIERS)} tiers + {len(REGIONS)} regions "
          f"+ firm) x {len(EXTRACT_COLUMNS)} measures")
    print(f"  Rows matched: {ext_matched}")
    print(f"  Largest abs_diff: {check['abs_diff'].max():.3e}")
    print(f"  Written to:   {EXTRACT_CHECK_FILE}")

    ext_bad = check[~check["match"]]
    if not ext_bad.empty:
        print("\nMismatched extract rows:")
        for _, r in ext_bad.iterrows():
            print(f"  - {r['level']} {r['group']} | {r['measure']}: "
                  f"extract = {r['extract_value']!r}, reconciliation = "
                  f"{r['reconciliation_value']!r} [{r['note']}]")

    # --- Final summary ---
    print(f"\n{matched} of {checked} match; extract check {ext_matched} of {ext_checked} match")

    if not bad.empty or not ext_bad.empty:
        sys.exit(1)


if __name__ == "__main__":
    main()
