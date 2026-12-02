# HW7 — Where Did 2024 Growth Come From? A Two-Page Wildcat Dashboard

MIS3060 Business Intelligence with AI · Sarah Lie

**Answer in one line:** AUM grew $2.08B (+19.6%) in 2024; Market Change supplied $2.01B (96%) and net new money only $77.5M (0.73% organic growth). UHNW clients drove the market gains; Retail brought the most new money.

## Folder structure

```
hw07/
├── README.md                       ← this file
├── design_plan.md                  ← Part A (incl. item 6: Claude-assisted formatting measure)
├── executive_summary.md            ← Part F: summary + audit table
├── claude_code_review.md           ← Claude Code reviews of both scripts
├── design/
│   ├── wireframe_page1.png         ← Part A wireframes (drafted with Claude)
│   ├── wireframe_page2.png
│   └── prototypes/                 ← 5 Claude chart prototypes, make_prototypes.py, claude_prototypes.md
├── scripts/
│   ├── 00_make_extract.py          ← Part A: builds data/growth_extract.csv with pandas
│   └── 01_reconcile_kpis.py        ← Part D: KPI reconciliation + extract check
├── data/
│   ├── source/                     ← the 8 Wildcat Capital Clean CSVs
│   ├── growth_extract.csv          ← 75 rows: year × client tier × region
│   └── README.md                   ← balance vs flow for every column
├── dashboard/
│   ├── hw07.pbix                   ← the report (~22 MB, under GitHub's 100 MB limit)
│   ├── page1.png                   ← Growth Drivers (slicers visible)
│   └── page2.png                   ← Segment Detail after drilling through on UHNW
├── reports/
│   ├── powerbi_values.csv          ← 44 values read from Power BI (DAX query view)
│   ├── kpi_reconciliation.csv      ← 44 of 44 match
│   └── extract_check.csv           ← 36 of 36 match
└── claude/
    ├── formatting_measure_session.md   ← prompt + response for the Growth Title measure
    ├── claude_critique_response.md     ← Claude's full design critique
    ├── design_critique.md              ← Part E decision log
    ├── before.png
    └── after.png
```

## How to run

From the repo root (`C:\MIS3060\mis3060-bi-ai`), with the venv active:

    python hw07\scripts\00_make_extract.py
    python hw07\scripts\01_reconcile_kpis.py

- `00_make_extract.py` reads only `data/source/` and writes `data/growth_extract.csv` (75 rows). It stops if any check fails.
- `01_reconcile_kpis.py` runs a self-test, recomputes every KPI in pandas from `data/source/` without reading Power BI, then compares with `reports/powerbi_values.csv` and writes `reports/kpi_reconciliation.csv` and `reports/extract_check.csv`. Current result: **44 of 44 match; extract check 36 of 36 match.** Largest absolute difference: about $0.00001.
- `reports/powerbi_values.csv` was produced by one DAX query in DAX query view (all 2024: firm KPIs, each tier, each region, and the Page 2 cards for UHNW), then converted from tabs to commas.

**Note:** on the first run, Windows Smart App Control blocked a numpy file (`_philox…pyd`) and the script stopped with "DLL load failed". Running it again worked; nothing in the code changed.

## Power BI notes

- Built in Power BI Desktop on the Apporto virtual desktop, starting from `ICE12.pbix`. I added the missing measures (Ending AUM LY, AUM YoY %, Ending Clients, Avg AUM per Client, Fee Yield (bps), Organic Growth Rate, Alpha Signal, Top 10 Client Share, Market Change), replaced ICE 12's `AUM-Weighted Alpha` with the Assignment 6 version (last snapshot only, suspects excluded), and checked all 12 against the Assignment 6 values for 2024 before building.
- **Cards and KPI visuals did not render on Apporto** (blank, "formatting options are unavailable"; the same happened in HW6). The data behind them was correct ("Show as a table" displayed the right values). I therefore built every KPI tile as a **single-row table**, which renders reliably; Ending AUM's tile shows AUM YoY % as its comparison column.
- Dynamic elements: `Growth Title` (Claude-assisted insight title on the firm-total chart), `Segment Subtitle` on Page 2, and dynamic **alt text (fx)** on all KPI tiles and charts via `Alt …` measures. The slicers and caveat text box have static alt text.
- Buttons need **Ctrl + click** while editing in Power BI Desktop; the back button works.

## Extract check (Part D3)

`01_reconcile_kpis.py` sums the 2024 rows of `data/growth_extract.csv` to each client tier and each region and compares them with the matching rows of `kpi_reconciliation.csv` (both the Power BI and the pandas values). It also checks that every tier × region pair appears exactly once and that the extract's 2024 totals equal the `2024 firm` rows.

**Result: 36 of 36 match** (12 tier rows, 20 region rows, 4 firm rows: Ending AUM, Ending AUM LY, Net Flows, Market Change). Tolerance is 0.005 per summed extract row (each cell was rounded to cents); the actual largest gap was about $0.00001. Details: `reports/extract_check.csv`.

## Filter audit (Part D4)

