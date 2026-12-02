# Executive Summary — Where Did 2024 Growth Come From?

MIS3060 Business Intelligence with AI · Sarah Lie · For: Wildcat Capital managing director

## Summary (197 words)

Wildcat Capital's assets under management grew 19.6% in 2024, from $10.64 billion at the December 2023 snapshot to $12.73 billion at the December 2024 snapshot, an increase of $2.08 billion. The short answer to where that growth came from is markets, not new money: Market Change added $2.01 billion, about 96% of the increase, while net flows added only $77.5 million, an organic growth rate of 0.73%. Our largest clients drove the result. Ultra-high-net-worth clients, with $9.65 billion across 244 relationships, account for $1.57 billion of Market Change (about 78% of the firm total) but only $8.1 million of net flows. Retail is the opposite: the smallest tier by assets, yet the biggest source of new money at $44.2 million, 57% of firm net flows. High-net-worth clients added $25.2 million. By region, the Northeast and Mid-Atlantic led on both measures, together providing about 70% of net flows and 65% of Market Change, while the West and Midwest contributed little. No clients joined or left in 2024, so turnover does not distort these figures. However, Market Change is a residual that mixes investment performance with fees and other cash effects, so it is not a pure market return.

---

## Audit table

Every number and claim in the summary, traced to the measure and the row of `reports/kpi_reconciliation.csv` that supports it (all rows match between Power BI and pandas). Derived shares were recalculated from those rows.

| Number / claim in the summary | Measure | Reconciliation row(s) (slice → measure) | Check | Status |
|---|---|---|---|---|
| AUM grew 19.6% | AUM YoY % | `2024 firm` → AUM YoY % = 0.19583 | 19.58% → 19.6% | Correct |
| $10.64 billion at Dec 2023 | Ending AUM LY | `2024 firm` → Ending AUM LY = 10,644,971,737.00 | rounds to $10.64B | Correct |
| $12.73 billion at Dec 2024 | Ending AUM | `2024 firm` → Ending AUM = 12,729,572,078.86 | rounds to $12.73B | Correct |
| Increase of $2.08 billion | Ending AUM − Ending AUM LY | `2024 firm` → Ending AUM, Ending AUM LY | 12,729,572,078.86 − 10,644,971,737.00 = 2,084,600,341.86 | Correct |
| Market Change added $2.01 billion | Market Change | `2024 firm` → Market Change = 2,007,087,286.60 | rounds to $2.01B | Correct |
| About 96% of the increase | Market Change ÷ (Ending AUM − Ending AUM LY) | `2024 firm` rows above | 2,007,087,286.60 ÷ 2,084,600,341.86 = 96.3% | Correct |
| Net flows added only $77.5 million | Net Flows | `2024 firm` → Net Flows = 77,513,055.26 | rounds to $77.5M | Correct |
| Organic growth rate of 0.73% | Organic Growth Rate | `2024 firm` → Organic Growth Rate = 0.00728 | 0.73% | Correct |
| UHNW: $9.65 billion | Ending AUM | `2024 tier UHNW` → Ending AUM = 9,647,598,426.64 (also `2024 page2 UHNW`) | rounds to $9.65B | Correct |
| UHNW: 244 relationships | Ending Clients | `2024 page2 UHNW` → Ending Clients = 244 | exact | Correct |
| UHNW: $1.57 billion of Market Change | Market Change | `2024 tier UHNW` → Market Change = 1,572,474,887.34 | rounds to $1.57B | Correct |
| About 78% of the firm total | Market Change (tier ÷ firm) | `2024 tier UHNW`, `2024 firm` → Market Change | 1,572,474,887.34 ÷ 2,007,087,286.60 = 78.3% | Correct |
| UHNW: only $8.1 million of net flows | Net Flows | `2024 tier UHNW` → Net Flows = 8,101,601.39 | rounds to $8.1M | Correct |
| Retail is the smallest tier by assets | Ending AUM | `2024 tier Retail` → Ending AUM = 533,452,497.89 (vs HNW 2.55B, UHNW 9.65B) | smallest of three | Correct |
| Retail: biggest source of new money, $44.2 million | Net Flows | `2024 tier Retail` → Net Flows = 44,184,047.61 (vs HNW 25.2M, UHNW 8.1M) | largest of three; rounds to $44.2M | Correct |
| 57% of firm net flows | Net Flows (tier ÷ firm) | `2024 tier Retail`, `2024 firm` → Net Flows | 44,184,047.61 ÷ 77,513,055.26 = 57.0% | Correct |
| HNW added $25.2 million | Net Flows | `2024 tier HNW` → Net Flows = 25,227,406.26 | rounds to $25.2M | Correct |
| Northeast and Mid-Atlantic led on both measures | Net Flows, Market Change | `2024 region *` rows | Northeast 1st and Mid-Atlantic 2nd on both | Correct |
| About 70% of net flows | Net Flows (2 regions ÷ firm) | `2024 region Northeast`, `2024 region Mid-Atlantic`, `2024 firm` | (32,200,393.44 + 22,187,226.96) ÷ 77,513,055.26 = 70.2% | Correct |
| 65% of Market Change | Market Change (2 regions ÷ firm) | same slices → Market Change | (703,081,496.10 + 598,795,967.58) ÷ 2,007,087,286.60 = 64.9% | Correct |
| West and Midwest contributed little | Net Flows, Market Change | `2024 region West`, `2024 region Midwest` | together 8.1% of net flows, 11.3% of Market Change | Correct |
| No clients joined or left in 2024 | — (data check) | `data/growth_extract.csv`: 2024 `new_client_aum` = 0 and `lost_client_aum` = 0 for every row; Ending Clients 2,325 in both Dec 2023 and Dec 2024 | 0 and 0 | Correct |
| **Limitation:** Market Change is a residual mixing performance with fees and other cash effects | Market Change definition | `data/README.md` caveats; Page 1 caveat text box | Definition: (Ending AUM − Ending AUM LY) − Net Flows | Correct |

