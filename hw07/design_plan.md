# HW7 Design Plan — Where Did 2024 Growth Come From?

MIS3060 Business Intelligence with AI · Sarah Lie

Written **before** building the report in Power BI. Item 6 (the Claude-assisted formatting measure) is added after Page 1 is built.

---

## 1. Audience and question

- **Audience:** Wildcat Capital's managing director, a senior reader who wants the answer first and detail only on request.
- **Question:** *Where did 2024 growth come from — markets or new money — and which client segments and regions drove it?*
- **The 10-second conclusion:** **Markets, not new money, drove 2024.** AUM grew $2.08B (+19.6%), but net new money added only $77.5M (3.7% of the growth); $2.01B was market change. UHNW clients delivered about three-quarters of the growth, almost all from markets; Retail is the only tier where new money matters.

---

## 2. Wireframes

Both wireframes were drafted with Claude's help and label every visual, its fields/measures, and the question it answers.

- **Page 1 — Growth Drivers:** `design/wireframe_page1.png`
- **Page 2 — Segment Detail (drill-through):** `design/wireframe_page2.png`

![Page 1 wireframe](design/wireframe_page1.png)

![Page 2 wireframe](design/wireframe_page2.png)

---

## 3. Visual choices (Week 11 reasoning)

For each visual: the **data types** it shows, the **number of measures**, and the **type of analysis**.

### Page 1 — Growth Drivers

| Visual | Data types | Measures | Analysis type | Why this visual |
|---|---|---|---|---|
| Dynamic insight title | Text built from two numbers | 2 (Net Flows, Market Change) | Headline / conclusion | States the answer so the reader doesn't have to work it out |
| KPI card: Ending AUM (comparison: AUM YoY %) | One number + one ratio | 1 + comparison | Single value, change vs prior year | A card is the fastest way to read one number; the comparison shows growth |
| KPI cards: Net Flows, Market Change, Organic Growth Rate | One number each | 1 each | Single value | The three numbers that answer "markets or new money?" |
| Stacked bar — firm total | 2 additive flows (dollars) | 2 | Part-to-whole | The two parts add up to total growth; one bar shows the split at a glance |
| Stacked bar — by client tier | Category (3 tiers) × 2 flows | 2 | Part-to-whole + comparison across categories | Shows both how big each tier's growth was and what it was made of; sorted largest first |
| Stacked bar — by region | Category (5 regions) × 2 flows | 2 | Part-to-whole + comparison across categories | Same as the tier chart, so the two can be compared on the same x-axis scale |
| Slicer: `dim_date[year]` | Category (year) | 0 | Filter | Required; saved on 2024 |
| Slicer: `dim_client[primary_account_type]` | Category (5 account types) | 0 | Filter | Lets the reader check whether the story holds for Taxable, IRA, Trust, etc. Tier and region already have their own charts, so a slicer on them would duplicate a chart |
| Text box: Market Change caveat | Text | 0 | Context | Required; prevents the reader from treating Market Change as pure investment return |

### Page 2 — Segment Detail

| Visual | Data types | Measures | Analysis type | Why this visual |
|---|---|---|---|---|
| Dynamic subtitle | Text from two selected values | 0 | Context | Tells the reader which tier and year the page is filtered to |
| Cards: Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield (bps), AUM-Weighted Alpha + Alpha Signal | One number each (one text label) | 1 each | Single value | Required segment KPIs, read in one row |
| Line chart: Ending AUM by month | Time (monthly) × 1 balance | 1 | Change over time | A line is the standard choice for a continuous trend; a balance is shown point by point, never summed across months |
| Table: top 10 clients | Category (client) × balance and ratio | 2 (Ending AUM, AUM YoY %) | Ranking / lookup | Exact values for a short list; data bars show size, red/green font shows growth direction |

### Design principles applied

- **One accent colour:** Net Flows in a single accent colour (blue), Market Change in neutral grey, so the eye goes to "new money".
- **Bars from zero:** all bar charts use a zero baseline.
- **Sorting:** tier and region charts sorted largest growth first.
- **Same scale:** the tier and region charts share the same x-axis maximum so bar lengths can be compared.
- **Accessible colour:** blue and grey are distinguishable for colour-blind readers, and data labels carry the numbers, so meaning never depends on colour alone.
- **Insight titles:** every chart title states the finding (e.g. "UHNW drove three-quarters of 2024 growth, almost all from markets"), not just the field names.

---

## 4. Interaction plan

- **Slicers:** `dim_date[year]` (saved with 2024 selected) and `dim_client[primary_account_type]`. Both filter every visual on Page 1 and carry over to Page 2.
- **Edited interactions:**
  - Tier chart → firm-total stacked bar: **None** (the firm total always shows the whole firm).
  - Region chart → firm-total stacked bar: **None** (same reason).
  - All other cross-filtering left at the default, so clicking a tier or region updates the KPI cards.
