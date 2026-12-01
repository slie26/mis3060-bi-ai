# growth_extract.csv — data dictionary

Built by `scripts/00_make_extract.py` from the Wildcat Capital Clean CSVs in `data/source/` (pandas only, not from Power BI).

**Grain:** one row per **year × client tier × region** — 5 years (2020–2024) × 3 tiers × 5 regions = **75 rows**.
Region comes from the advisor on each fact row (`advisor_id` → `dim_advisor[region]`), the same relationship
the Power BI model uses (it matches `dim_client[advisor_id]` on 100% of rows).

| Column | Type | Meaning | Can it be added across years? |
|---|---|---|---|
| `year` | key | Calendar year | — |
| `client_tier` | key | Retail, HNW or UHNW | — |
| `region` | key | Advisor region | — |
| `ending_aum` | **balance** | AUM on that year's December snapshot (dated YYYY-12-01) | **No.** A point-in-time snapshot; add across tiers or regions for one year, never across years |
| `ending_aum_ly` | **balance** | The same tier × region's `ending_aum` one year earlier; blank for 2020 | **No** |
| `net_flows` | **flow** | Deposits − withdrawals over the calendar year (same definition as the Power BI `Net Flows` measure) | **Yes** |
| `market_change` | **flow** | `ending_aum − ending_aum_ly − net_flows`; blank for 2020 | **Yes**, for the years where it exists |
| `new_client_aum` | **balance** (information only) | December AUM of clients who had no snapshot the December before; blank for 2020 | **No** |
| `lost_client_aum` | **balance** (information only) | Prior-December AUM of clients with no snapshot this December; blank for 2020 | **No** |

## Caveats

- **Dates:** snapshots are dated the **1st** of the month. "Ending AUM" is the snapshot dated YYYY-12-01. Treating it
  as the year-end balance is an assumption; `net_flows` covers the full calendar year (Jan 1–Dec 31).
- **`market_change` is a residual, not a pure market return.** It contains investment performance **plus** fees and
  other cash effects, **plus the whole balance of any client who joined or left**, because a new client's starting
  balance never appears as a Deposit and a departing client's balance never appears as a Withdrawal.
  `new_client_aum` and `lost_client_aum` show how big that effect is: $1.06B in 2021, $1.13B in 2022 and
  −$0.40B in 2023. **In 2024 both are $0**, so 2024's market change is not distorted by client turnover.
- **Post-departure transactions** (`is_post_departure_txn = 1`, all in 2023) are kept in `net_flows` on purpose, to
  match the Power BI `Net Flows` measure.