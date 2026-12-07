Who I am: I'm a business student, new to Python. My hw08 folder is shared with you. Attached are screenshots of the two pages of my Assignment 7 Power BI report (Page 1 "Growth Drivers", Page 2 "Segment Detail", a drill-through by client tier).

Goal: Write hw08/spec.md, the plan for a multi-page Streamlit app that rebuilds this report for Wildcat Capital's managing director and advisors ("one app where we can see how the firm, each advisor and each client is doing, and trust the numbers"). Do not write any Python yet.

The app will have 4 pages: Growth Overview (rebuilds Power BI Page 1), Advisor Explorer (new), Client Explorer (new, extends the top-10 client table on Page 2), and About.

spec.md must have exactly these 4 sections:
1. Users and questions: for each page, who opens it and the ONE question it answers.
2. Design from Power BI: one table per Power BI page listing every visual you see in the screenshot -> the Streamlit element I will use (card -> st.metric, slicer -> sidebar widget, chart -> Plotly, table -> st.dataframe, report page -> app page). Then mark what I ADD beyond Power BI (advisor and client drill-downs, CSV download, pytest tests) and what I CHANGE and why. Changes I know of: (a) in Power BI the KPI tiles were single-row tables because cards did not render on the Apporto virtual desktop; in Streamlit they become st.metric; (b) the Power BI slicers were Year and Account type; the app's sidebar uses Year, Client tier and Region instead; (c) the Page 2 drill-through by tier becomes the sidebar Client tier filter plus the advisor drill-down; (d) the firm-total stacked bar becomes a go.Waterfall.
3. Data plan: which table each page uses and at what grain. build_monthly() = one row per month x client tier x advisor (4,500 rows). client_snapshots() = one row per client per month, with client name, tier, risk profile, advisor, region and benchmark name. Say which measures are balances (Ending AUM, clients, AUM-weighted alpha: last month only, never summed across months) and which are flows (fees, net flows: summed). Rates (fee rate, fee yield, organic growth) are recomputed from sums, never averaged.
4. Shared state: sidebar filters for all pages, stored with key= in st.session_state: Year (key "year", default 2024), Client tier (key "tiers", default all), Region (key "regions", default all). Page-specific filters: the advisor selectbox (Advisor Explorer); risk profile, AUM range, exclude suspect returns and the client selectbox (Client Explorer).

How to work with me: Read the screenshots carefully and list the visuals exactly as they appear. Create the file, keep it short and in plain English, then tell me what you wrote. Stop there.

1. Users and questions: a small table with one row per page.

Growth Overview: for the managing director. It answers: "Did this year's growth come from new money or from markets?"
Advisor Explorer: for the MD and advisors. It answers: "How is one advisor's book doing compared with the rest of the firm?"
Client Explorer: for advisors. It answers: "How is each of my clients doing, and which ones need a look?"
About: for anyone. It answers: "Where do these numbers come from, and how are they calculated?"

2. Design from Power BI: two tables listing every visual exactly as it appears in your screenshots.

Page 1: 2 slicers, 4 KPI tiles (Ending AUM and AUM YoY % share one tile), 3 stacked bars (firm total, by tier, by region) and the "About Market Change" footnote.
Page 2: the back button, the "Showing" tile, 5 KPI tiles (AUM-Weighted Alpha shares a tile with Alpha Signal "In line"), the month-end AUM line, the top-10 client table and the client_tier drill-through filter.
Each visual is mapped to its Streamlit element. Then come your ADD list (advisor and client drill-downs, CSV download, pytest tests) and your four CHANGES (a) to (d), each with a one-line reason.

3. Data plan: which table and grain each page uses. It also sets the rules:

Balances (Ending AUM, clients, AUM-weighted alpha) use the last month only.
Flows (fees, net flows, market change) are summed.
Rates are recomputed from the sums, never averaged.

4. Shared state: the year, tiers and regions sidebar filters with their defaults, plus each page's own filters.

I made a few choices myself, so check them:

Region: build_monthly() has no region column in the grain you gave me. The by-region chart needs region from somewhere, probably from each advisor's region.
Suspect returns: the "exclude suspect returns" filter needs a flag column, and none is in your client_snapshots() column list.
Market Change is listed as a flow (summed over the months).
Waterfall: the bars run Starting AUM → + Net Flows → + Market Change → Ending AUM.
Widgets: Client tier and Region are multiselects; AUM range is a slider.

Good start. Please fix these in spec.md (keep everything else):

1. Growth Overview: add an AUM trend line chart (Ending AUM by month, y-axis from $0). Map the Power BI Page 2 line chart to it as well.
2. Advisor Explorer: add (a) a scorecard table for ALL advisors with Ending AUM, clients, effective fee rate (bps), gap vs. firm fee rate (bps) and a flag, formatted with st.column_config; (b) a selectbox drill into one advisor showing KPI cards, an AUM trend and a TOP 10 CLIENTS table. Map the Power BI "Top 10 clients by Ending AUM" table to that top-10 table.
3. Client Explorer: the detail view for one client shows the client's return vs. its benchmark return by month. The client list gets a CSV download button.
4. Market Change is NOT a flow that is summed over months. It is computed once for the year: Market Change = (Ending AUM - Ending AUM LY) - Net Flows. Put it in its own "derived" line in the data plan.
5. Data plan columns:
   - build_monthly(): month, year, client_tier, advisor_id, advisor, region (from the advisor on each fact row, via dim_advisor), ending_aum, clients, fees, fee_basis, net_flows, alpha_num (sum of aum x active_alpha_ytd) and alpha_den (sum of aum), both counting only rows with is_return_suspect = 0.
   - client_snapshots(): one row per client per month with client_id, client name, client_tier, risk_profile, advisor, region, benchmark name, aum, return_ytd, benchmark_return_ytd, active_alpha_ytd, is_return_suspect.
6. Add a short line under the Advisor Explorer saying the gap-vs-firm flag threshold, e.g. "flag if the advisor's fee rate is more than 5 bps below the firm's".

Update the file, then tell me in 3 lines what changed.

ERROR CLAUDE MADE: the fee rate formula in spec.md was "fees ÷ fee_basis x 10,000", missing the x 12 that annualizes monthly fees. That gives about 3.8 bps instead of the correct 45.5 bps (ICE 13 Checkpoint 2b). I fixed it by hand.