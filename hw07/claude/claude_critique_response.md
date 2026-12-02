The report already does several things well. Page 1 uses insight titles, the bars are sorted and start at zero, and blue is used consistently for Net Flows against gray. Blue and gray also read clearly for colour-blind viewers, and the note defining Market Change is useful. Most of my suggestions are about what the eye lands on first, how numbers are formatted, and making page 2 follow on from page 1's story.

I checked your numbers against each other and they add up: $77.5M + $2,007M = $2.08B of growth, which is 19.58% on a starting AUM of about $10.65B. Markets account for 96% of that, and UHNW for about 75%. Some small values below are my estimates from the screenshots.

**Page 1 — Growth Drivers**

1. **KPI cards (all): number formatting.** $12,729,572,078.86 makes the reader count digits instead of seeing the size. Show $12.73B, $78M, $2.01B. Cents mean nothing on a $12B figure.
2. **KPI row: most important number first.** The question is "markets or new money?", but the answer (96% vs. 4%) appears only in a chart title. Open with a headline card such as "AUM +$2.08B (+19.6%): 96% markets, 4% new money." Make Ending AUM a smaller supporting card.
3. **Ending AUM card: two numbers in one card.** "AUM YoY %" sits beside the main figure and looks like a label. Split it into its own card, or put it on a second line underneath ("+19.6% vs. 2023").
4. **KPI cards: decimal places.** 19.58% and 0.73% → 19.6% and 0.7%.
5. **Organic Growth Rate card: jargon.** Add a short subtitle ("net flows ÷ starting AUM") so the managing director knows what it measures.
6. **Middle chart: chart type.** A single thin stacked bar where one segment is invisible adds nothing to its title. Replace it with a waterfall: Beginning $10.65B → +$78M net flows → +$2.01B market → Ending $12.73B. This ties back to the KPI cards and matches how people think about AUM. Alternatively, drop it and let the headline card from item 2 carry the message.
7. **Middle chart: labels.** "$0.08bn" overlaps the blue sliver and can't be read, and "$2.01bn" floats above the middle of the bar. Show "$78M", and put both labels outside the bar.
8. **Middle chart: layout.** It is narrower and indented, so it lines up with neither the KPI row nor the charts below, and the bar is a hairline inside a large box. Snap it to the grid and cut its height.
9. **Tier chart: chart type for the second claim.** "Retail is the only tier where new money matters" compares ratios, but the chart shows dollars, where Retail's flows are a few pixels wide. Add each tier's organic growth rate, or the share of its growth that came from new money. That could be a label at the end of each bar or a small 100% stacked bar beside it.
10. **Tier chart: labels.** Only the Market Change segments have labels. Net Flows are never labelled, and Retail has no labels at all. Label Net Flows and put the total at the end of each bar.
11. **Tier chart: title length.** The two-line title is slow to scan. Shorten it to "UHNW drove 75% of growth, almost all from markets" and move the Retail point to the visual from item 9.
12. **Tier and region charts: subtitles.** The automatic subtitles ("Net Flows, Market Change, Ending AUM, AUM YoY % and Organic Growth Rate by client_tier") list measures that aren't plotted and show raw field names. Replace them with something like "Net new money vs. market change, 2024."
13. **Region chart: title and label don't match.** The title says Northeast grew $735M, but the label on its bar says $0.70bn, which is Market Change only. A managing director will notice. Show totals at the end of each bar so they match the title.
14. **Region chart: missing labels.** Midwest has no label and no visible blue, and West's blue is barely visible. Label every region. Also check whether any region or tier had negative net flows: stacked bars hide negatives, so you would need a layout that shows bars going left of zero.
15. **Tier and region charts: white space.** The bars fill a small part of each card, and the region chart's axis runs to $1.5B when its largest bar is $0.74B. Thicken the bars and shrink the cards. Either keep the shared axis on purpose and note "same scale," or fit each axis to its data.
16. **All three charts: repeated legends.** The same blue/gray legend appears three times. Colour the key words in the titles instead ("**new money**" in blue, "markets" in gray) and remove the legends.
17. **All charts: readable labels.** Tick labels are small and light gray, and dark data labels sit on mid-gray bars, so contrast is low. Use at least 9–10 pt in dark gray.
18. **Footnote: hierarchy.** The definition is useful, but it is the largest text on the page, so it competes with the charts. Make it smaller and put it under the Market Change card or behind an info-icon tooltip.
19. **Slicers and page title.** The slicers show raw field names ("primary_account_type", "year"). Rename them "Account type" and "Year", and add a page title.
20. **Drill-through: nothing says it exists.** Nothing tells the managing director that the tier bars can be drilled into. Add a hint such as "Right-click a tier → Drill through for detail."