- **Drill-through path:** right-click a bar in the **tier chart** → **Drill through → Segment Detail**. Drill-through field: `dim_client[client_tier]`, **Keep all filters: On**, so the year and account-type selections carry over. A back button returns to Page 1.
- **Tooltip:** on the tier and region charts, show Ending AUM, AUM YoY % and Organic Growth Rate for the hovered segment.
- **Alt text:** every visual gets alt text; the charts use dynamic alt text (fx) so the numbers in it change with the slicers.

---

## 5. Prototype with Claude

### The extract

`scripts/00_make_extract.py` (drafted by Claude Desktop, reviewed by Claude Code) builds `data/growth_extract.csv` from the same Wildcat Capital Clean CSVs used in Assignment 6, with pandas, not from Power BI:

- **Grain:** one row per year × client tier × region (75 rows); region comes from the advisor on each fact row.
- **Columns:** `ending_aum` and `ending_aum_ly` (balances, December snapshot), `net_flows` and `market_change` (flows), plus `new_client_aum` and `lost_client_aum` added after the Claude Code review.
- `data/README.md` labels every column as a balance or a flow.
- 2024 totals: ending AUM $12,729,572,078.86; last year $10,644,971,737.00; net flows $77,513,055.26; market change $2,007,087,286.60.

### The five prototypes Claude made

I uploaded the CSV and its README to Claude Desktop and asked for at least three Power BI Desktop options for the flows-vs-market split. Claude made five (`design/prototypes/`, full answer in `claude_prototypes.md`):

| Option | Visual | Data types / measures | Analysis type | Strengths | Weaknesses |
|---|---|---|---|---|---|
| 1 | Waterfall (Dec 2023 → Dec 2024 bridge) | One money measure, stepped by tier | Part-to-whole bridge between two balances | Familiar finance view: "how did we get from A to B" | Starting bar dwarfs the steps, so Claude cut the axis at $10B; shows only one breakdown at a time; needs an unpivoted Component column |
| 2 | Stacked bar, dollars | Category × 2 flows | Part-to-whole + comparison | Answers both halves of the question on one honest $ scale; parts add up to the total | Small flow pieces are thin slivers; labels must carry them |
| 3 | 100% stacked bar | Category × 2 flows as shares | Part-to-whole (mix only) | Makes "Retail is the only tier growing on new money" obvious | Loses size: Retail's $86M looks as important as UHNW's $1.58B; misleading when growth is negative |
| 4 | Decomposition tree | One measure split along a path | Root-cause exploration | Interactive drill into one number | One branch at a time; requires clicks; bars rescale per level |
| 5 | Clustered bar of rates (% of Dec 2023 AUM) | Category × 2 ratios | Comparison after adjusting for size | Shows that regions grow almost identically | Hides dollars; the two bars are not parts of one whole |

### My choice: Option 2, the stacked bar (with my own changes)

It is the only option that answers **both** halves of the question in one view: the firm-total bar answers "markets or new money?", and the tier and region bars answer "which segments drove it?", all on the same zero-based dollar scale. The waterfall needs a cut-off axis and shows only one breakdown; the 100% bar and the rates hide how big each segment's growth was; the decomposition tree makes the director click to get the answer.

My changes to Claude's version: Net Flows in one accent colour and Market Change in grey (instead of blue and orange), sorted largest first, and built from the Power BI **measures**, not CSV columns.

### What Claude got wrong

1. **It told me to build the chart from "Sum of net_flows and Sum of market_change".** My Power BI model has no such columns; they exist only in the CSV. In Power BI the chart must use the measures `[Net Flows]` and `[Market Change]`. Summing a CSV column without a year filter would also add years together, which is wrong for balances such as `ending_aum`.
2. **Option 1's waterfall starts the y-axis at $10B and treats that as acceptable.** That breaks the Week 11 rule that bars start at zero: the $10.64B starting bar looks a quarter the height of the $12.73B ending bar, even though it is 84% of it.
3. A small inconsistency: its first line says it will draw four prototypes, but it made five.

Claude's numbers were otherwise correct: I checked them against the extract ($2.08B growth, 96.3% market change, Retail 52% of its growth from flows, UHNW 76% of total growth).

---

## 6. Claude-assisted formatting measure

**What it does:** `Growth Title` is a dynamic insight title on the firm-total stacked bar (Format → General → Title → **fx** → Field value). It rewrites itself when the year slicer changes, so the headline is always the correct answer to "markets or new money?" for the selected year, instead of a typed title that is only right for 2024.

