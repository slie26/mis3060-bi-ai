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
ERROR CLAUDE MADE: the fee rate formula in spec.md was "fees ÷ fee_basis x 10,000", missing the x 12 that annualizes monthly fees. That gives about 3.8 bps instead of the correct 45.5 bps (ICE 13 Checkpoint 2b). I fixed it by hand.