**Result:** every number in Claude's draft was correct; no figure had to be corrected.

## What I changed from Claude's draft

- **Voice and order:** led with the direct answer ("markets, not new money") and framed the tiers as a contrast (UHNW drove the market gains; Retail brought the new money).
- **Wording:** "generated $1.57 billion of Market Change" → "account for $1.57 billion of Market Change". "Generated" suggests the clients caused it, but Market Change is a residual, not something a client produces.
- **Numbers:** none changed. "About $2.08 billion" became "$2.08 billion" because the increase reconciles to the cent.

## Data limitation (required)

The summary states the main limitation in its last sentence. A second one worth knowing: "December 2024 AUM" is the snapshot dated 2024-12-01, while net flows cover the full calendar year, so December's flows are counted but not yet in the ending balance (see `data/README.md`).

---

## Claude's original draft

> Wildcat Capital's assets under management grew 19.6% in 2024, from $10.64 billion (December 2023 snapshot) to $12.73 billion (December 2024 snapshot), an increase of about $2.08 billion. Almost all of that growth came from markets rather than new money: Market Change contributed $2.01 billion, about 96% of the increase, while net flows added just $77.5 million, an organic growth rate of 0.73%. Client tiers grew in different ways. Ultra-high-net-worth clients, who hold $9.65 billion across 244 relationships, generated $1.57 billion of Market Change, roughly 78% of the firm total, but only $8.1 million of net flows. Retail clients, the smallest tier by assets, supplied the most new money at $44.2 million, or 57% of net flows, followed by high-net-worth clients at $25.2 million. Regionally, the Northeast and Mid-Atlantic led on both measures, together accounting for about 70% of net flows and 65% of Market Change, while the West and Midwest contributed comparatively little. Because no clients joined or left during 2024, these figures are not distorted by client turnover. However, Market Change is a residual that blends investment performance with fees and other cash effects, so it should not be read as pure market return.