**Prompt and Claude's full response:** `claude/formatting_measure_session.md`. I gave Claude the four existing measures, the target wording for 2024, the format rules ($M/$B, whole %), and the edge cases to handle: no prior year (2020), several years selected, and a year when AUM fell (2022).

### Claude's draft

```DAX
Growth Title =
VAR SelYear   = SELECTEDVALUE ( dim_date[year] )
VAR EndAUM    = [Ending AUM]
VAR PriorAUM  = [Ending AUM LY]
VAR Flows     = [Net Flows]
VAR Mkt       = [Market Change]
VAR Growth    = EndAUM - PriorAUM          -- = Mkt + Flows
VAR MktShare  = DIVIDE ( Mkt, Growth )     -- blank if Growth = 0
VAR GrowthTxt =
    IF ( ABS ( Growth ) >= 999.5e6,
         FORMAT ( ABS ( Growth ) / 1e9, "$0.0" ) & "B",
         FORMAT ( ABS ( Growth ) / 1e6, "$0" ) & "M" )
VAR MktTxt =
    IF ( ABS ( Mkt ) >= 999.5e6,
         FORMAT ( ABS ( Mkt ) / 1e9, "$0.0" ) & "B",
         FORMAT ( ABS ( Mkt ) / 1e6, "$0" ) & "M" )
VAR FlowsTxt =
    IF ( ABS ( Flows ) >= 999.5e6,
         FORMAT ( ABS ( Flows ) / 1e9, "$0.0" ) & "B",
         FORMAT ( ABS ( Flows ) / 1e6, "$0" ) & "M" )
RETURN
SWITCH (
    TRUE (),
    ISBLANK ( SelYear ),
        "Select a single year to see where growth came from",
    ISBLANK ( EndAUM ),
        "No AUM data for " & SelYear,
    ISBLANK ( PriorAUM ),
        SelYear & " is the first year of data, so there is no prior year to compare",
    Growth = 0,
        "AUM was flat in " & SelYear,
    Growth < 0 && Mkt < 0,
        IF ( Flows >= 0,
             "AUM fell " & GrowthTxt & " in " & SelYear & ": markets lost " & MktTxt
                 & ", while new money added " & FlowsTxt,
             "AUM fell " & GrowthTxt & " in " & SelYear & ": markets lost " & MktTxt
                 & " and clients withdrew " & FlowsTxt ),
    Growth < 0,
        "AUM fell " & GrowthTxt & " in " & SelYear & ": withdrawals of " & FlowsTxt
            & " outweighed " & MktTxt & " of market gains",
    Flows < 0,
        "Markets drove all of " & SelYear & " growth (+" & MktTxt & "), despite "
            & FlowsTxt & " of net withdrawals",
    Mkt < 0,
        "New money drove all of " & SelYear & " growth (+" & FlowsTxt & "), despite a "
            & MktTxt & " market loss",
    MktShare >= 0.5,
        "Markets drove " & FORMAT ( MktShare, "0%" ) & " of " & SelYear
            & " growth; new money added only " & FlowsTxt,
    "New money drove " & FORMAT ( 1 - MktShare, "0%" ) & " of " & SelYear
        & " growth; markets added " & MktTxt
)
```

### My final DAX

**Identical to Claude's draft.** It saved without errors, and I tested it with the year slicer on every year:

| Year | Title shown | Checked against |
|---|---|---|
| 2024 | Markets drove 96% of 2024 growth; new money added only $78M | Market change $2,007,087,286.60 ÷ growth $2,084,600,341.86 = 96.3%; net flows $77,513,055.26 |
| 2023 | Markets drove 94% of 2023 growth; new money added only $78M | Extract 2023 totals |
| 2022 | AUM fell $702M in 2022: markets lost $778M, while new money added $76M | Extract 2022 totals |
| 2021 | Markets drove 97% of 2021 growth; new money added only $50M | Extract 2021 totals |
| 2020 | 2020 is the first year of data, so there is no prior year to compare | No 2019 data |

### What I changed and why

- **Nothing in the DAX.** It ran as written and every year matched the extract.
- **What I checked before accepting it:** that the scientific-notation literals (`999.5e6`, `1e9`) are valid DAX (they are), that `DIVIDE` returns blank instead of an error when growth is zero, and that the share never shows over 100% (cases 7 and 8 catch years when one part is negative).
- **A limitation I noticed but kept:** the 2022 title says "markets lost $778M", but 2022's Market Change also contains $1.13B of balances from clients who joined that year (see `data/README.md`), so the true market loss was larger. The title is faithful to the `Market Change` measure as the assignment defines it, and the caveat text box on the page explains what Market Change includes. The report opens on 2024, when no clients joined or left, so the default title is not affected.
