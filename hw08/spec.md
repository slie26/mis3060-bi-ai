# Wildcat Capital Streamlit App: Spec

Goal: one app where the managing director and advisors can see how the firm, each advisor and each client is doing, and trust the numbers.
It rebuilds the Assignment 7 Power BI report (Page 1 "Growth Drivers", Page 2 "Segment Detail") as a 4-page Streamlit app.

## 1. Users and questions

| App page | Who opens it | The ONE question it answers |
|---|---|---|
| Growth Overview | Managing director | Where did this year's AUM growth come from: new money (net flows) or markets? |
| Advisor Explorer | Managing director, advisors | How does each advisor's book and pricing compare with the firm? |
| Client Explorer | Advisors | How is each of my clients doing against its benchmark? |
| About | Anyone, first visit or when a number looks odd | Where do these numbers come from, and how are they calculated? |

## 2. Design from Power BI

### Power BI Page 1 "Growth Drivers" -> app page "Growth Overview"

| Power BI visual (as in screenshot) | Streamlit element |
|---|---|
| Report page "Growth Drivers" | App page `Growth Overview` |
| Slicer: Account type (All) | Removed, see change (b) |
| Slicer: Year (2024) | Sidebar `st.selectbox`, key `"year"` |
| KPI tile: Ending AUM $12.73bn + AUM YoY % 19.58% | `st.metric` (Ending AUM, with YoY % as the delta) |
| KPI tile: Net Flows $77.51M | `st.metric` |
| KPI tile: Market Change $2.01bn | `st.metric` |
| KPI tile: Organic Growth Rate 0.73% | `st.metric` |
| Stacked bar (firm total): "Markets drove 96% of 2024 growth; new money added only $78M" (Net Flows + Market Change) | Plotly `go.Waterfall`, see change (d) |
| Stacked bar by client tier: "UHNW drove three-quarters of growth, almost all from markets" (subtitle: right-click a tier to drill through) | Plotly stacked horizontal bar (Net Flows + Market Change per tier) |
| Stacked bar by region: "Every region grew mostly from markets; Northeast led with $735M" | Plotly stacked horizontal bar (Net Flows + Market Change per region) |
| Text box: "About Market Change" footnote | `st.caption` under the charts |

### Power BI Page 2 "Segment Detail" (drill-through) -> parts of "Growth Overview" and "Advisor Explorer"

| Power BI visual (as in screenshot) | Streamlit element |
|---|---|
| Report page "Segment Detail" (drill-through on client_tier) | No separate page: sidebar Client tier filter + Advisor Explorer drill-down, see change (c) |
| Back button | Not needed (sidebar page navigation) |
| "Showing" tile: UHNW clients — 2024 | `st.caption` listing the active filters |
| KPI tile: Ending AUM $9,647,598,426.64 | `st.metric` (Advisor Explorer drill-down) |
| KPI tile: Ending Clients 244 | `st.metric` (Advisor Explorer drill-down) |
| KPI tile: Avg AUM per Client $39,539,337.81 | `st.metric` (Advisor Explorer drill-down) |
| KPI tile: Fee Yield (bps) 36.14 | `st.metric` (Advisor Explorer drill-down) |
| KPI tile: AUM-Weighted Alpha 1.41% + Alpha Signal "In line" | `st.metric` with the signal text as delta/help (Advisor Explorer drill-down) |
| Line chart: "Month-end AUM for this segment" (Ending AUM by month) | Plotly line chart: the Growth Overview AUM trend (y-axis from $0); the same chart is reused for one advisor in the Advisor Explorer drill-down |
| Table: "Top 10 clients by Ending AUM" (client_id, Ending AUM with data bars, AUM YoY %, Total row) | `st.dataframe`: the Top 10 clients table in the Advisor Explorer drill-down |
| Drill-through filter: client_tier is UHNW | Sidebar Client tier filter, key `"tiers"` |

### What I ADD beyond Power BI
- **AUM trend on Growth Overview**: Plotly line chart of Ending AUM by month, y-axis starting at $0 so growth is not exaggerated.
- **Advisor Explorer page**:
  - (a) **Scorecard for ALL advisors**: `st.dataframe` with Ending AUM, clients, effective fee rate (bps), gap vs. firm fee rate (bps) and a flag. Formatted with `st.column_config` (money, bps, flag icon).
  - (b) **Drill into one advisor**: advisor `st.selectbox` -> KPI cards (`st.metric`), AUM trend (Plotly line) and a Top 10 clients table (`st.dataframe`).
  - Flag rule (shown as a caption under the scorecard): flag if the advisor's fee rate is more than 3 bps away from the firm's in either direction: "▼ below firm" if gap < -3 bps, "▲ above firm" if gap > +3 bps, empty otherwise.
