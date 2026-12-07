Who I am: I'm new to Python and Streamlit. My hw08 folder is shared with you. wildcat/data.py and wildcat/metrics.py already work and are tested (8 tests pass); do NOT change them. Attached is Page 1 "Growth Drivers" of my Assignment 7 Power BI report. Read hw08/spec.md first.

Goal: Build the app shell and the Growth Overview page, rebuilding the attached Power BI page. Copy the layout, not the numbers: every number must come from wildcat/metrics.py.

1. hw08/streamlit_app.py (entry point):
   - st.set_page_config(page_title="Wildcat Capital Insights", layout="wide").
   - A function decorated with @st.cache_data that calls load_tables(), build_monthly() and client_snapshots() once and returns (monthly, clients). Store both in st.session_state so pages never re-read the CSVs.
   - Shared sidebar filters on every page, stored with key= : Year (st.selectbox, key "year", default = latest year), Client tier (st.multiselect, key "tiers", default all), Region (st.multiselect, key "regions", default all). Set the defaults with st.session_state.setdefault(...) BEFORE creating the widgets, so they persist when I switch pages.
   - Apply the tier and region filters in ONE place and store the result in st.session_state (all years, needed for growth_split and the trend), plus a caption string like "Filters: 2024 · Tiers: all · Regions: all".
   - st.navigation with st.Page for 4 files in app_pages/: growth_overview.py ("Growth Overview"), advisor_explorer.py, client_explorer.py, about.py. For now the last three only show st.title and "Coming next".
