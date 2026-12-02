# Part E — Design critique with Claude

**What I gave Claude Desktop:** screenshots of both pages (`dashboard/page1.png`, `dashboard/page2.png` before changes), the audience (Wildcat Capital's managing director), the business question ("Where did 2024 growth come from — markets or new money — and which client segments and regions drove it?"), and a request to critique against the Week 11 checklist and name the top three changes.

**Claude's full response:** `claude/claude_critique_response.md` (33 numbered suggestions plus a top three).

**Claude's top three:** (1) put the answer first on Page 1, (2) make Page 2 follow Page 1's story, (3) make every claim in the tier and region titles visible in the chart.

---

## Decision log

| # | Claude's suggestion (page / visual) | Decision | Reason |
|---|---|---|---|
| 1, 22 | KPI tiles: show $12.73B, $78M, $2.01B instead of values to the cent | **Accept** | Cents mean nothing on a $12B figure, and the reader should see size at a glance. Set display units on each tile (Billions / Millions, 2 decimals). The full-precision values are still in `reports/kpi_reconciliation.csv` |
| 2, 6 | Page 1: add a "96% markets / 4% new money" headline and replace the firm bar with a waterfall | **Reject** | The waterfall was prototype Option 1, which I rejected in the design plan because it needs a cut-off y-axis. The answer is already first: the dynamic `Growth Title` on the firm bar states "Markets drove 96% of 2024 growth; new money added only $78M" and updates with the year slicer |
| 3 | Ending AUM tile: split AUM YoY % into its own card | **Reject** | The assignment requires Ending AUM "with AUM YoY % as its comparison", so keeping them together is the requirement. The column header labels it clearly |
| 9 | Tier chart: show each tier's organic growth rate so "Retail is where new money matters" is visible | **Adapt** | Instead of adding a visual, I shortened the title so it no longer makes the Retail claim (see #11). Organic Growth Rate is already in each bar's tooltip |
| 10, 13 | Tier and region charts: label totals; the region title says Northeast grew $735M but the bar label shows $0.70bn (market change only) | **Accept** | A real mismatch between title and chart. Turned on **total labels**, so Northeast now shows $0.74bn at the end of its bar, matching the title |
| 11 | Tier chart: shorten the two-line title | **Accept** | New title: "UHNW drove three-quarters of growth, almost all from markets" |
| 12, 20 | Tier and region charts: replace auto subtitles that list unplotted measures; add a hint that drill-through exists | **Accept** | Removed the auto subtitles on the firm and region charts. On the tier chart the subtitle now says "Right-click a tier → Drill through for segment detail" |
| 16 | All three charts: the same legend repeats three times | **Adapt** | Kept the legend on the firm-total chart only (the first chart the eye reaches), removed it from tier and region |
| 18 | Caveat text is the largest text on the page and competes with the charts | **Accept** | Reduced the font size; it stays visible on the page as the assignment requires |
| 19 | Slicers show raw field names | **Accept** | Renamed "year" to "Year" (and the account-type slicer to "Account type") for this visual |
| 21, 26 | Page 2: add Net Flows / Market Change / Organic Growth for the tier, and use monthly stacked columns instead of a line | **Reject** | The assignment specifies Page 2's cards (Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield, AUM-Weighted Alpha with Alpha Signal) and "an AUM trend". The tier's flows-vs-market split is already on Page 1, one click away via the back button |
| 27 | Page 2 line chart: the y-axis starts at $8.0B | **Reject** | Claude itself notes this is allowed for a line chart; the question is the shape of the trend (flat through May, then rising), not bar lengths. The Week 11 zero-baseline rule applies to bars, which all start at zero |
| 29 | Page 2 table: light-green YoY text is a second accent and red/green is a colour-blind problem | **Reject** | No client in any top 10 has negative growth, so red never appears; green only marks positive growth. I would revisit this if a negative value appeared |
| 30 | Page 2 table: light-blue data bars clash with Net Flows' blue on Page 1 | **Accept** | Changed the data bars to grey, so blue means only "net flows" across the report |

---

## A claim Claude made that was wrong

**Claude said the starting AUM was "about $10.65B"** (suggestions 2 and 6, including the waterfall it proposed: "Beginning $10.65B → … → Ending $12.73B").

The real Ending AUM LY for 2024 is **$10,644,971,737.00** (the `Ending AUM LY` row at slice `2024 firm` in `reports/kpi_reconciliation.csv`, matched by pandas), which rounds to **$10.64B**, not $10.65B. Claude rounded 10.6449… up instead of down. Small, but it would have put a wrong number on the very waterfall it recommended. It is a reminder to check every number Claude reads off a screenshot against the reconciled values.

(Claude's other figures checked out: $77.5M + $2,007M = $2.08B of growth, 96% from markets, UHNW about 75% of growth, and UHNW flat through May at about $8.06B before rising 19.7% to $9.65B.)

---

## Before and after (accepted changes on Page 1)

**Before:** full-precision numbers in the KPI tiles, a two-line tier title, auto subtitles listing unplotted measures, three repeated legends, a region title ($735M) that didn't match its bar label ($0.70bn), and a large caveat.

![Before](before.png)

**After:** $12.73bn / $77.51M / $2.01bn in the tiles, total labels on the tier and region bars (Northeast $0.74bn now matches its title), a one-line tier title with a drill-through hint, one legend, renamed slicer, and a smaller caveat.

![After](after.png)