- **Client Explorer page**:
  - Client list for every client (`st.dataframe`), with a CSV download button (`st.download_button`).
  - Detail view for one client (client `st.selectbox`): Plotly line chart of the client's return vs. its benchmark return by month (return_ytd vs. benchmark_return_ytd, labelled with the benchmark name).
- **pytest tests**: check the numbers, e.g. Ending AUM for 2024 = $12.73bn, balances are not summed across months, Market Change = (Ending AUM - Ending AUM LY) - Net Flows, rates are recomputed from sums.

### What I CHANGE and why
- **(a) KPI tiles -> `st.metric`.** In Power BI the KPI tiles were single-row tables because cards did not render on the Apporto virtual desktop. Streamlit has no such problem, so they become real `st.metric` cards.
- **(b) Slicers.** Power BI used Year and Account type. The app's sidebar uses Year, Client tier and Region, because those are the cuts the charts and the advisors actually use.
- **(c) Drill-through -> filters.** The Page 2 drill-through by tier becomes the sidebar Client tier filter plus the advisor drill-down. Right-click drill-through is hard to discover; a sidebar filter is always visible.
- **(d) Firm-total stacked bar -> `go.Waterfall`.** A waterfall (Ending AUM LY -> + Net Flows -> + Market Change -> Ending AUM) shows how the year's growth adds up more clearly than one stacked bar.

## 3. Data plan

| App page | Table | Grain |
|---|---|---|
| Growth Overview | `build_monthly()` | One row per month x client tier x advisor (4,500 rows) |
| Advisor Explorer | `build_monthly()` for the scorecard, KPIs and AUM trend; `client_snapshots()` for the Top 10 clients table | Month x tier x advisor; client x month |
| Client Explorer | `client_snapshots()` | One row per client per month |
| About | No table (text on definitions and sources) | — |

**`build_monthly()` columns:** month, year, client_tier, advisor_id, advisor, region (from the advisor on each fact row, via dim_advisor), ending_aum, clients, fees, fee_basis, net_flows, alpha_num (sum of aum x active_alpha_ytd), alpha_den (sum of aum). alpha_num and alpha_den count only rows with is_return_suspect = 0.

**`client_snapshots()` columns:** client_id, client name, client_tier, risk_profile, advisor, region, benchmark name, aum, return_ytd, benchmark_return_ytd, active_alpha_ytd, is_return_suspect.

**Balances** (a level at a point in time): Ending AUM, number of clients, AUM-weighted alpha (= sum alpha_num ÷ sum alpha_den).
Use the **last month** of the selected year only. Never sum them across months.

**Flows** (things that happen during the year): fees, fee_basis, net flows.
**Sum** them across the months of the selected year.

**Derived** (computed once for the year from the balances and flows above, never summed over months):
- Market Change = (Ending AUM - Ending AUM LY) - Net Flows. Ending AUM LY = last month of the prior year.

**Rates** (always **recomputed from summed numbers**, never averaged):
- Effective fee rate (bps) = sum of fees x 12 x 10,000 ÷ sum of fee_basis (monthly fees annualized). Firm fee rate uses the same formula over all advisors; gap = advisor rate - firm rate.
- Fee yield (bps) = sum of fees x 12 x 10,000 ÷ sum of monthly AUM (ending_aum summed over the months of the year).
- Organic growth rate = Net Flows ÷ Ending AUM LY.
- AUM YoY % = Ending AUM ÷ Ending AUM LY - 1.

## 4. Shared state

**Sidebar filters on every page**, stored in `st.session_state` with `key=` so they stay set when the user switches pages:

| Filter | Widget | Key | Default |
|---|---|---|---|
| Year | `st.selectbox` | `"year"` | 2024 |
| Client tier | `st.multiselect` | `"tiers"` | All tiers |
| Region | `st.multiselect` | `"regions"` | All regions |

**Page-specific filters** (only on their own page):
- Advisor Explorer: advisor `st.selectbox` (drill into one advisor).
- Client Explorer: risk profile `st.multiselect`, AUM range `st.slider`, "Exclude suspect returns" `st.checkbox` (drops rows with is_return_suspect = 1), and client `st.selectbox`.