2. hw08/app_pages/growth_overview.py:
   - Title, then st.caption with the active filters.
   - Empty state: if the filtered data is empty (e.g. no tier or no region selected), st.warning("...") and st.stop(). Also, if the year is 2020 (no prior year), show the cards that exist and an st.info saying the growth split starts in 2021, then st.stop() before the charts.
   - 4 st.metric cards in st.columns: Ending AUM (delta = AUM YoY %), Net Flows, Market Change, Organic Growth Rate (as %). Use money() for dollars.
   - A go.Waterfall: Ending AUM LY -> + Net Flows -> + Market Change -> Ending AUM, y-axis starting at $0. Insight title computed from the data, e.g. "Markets drove 96% of 2024 growth; new money added only $78M".
   - The same split by client tier AND by region: horizontal stacked bars (Net Flows in the accent blue #118DFF, Market Change in grey #C8C8C8), sorted with the largest total on top, x-axis from 0, insight titles computed from the data (e.g. "UHNW drove 75% of growth, almost all from markets"). Use growth_split() per tier / per region.
   - An AUM trend: line chart of Ending AUM by month for all years (summed across rows within each month only), y-axis from $0, insight title.
   - st.caption with the Market Change caveat: "Market Change = (Ending AUM − Ending AUM LY) − Net Flows: investment performance plus fees and other cash effects, not a pure market return."
   - Week 11: insight titles, one accent color, $B/$M and % formats. Use width="stretch" (NOT use_container_width).
3. hw08/.streamlit/config.toml: a light theme with primaryColor "#118DFF".
4. hw08/requirements.txt: streamlit>=1.50, pandas>=2.0, plotly>=5.20.

How to work with me: Create the files, explain each part in plain English, tell me the exact command to run from the hw08 folder and what numbers I should see for 2024 (they must match my Power BI page). Do not run it for me. Stop there.

I'll read your spec and the existing wildcat code first, then build the app files.

Your spec's 2024 numbers reproduce exactly from metrics.py. Now I'll write the files and check them in a scratch copy here (not on your computer).

Now a smoke test in a scratch copy here (2024, 2020, and empty filters):

All years work, and the filters stay set when you switch pages. Copying the files into your hw08 folder (they're all new files, so nothing of yours gets overwritten):

I've added the app shell, the Growth Overview page, three placeholder pages, the theme and requirements.txt to your hw08 folder. `wildcat/data.py`, `wildcat/metrics.py` and your tests are unchanged.

I ran a quick automated test on a copy of your project in my own workspace, not on your computer. 2024 matches your Power BI page. 2020 shows the info message. Clearing all tiers shows the warning. Your filters stay set when you switch pages.

## What each part does

**`streamlit_app.py` (the entry point).** Streamlit runs this file every time you click anything. It does four things, top to bottom:
1. **Loads the data once.** `load_data()` reads the CSVs and builds the two tables. Because it has `@st.cache_data`, Streamlit remembers the result, so later clicks don't read the files again. Both tables go into `st.session_state` as `"monthly"` and `"clients"`.
2. **Draws the sidebar filters.** `setdefault` puts the starting values in place: the latest year, all tiers and all regions. It only does this the first time. After that, your choices stay in memory, which is why they survive a page switch. Each widget uses `key=` to read and write that saved value.
3. **Filters in one place.** It keeps only the rows for the chosen tiers and regions, but keeps all years, and saves the result as `st.session_state["filtered"]`. It keeps all years because Market Change needs last year's AUM and the trend line shows every year. It also builds the caption, e.g. "Filters: 2024 · Tiers: all · Regions: all".
4. **Runs the chosen page.** `st.navigation` lists the 4 pages and runs whichever one you clicked.

**`app_pages/growth_overview.py`** goes top to bottom:
- **Title and caption,** then the **empty check:** if no rows are left, it shows a warning and stops.
- **4 metric cards.** The numbers come from `growth_split()` and are formatted with `money()`.
- **The 2020 check.** 2020 has no prior year, so the cards that make sense still show, then an info message appears and the page stops before the charts.
- **The waterfall** builds up last year's AUM, plus Net Flows, plus Market Change, to this year's AUM, with the y-axis starting at $0. Rising steps are the accent blue and the two AUM totals are grey.
- **The tier and region bars.** `split_by()` calls `growth_split()` once per tier or region. `split_bar()` draws Net Flows in blue and Market Change in grey, largest total on top, with the total written at the end of each bar.
- **The trend line** adds up AUM *within* each month only, starts the y-axis at $0, and shades the selected year.
- **Insight titles** are built from the numbers, so they change with the filters. They also cover odd cases, like a year when AUM fell or markets were negative.
- **The Market Change caveat** is the caption at the bottom.

**The other files:** `.streamlit/config.toml` sets the light theme with blue `#118DFF`. `requirements.txt` lists the 3 packages. The three placeholder pages each show a title and "Coming next".

## Commands to run from the hw08 folder

```
pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

The app opens in your browser at http://localhost:8501.

## What you should see for 2024 (all tiers, all regions)

| Item | App shows | Your Power BI page |
|---|---|---|
| Ending AUM | **$12.73B**, delta **+19.58% YoY** | $12.73bn, 19.58% |
| Net Flows | **$77.5M** | $77.51M |
| Market Change | **$2.01B** | $2.01bn |
| Organic Growth Rate | **0.73%** | 0.73% |
| Waterfall | $10.64B → +$77.5M → +$2.01B → $12.73B | — |
| Waterfall title | "Markets drove 96% of 2024 growth; new money added only $77.5M" | same (PBI rounds to $78M) |
| Tier title | "UHNW drove 76% of growth, almost all from markets" | "three-quarters" |
| Tier totals | UHNW $1.58B (markets $1.57B), HNW $418.4M, Retail $85.7M | $1.58bn, $0.42bn, $0.09bn |
| Region title | "Every region grew mostly from markets; Northeast led with $735.3M" | $735M |
| Region totals | Northeast $735.3M, Mid-Atlantic $621.0M, Southeast $496.0M, West $171.8M, Midwest $60.5M | $0.74bn, $0.62bn, $0.50bn, $0.17bn, $0.06bn |
| Trend title | "AUM grew from $6.27B in Jan 2020 to $12.73B in Dec 2024 (+103%)" | (new chart) |

The only differences from Power BI are rounding: `money()` shows millions with one decimal, so the app says $77.5M where Power BI says $78M.

Follow-up fix:
Two small fixes in app_pages/growth_overview.py only (change nothing else):

1. Color consistency: in the tier and region charts, blue (#118DFF) means Net Flows and grey (#C8C8C8) means Market Change. In the waterfall, the Market Change bar is blue, which contradicts that. Make the waterfall follow the same rule: "+ Net Flows" in blue, "+ Market Change" in grey (a negative Market Change can stay dark grey), the two total bars in a lighter grey. Keep it a waterfall that starts at $0.
2. In the tier and region bars, labels inside very small segments are squashed or rotated (Retail, Midwest). Hide labels that don't fit (e.g. uniformtext minsize with mode "hide"), and never rotate them. Keep the total labels at the end of each bar.

Tell me what you changed in 2-3 lines.

I've made both fixes in `app_pages/growth_overview.py` only. A quick test on a copy in my workspace showed the right colors for every year: Market Change turns dark grey only in 2022, when it was negative.

1. **Waterfall colors:** "+ Net Flows" is now blue, "+ Market Change" grey (dark grey if negative), and both totals a lighter grey (`#E3E3E3`). `go.Waterfall` gives every step that goes up the same color, so I rebuilt the chart with floating `go.Bar` bars plus thin connector lines. It still starts at $0.
2. **Small labels:** labels inside the tier and region bars are hidden when they don't fit (`uniformtext` minimum size 10, mode `"hide"`) and are never rotated (`textangle=0`). The total labels at the end of each bar don't change.

To see it, refresh the browser tab if the app is still running, or start it again with `python -m streamlit run streamlit_app.py`.