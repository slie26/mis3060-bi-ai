# HW8 — Wildcat Capital Insights: My Power BI Report as a Multi-Page Streamlit App

MIS3060 Business Intelligence with AI · Sarah Lie

**Live app (public): https://wildcat-insights-slie26.streamlit.app/**
*(Community Cloud apps sleep when unused; if you see "This app has gone to sleep", click the button to wake it. It loads in about 30 seconds.)*

The managing director asked for *"one app where we can see how the firm, each advisor and each client is doing — and trust the numbers."* This app rebuilds my Assignment 7 Power BI report ("Where did 2024 growth come from?") in Streamlit, using the same Assignment 6 KPI definitions. It extends the report with advisor and client drill-downs, and every KPI comes from one tested Python module.

## Pages

| Page | Who opens it | The question it answers | Assignment 7 page it replaces or extends |
|---|---|---|---|
| **Growth Overview** | Managing director | Where did this year's AUM growth come from: new money (net flows) or markets? | **Replaces Page 1 "Growth Drivers"**: same 4 KPI tiles, firm-total split (now a waterfall), split by tier and by region, and the Market Change caveat. Adds an AUM trend for all years |
| **Advisor Explorer** | Managing director, advisors | How does each advisor's book and pricing compare with the firm? | **Extends Page 2 "Segment Detail"**: its KPI tiles (Ending AUM, clients, avg AUM per client, fee yield, AUM-weighted alpha with signal), AUM line and top-10 client table now work for any advisor. Adds a scorecard for all 25 advisors with gap vs. firm and a pricing flag |
| **Client Explorer** | Advisors | How is each client doing against its benchmark? | **New** (extends Page 2's top-10 table to every client): risk / AUM / suspect-return filters, CSV download, and one client's return vs. benchmark |
| **About** | Anyone | Where do the numbers come from and how are they calculated? | **New**: KPI definitions, data limitations, and the AI-assisted, audited summary with its audit table |

**Shared sidebar filters** (Year, Client tier, Region) are stored in `st.session_state` with `key=`, so they persist across pages. Every page shows a caption with the active filters. Filter combinations with no data show `st.warning` and `st.stop()`. The full design map (every Power BI visual → Streamlit element, plus what I added and changed) is in `spec.md`.

## Folder structure

```
hw08/
├── streamlit_app.py        # entry point: page config, cached load, shared sidebar, st.navigation
├── app_pages/              # growth_overview.py, advisor_explorer.py, client_explorer.py, about.py
├── wildcat/
│   ├── data.py             # load_tables(), build_monthly() (4,500 rows), client_snapshots() — pandas only
│   └── metrics.py          # KPI functions + money() — no Streamlit code
├── tests/test_metrics.py   # 10 pytest tests
├── conftest.py             # empty: lets pytest find the wildcat/ folder
├── data/wildcat/*.csv      # the 6 Wildcat Capital Clean CSVs
├── design/                 # powerbi_page1.png, powerbi_page2.png (Assignment 7), side_by_side.png
├── screenshots/            # one screenshot per app page, 2024 default filters
├── ice13_start/            # my ICE 13 starting files (wildcat_data.py, check_data.py), kept for reference
├── .streamlit/config.toml  # theme (a copy is also at the repo root for Community Cloud)
├── requirements.txt        # streamlit>=1.50, pandas>=2.0, plotly>=5.20
├── .gitignore              # .venv/ and __pycache__/
├── spec.md                 # Part A: app spec from the Power BI report
└── claude/                 # ai_use_log.md, claude_code_review.md, and every prompt + reply (prompt1–8)
```

## How to run locally and test

From the repo root (`C:\MIS3060\mis3060-bi-ai`), in PowerShell:

```powershell
.venv\Scripts\activate
cd hw08
pip install -r requirements.txt pytest
python -m pytest -q
python -m streamlit run streamlit_app.py
```

The app opens at http://localhost:8501. All file paths are relative to the code (`Path(__file__)` in `data.py`, relative `st.Page` paths), so the same code runs locally and on Community Cloud.

### Test output (all pass)

```
(.venv) PS C:\MIS3060\mis3060-bi-ai\hw08> python -m pytest -q
..........                                                               [100%]
10 passed
```

| Test | What it proves |
|---|---|
| `test_firm_2024_kpis` | 2024 Ending AUM, Total Fees, Net Flows and Effective Fee Rate match Assignment 6 / ICE 13 Checkpoint 2b |
| `test_growth_split_2024` | Market Change, Organic Growth, Ending AUM LY and AUM YoY % match Assignment 6 |
| `test_segment_uhnw_2024` | UHNW (a client tier): AUM, clients, fee yield, alpha and signal match the Power BI drill-through page |
| `test_segment_region_northeast_2024` | Northeast (a region): AUM and net flows match |
| `test_trap_ending_aum_is_not_sum_of_months` | **Trap:** Ending AUM ($12.73B) is not the sum of the 12 monthly balances ($135.46B) |
| `test_first_year_has_no_prior_year` | **First year:** 2020 returns NaN (no prior year) for LY, YoY, Market Change and Organic Growth, not 0 |
| `test_money_format` | `money()` shows `-$1.2M` (sign first), `n/a` for NaN, `$12.73B` |
| `test_alpha_excludes_suspect_returns` | Weighted alpha equals a recomputation from raw snapshots with suspect rows removed, and differs when they are included |
| `test_firm_alpha_2024` | Firm alpha 1.45%, "In line" (a number in the About summary) |
| `test_advisor_pricing_flags_2024` | Exactly 6 of 25 advisors price more than 3 bps from the firm rate (a number in the About summary) |

Tolerances: 0.01 for dollars, 0.0001 for rates (as in Assignment 6).

## App check: on-screen numbers vs. Assignment 6 and the Assignment 7 Power BI report

Same filters in all three: **2024, all tiers, all regions** (Power BI: Year = 2024, Account type = All), except the last row, which uses the UHNW tier (Power BI: drill-through on UHNW).

| Number | Streamlit app (on screen) | Assignment 6 verified value | Assignment 7 Power BI report | Match |
|---|---|---|---|---|
| Ending AUM (Growth Overview card) | $12.73B, +19.58% YoY | $12,729,572,078.86; AUM YoY % 0.19583 | $12.73bn, 19.58% (Page 1 tile) | ✅ |
| Net Flows (Growth Overview card) | $77.5M | $77,513,055.26 | $77.51M (Page 1 tile) | ✅ |
| Market Change (Growth Overview card) | $2.01B | $2,007,087,286.60 | $2.01bn (Page 1 tile) | ✅ |
| UHNW Ending AUM (Growth Overview card with Client tier = UHNW) | $9.65B | $9,647,598,426.64 | $9,647,598,426.64 (Page 2 tile after drilling through on UHNW) | ✅ |

The only differences are display rounding: `money()` shows one decimal for millions ($77.5M), while Power BI showed $77.51M. The full-precision values are asserted in `tests/test_metrics.py`. Screenshots: `screenshots/`; Power BI vs. Streamlit: `design/side_by_side.png`.

## Deployment

- Streamlit Community Cloud, main file `hw08/streamlit_app.py`, **public** ("Make this app public" is on). Tested in an incognito window: it loads without signing in, and all 4 pages work.
- Community Cloud reads `.streamlit/config.toml` only from the repo root, so `hw08/.streamlit/config.toml` is copied to `mis3060-bi-ai/.streamlit/config.toml`.
- `requirements.txt` lists every package the app imports (streamlit, pandas, plotly) with minimum versions; pytest is only for local testing.
- The CSVs are committed (the largest is 17 MB). The repo's root `.gitignore` blocks `*.csv`, so I added `!hw08/**/*.csv`; `hw08/.gitignore` keeps `.venv/` and `__pycache__/` out.

## What Claude Code flagged and what I did

I ran Claude Code on the whole `hw08/` folder (balances vs. flows, caching, empty states, deployment readiness). It ran all four pages for every year and filter combination (360 runs, 0 errors) and found no high-severity problems. Full review and fix log: `claude/claude_code_review.md`.

| # | Finding | Decision | Reason / what I did |
|---|---|---|---|
| 1 | The theme would be ignored on Community Cloud (config.toml not at the repo root) | **Fix** | Copied it to the repo root |
| 2 | Client Explorer caption: `$` signs rendered as math | **Fix** | Escaped the `$` signs, as on the About page |
| 3 | The waterfall cut off its first bar when AUM fell (e.g. 2022, Retail only) | **Fix** | The y-axis maximum now uses the tallest point of the waterfall; it still starts at $0 |
| 4 | `_last_month` means "last month that has AUM", not the last calendar month | **Won't fix** | Matches the Power BI `LASTNONBLANK` Ending AUM from Assignment 6, and I checked that no advisor, tier, region or advisor × tier ever loses all AUM before December, so it never changes a number |
| low | Unused `import math`; trend title always "grew"; "Every region grew…" would be wrong if a region shrank; up arrow on the alpha label | **Fix** | Removed the import; titles now say grew/fell and use neutral wording when needed; `delta_arrow="off"` |
| low | `fee_yield_bps` sums monthly AUM | **Won't fix** | That is the Assignment 6 Fee Yield definition (fees × 12 × 10,000 ÷ sum of monthly AUM), documented on the About page |
| low | Pin exact package versions | **Won't fix** | HW8 asks for minimum versions (`>=`) |
| low | Repeated small helpers; `ice13_start/` kept | **Won't fix** | Small duplication; `ice13_start/` documents the ICE 13 starting point |

After the fixes: `python -m pytest -q` → 10 passed.

## Changes from Power BI (and why)

- **KPI tiles → `st.metric`.** In Power BI they were single-row tables because cards did not render on the Apporto virtual desktop.
- **Slicers → sidebar.** Year, Client tier and Region (the HW8 shared filters) replace Year and Account type.
- **Drill-through → filters and drill-downs.** Page 2's right-click drill-through by tier becomes the sidebar Client tier filter plus the advisor and client drill-downs, which are always visible.
- **Firm-total stacked bar → waterfall** (Ending AUM LY → + Net Flows → + Market Change → Ending AUM), drawn with floating `go.Bar` bars so Net Flows can be blue and Market Change grey, matching the tier and region charts.
- **Advisor flag threshold.** Claude's first rule (more than 5 bps below the firm) never flagged anyone in any year (the lowest gap is −3.4 bps), so I changed it to ±3 bps, which flags 6 of 25 advisors in 2024.

## Known limitations

- **Synthetic data.** Wildcat Capital is a fictional firm.
- **Market Change is a residual**: (Ending AUM − Ending AUM LY) − Net Flows, so it includes investment performance plus fees and other cash effects. It is not a pure market return. In years when clients join or leave (not 2024), it also absorbs their balances.
- **Suspect returns** (`is_return_suspect = 1`) are excluded from alpha everywhere. On the Client Explorer, "Exclude suspect returns" (on by default) removes those clients from the list, which is why the 2024 list shows 2,177 of 2,325 clients.
- **"December" AUM is the snapshot dated the 1st of the month**, while net flows cover the whole calendar year.
- **2020 has no prior year**, so Market Change, Organic Growth and YoY show "n/a" and the growth charts start in 2021.
- **Region comes from the advisor on each fact row** (as in Assignment 7).
- **The fee-rate flag compares advisors with different client mixes.** Advisors with more UHNW clients naturally charge lower rates, so a flag means "worth a look", not "mispriced".
- Community Cloud apps sleep after inactivity and take about 30 seconds to wake.

## AI use

- **Claude Desktop** drafted `spec.md`, `data.py`, `metrics.py`, the tests, all four pages (Growth Overview from a screenshot of my Power BI page) and the first draft of the About summary.
- **Claude Code** reviewed the whole `hw08/` folder and made the fixes I accepted.
- I ran every step, checked each number against Assignment 6 / ICE 13 / Power BI, chose which suggestions to accept, edited the summary, and deployed the app.
- Details, including the errors Claude made that I caught: `claude/ai_use_log.md`. Every prompt and reply: `claude/prompt1_spec.md` … `claude/prompt8_summary.md`.
