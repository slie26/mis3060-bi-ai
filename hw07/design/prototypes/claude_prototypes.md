I'll compute the 2024 split from the CSV, then draw four Power BI–native prototypes (waterfall, stacked bar by segment, 100% stacked bar, decomposition tree) and send the PNGs.

I've made five prototypes from the real 2024 numbers, plus the script that draws them. My pick is Option 2, the stacked bar.

What the 2024 data says: AUM grew $2.08B, from $10.64B (Dec 2023) to $12.73B (Dec 2024). Of that, $2.01B (96.3%) was market change and only $77.5M (3.7%) was net flows. UHNW clients account for 76% of the growth, and almost none of theirs is new money (0.5%). Retail is the only tier where new money matters: 52% of its growth came from net flows, which is 9.9% of its starting AUM. The regions all look much the same: 2.7–4.4% of growth from flows and an 18.5–19.9% market return. So client tier explains much more than region. Market change is a leftover figure (it includes fees too), but no clients joined or left in 2024, so it isn't distorted by client turnover.

The options

Option 1 – Waterfall (option1_waterfall.png)

What it encodes: one money measure, added up step by step. The x-axis is the ordered steps: starting AUM, flows by tier, market change by tier, ending AUM. Bar height is the dollar change; the start and end bars are totals.
Measures shown: one measure (change in AUM), with a balance at each end.
Analysis: part-to-whole that adds up from start to finish, plus the bridge from one balance to the next. It's the standard finance view and reads as "how did we get from A to B".
Weaknesses:
The $10.6B starting bar dwarfs the steps, so the y-axis has to start at $10B. The $8M UHNW flow is still invisible.
It shows only one breakdown at a time (tier or region).
Power BI colours waterfall steps by increase/decrease, not by flows vs market.
To get the steps you need a small bridge table, or a "Component" column made by unpivoting net_flows and market_change in Power Query.

Option 2 – Stacked bar, dollar amounts (option2_stacked_bar.png)

What it encodes: a category (tier or region) on the y-axis and dollars on the x-axis. Two stacked parts, flows and market change, are told apart by colour. Total, tier and region sit in three panels that share the same dollar scale.
Measures shown: two flow measures. Their sum (growth) and the flow share go in the labels.
Analysis: part-to-whole inside each bar and comparison across bars, both at once. You see how big each segment's growth was and what it was made of.
Weaknesses:
Small flow pieces (UHNW, West, Midwest) are thin slivers, so the labels have to carry them.
Only the first piece starts at zero, so market-change lengths are harder to compare across bars.
In Power BI you must give all three visuals the same x-axis maximum, or the bar lengths can't be compared.

Option 3 – 100% stacked bar (option3_100pct_stacked_bar.png)

What it encodes: the same categories and two parts, but every bar is scaled to 100%. Position shows share, not size.
Measures shown: two measures, turned into shares.
Analysis: pure part-to-whole comparison of the mix. It makes "Retail is the only tier growing on new money" impossible to miss.
Weaknesses:
Size is lost: Retail's $86M looks as important as UHNW's $1.58B. That's why I added the growth dollars on the right.
It goes misleading if growth is negative or close to zero (it isn't in 2024, but it can be in other years, such as 2022).

Option 4 – Decomposition tree (option4_decomposition_tree.png)

What it encodes: a hierarchy of category levels (component, tier, region). Bar length shows size, scaled within each level.
Measures shown: one measure, split along a path the user chooses.
Analysis: finding the root cause of a single number interactively ("where did the $77.5M of flows come from?" → Retail → Northeast).
Weaknesses:
It shows one branch at a time, so you can't see flows and market change for every segment side by side.
The bars are rescaled at each level, so they can't be compared across levels.
It needs the same unpivoted Component column.
A managing director has to click to get the answer; better as a drill-down page than a headline.

Option 5 – Clustered bar of rates (option5_clustered_bar_rates.png)

What it encodes: a category on the y-axis and two bars side by side, both measured as a % of each segment's Dec 2023 AUM.
Measures shown: two ratio measures: organic growth rate and market return.
Analysis: comparison after adjusting for segment size. It's the only view that shows the regions grow almost identically and that Retail's organic growth (9.9%) is higher than its market return.
Weaknesses:
It hides the dollars entirely; a tiny segment with a high rate looks important.
The two bars aren't parts of one whole.
The ratio needs a DAX measure using starting AUM, never a sum of balances across years.
Recommendation: Option 2

It is the only option that answers both halves of the question in one view, on one honest scale. The Total bar answers "markets or new money?" (mostly orange). The tier and region panels answer "which segments drove it?" (UHNW size; Retail as the one segment with real flows). The parts also add up to the visible total, unlike the 100% bar or the rates.

The waterfall is the obvious alternative, but here it needs a cut-off axis and can't show tier and region together. I'd put Option 5 on a drill-through page for the "organic growth" follow-up.

Building it in Power BI:

Use a stacked bar chart with Sum of net_flows and Sum of market_change as values, filtered to 2024.
Make three copies with tier or region on the y-axis, and fix the x-axis range at the same maximum on all three.
Turn on data labels or tooltips so readers see the flow share.
Keep the blue/orange pair. It's safe for colour-blind readers, but the orange is low-contrast on white, so keep the labels visible.

Every chart comes from make_prototypes.py. Run it with python3 make_prototypes.py growth_extract.csv <out_dir> to redraw them if the extract changes.