### Page 1 — Growth Drivers
| Type | Filter / interaction | Effect | Silent change? |
|---|---|---|---|
| Report-level filters | None | — | No |
| Page-level filters | None | — | No |
| Slicer | `dim_date[year]`, saved on **2024** | Filters every visual on the page; carried to Page 2 by drill-through | No, visible at top left |
| Slicer | `dim_client[primary_account_type]`, saved on **All** | Filters every visual; carried to Page 2 | No, visible at top left |
| Visual-level filters | None active (the fields Power BI lists under "Filters on this visual" are all "is (All)") | — | No |
| Edited interaction | Tier chart → firm-total chart: **None** | Clicking a tier never changes the firm-total bar, so it always shows the whole firm | No, by design (design plan, item 4); the KPI tiles and region chart still respond |
| Edited interaction | Region chart → firm-total chart: **None** | Same as above | No, by design |
| Default interactions | Tier ↔ region charts highlight each other; tier/region clicks filter the KPI tiles | Standard cross-filtering | No |

### Page 2 — Segment Detail
| Type | Filter / interaction | Effect | Silent change? |
|---|---|---|---|
| Drill-through filter | `dim_client[client_tier]`, **Keep all filters: On** | Page shows only the chosen tier; the year and account-type slicers carry over | No, the subtitle states it (e.g. "UHNW clients — 2024") and the Drill through box shows it in `page2.png` |
| Report-level / page-level filters | None besides the drill-through | — | No |
| Visual-level filter | Top 10 table: `client_id` **Top N = 10 by Ending AUM** | Limits the table to 10 rows; its Total row is the top-10 total only | No, the table title says "Top 10 clients by Ending AUM"; the top-10 total ($784,005,019.49 for UHNW) equals 8.13% of UHNW AUM, matching `Top 10 Client Share` |
| Edited interactions | None | — | No |

**Confirmation:** the reconciled Power BI values were read with a DAX query whose filters are stated explicitly (year = 2024, plus tier, region or UHNW), not from the visuals. The visuals show the same values: the Page 1 tiles at 2024 and the Page 2 tiles after drilling through on UHNW ($9,647,598,426.64 · 244 · $39,539,337.81 · 36.14 · 1.41% In line) match the `2024 firm` and `2024 page2 UHNW` rows of `kpi_reconciliation.csv`. No filter or interaction changes a number without saying so on the page.

## What Claude Code flagged and what I did

Full text of both reviews is in `claude_code_review.md`.

### `00_make_extract.py`
| Claude Code finding | What I did |
|---|---|
| `market_change` absorbs the whole balance of clients who join or leave ($1.06B of new clients in 2021, $1.13B in 2022, −$0.40B lost in 2023) | Kept the assignment's definition (it must reconcile with the DAX), but added `new_client_aum` and `lost_client_aum` columns and documented the effect in `data/README.md`. In 2024 both are $0, so 2024 is not distorted |
| Post-departure transactions (all in 2023) are silently kept in `net_flows` | Kept on purpose to match the Power BI `Net Flows` measure; the script now prints them and the data README says so |
| "December month-end" label is an assumption (snapshots are dated the 1st) | Relabelled as "the December snapshot (dated YYYY-12-01)" in the script and README |
| Missing balances were silently filled with 0 | Removed `fillna(0)`; the script now fails if any year × tier × region has no December AUM |
| The AUM-change check and the 2021–24 not-blank check could never fail; `net_flows` was never reconciled | Replaced with checks that can fail: an independent per-year net-flows reconciliation against raw deposits − withdrawals, and positive-amount asserts |
| `astype(str)` could turn blanks into the text "nan" | Blank tier, region and txn_type are now checked before any conversion |

### `01_reconcile_kpis.py`
| Claude Code finding | What I did |
|---|---|
| The self-test's region check could not fail (the test data had no client advisor to fall back on) | Added a `dim_client` advisor in a different region from the fact-row advisor, so the test fails if region ever comes from `dim_client` |
| Duplicate Power BI rows were counted three times | Each duplicate now counts once (the run still fails) |
| A missing tier could slip through for fees; a blank slice crashed the add-up check with a TypeError | Tier checked before `astype(str)` for every fact table; the add-up check gives a clear message |
| Extract check didn't confirm each tier × region pair appears exactly once, or the firm total | Added both checks (extract check went from 32 to 36 rows) |
| Suspect flags other than 0/1 were silently treated as not suspect; deposits weren't sign-checked | Both now fail the run |
| Ratio tolerance (0.0001, absolute) is loose for small ratios such as alpha | Kept, because the assignment requires the Assignment 6 tolerance; the summary now prints the largest relative difference per measure as well |
| **Some checks can't fail on this data:** UHNW has 0 suspect rows on 2024-12-01, no clients joined or left in 2024, and no client changed advisor | Not a code bug, but it means the real data does not challenge those parts of the DAX: a Power BI alpha that forgot the suspect filter would still match on the UHNW Page 2 row. The pandas logic for these cases is proven by the self-test (departed client, suspect row, blank alpha, region from the fact row). I chose UHNW for Page 2 as the drill-through example; Retail (148 suspect rows at the last date) would have tested the suspect filter |
| pandas follows the same business rules as the DAX | Expected, since both implement the assignment's definitions; the independence is in the data path (pandas never reads Power BI values) |

## AI use

- **Claude Desktop** drafted both scripts, the five chart prototypes, the `Growth Title` measure (used unchanged after testing every year), the design critique and the first draft of the executive summary. It also helped draft the wireframes.
- **Claude Code** reviewed both scripts before I committed them.
- I built both report pages in Power BI myself, ran every script, chose which critique suggestions to accept, and checked every number in the summary against `kpi_reconciliation.csv`.