**Page 2 — Segment Detail**

21. **Whole page: doesn't follow page 1.** The managing director drills in from "UHNW grew mostly from markets" and lands on fee yield and alpha, with no Net Flows or Market Change for the tier. Add Net Flows, Market Change and Organic Growth KPIs for the segment, in the same order and format as page 1.
22. **KPI cards: number formatting.** $9.65B and $39.5M, not values to the cent.
23. **Alpha card: two numbers in one card, and an undefined signal.** "In line" doesn't say in line with what or by what threshold. Split the card and define the signal in a subtitle. Fee yield and alpha don't answer this report's question, so move them to a second row.
24. **"Showing" card and back button.** The context card is good. Extend it to every filter carried over ("UHNW · 2024 · All account types"), and check that "Keep all filters" is on so the account-type slicer actually passes through. Also label the icon-only back button "Back to Growth Drivers."
25. **Line chart: title.** It describes the chart rather than the finding. Use something like "UHNW AUM was flat through May, then climbed about 20% to $9.65B," after checking the exact figures.
26. **Line chart: chart type.** One AUM line can't show markets vs. new money. Use monthly stacked columns of Net Flows (blue) and Market Change (gray), which matches page 1.
27. **Line chart: y-axis starts at $8.0B.** That's allowed for a line chart, but it makes a roughly 19% rise look like a fivefold jump. Add start and end value labels with the % change. If you switch to columns (item 26), the axis must start at zero.
28. **Line chart: x-axis.** "2, 4, 6…12" should be month names (Jan–Dec), either every month or quarterly.
29. **Table: green YoY text.** The light green is a second accent colour and has low contrast. If negative values turn red, red/green is a problem for colour-blind readers. Use dark text, and save colour for genuine exceptions.
30. **Table: data bars.** The light blue clashes with blue meaning Net Flows on page 1. The values only range from $74M to $82M, so the bars add little. Remove them or make them gray.
31. **Table: headers, formatting and width.** Change "client_id" to "Client" (use names if allowed) and show values like $82.4M. The table fills only half its card, so widen the columns and enlarge the font, or narrow the card.
32. **Table: Total row.** It totals only the top 10, so label it "Top 10 total." Add "% of segment": $784M is about 8% of $9.65B, which tells the managing director how concentrated the tier is.
33. **Layout.** There is a large empty area to the right of the "Showing" card, and the KPI cards vary in width. Line the KPI row up with the visuals below.

**Top three changes, in priority order**

1. **Put the answer first on page 1** (items 1, 2, 6, 7). Make a headline card saying "96% markets / 4% new money", replace the hairline bar with an AUM waterfall, and shorten every number to $B or $M. Today the managing director has to read a chart title to learn the answer.
2. **Make page 2 follow page 1's story** (items 21, 26). Show Net Flows, Market Change and Organic Growth for the drilled tier, and split its monthly AUM into flows vs. markets. As it stands, the drill-through answers a different question.
3. **Make every claim in the tier and region titles visible in the chart** (items 9, 10, 13, 14). Label Net Flows and totals, fix the $735M vs. $0.70bn mismatch, label Midwest and Retail, and show organic growth % so "Retail is where new money matters" can actually be seen.