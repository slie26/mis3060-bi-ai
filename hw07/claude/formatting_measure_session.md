## My prompt

I'm building a Power BI Desktop report for Wildcat Capital. Write a DAX measure named Growth Title that returns text for a chart title, answering "where did growth come from: markets or new money?" for the year selected in a dim_date[year] slicer.

Existing measures (all correct):
- [Ending AUM] (balance at the last snapshot in the filter)
- [Ending AUM LY] ([Ending AUM] one year earlier, via SAMEPERIODLASTYEAR)
- [Net Flows] (deposits minus withdrawals in the period)
- [Market Change] = ([Ending AUM] - [Ending AUM LY]) - [Net Flows]

Requirements:
- For 2024 it should read like: "Markets drove 96% of 2024 growth; new money added only $78M"
- Show the year with SELECTEDVALUE(dim_date[year])
- Format money as $M or $B (e.g. $78M, $2.0B) and the share as a whole %
- Handle edge cases: no prior year (2020, where [Ending AUM LY] is blank), several years selected, and a year where AUM fell (e.g. 2022, when market change was negative but net flows were positive), where "Markets drove X% of growth" makes no sense
- Use VAR and SWITCH(TRUE(), ...), and DIVIDE for the share

Give me the DAX, explain each edge case, and say which number it would show for 2022.

## Claude's response

Growth Title =
VAR SelYear   = SELECTEDVALUE ( dim_date[year] )
VAR EndAUM    = [Ending AUM]
VAR PriorAUM  = [Ending AUM LY]
VAR Flows     = [Net Flows]
VAR Mkt       = [Market Change]
VAR Growth    = EndAUM - PriorAUM          -- = Mkt + Flows
VAR MktShare  = DIVIDE ( Mkt, Growth )     -- blank if Growth = 0

-- Money as $M / $B (always positive; the sentence wording carries the sign)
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

    -- 1. Several years (or none) selected
    ISBLANK ( SelYear ),
        "Select a single year to see where growth came from",

    -- 2. No data for the selected year
    ISBLANK ( EndAUM ),
        "No AUM data for " & SelYear,

    -- 3. No prior year to compare (e.g. 2020)
    ISBLANK ( PriorAUM ),
        SelYear & " is the first year of data, so there is no prior year to compare",

    -- 4. Flat year
    Growth = 0,
        "AUM was flat in " & SelYear,

    -- 5. AUM fell: markets lost money, new money still came in (e.g. 2022)
    Growth < 0 && Mkt < 0,
        IF ( Flows >= 0,
             "AUM fell " & GrowthTxt & " in " & SelYear & ": markets lost " & MktTxt
                 & ", while new money added " & FlowsTxt,
             "AUM fell " & GrowthTxt & " in " & SelYear & ": markets lost " & MktTxt
                 & " and clients withdrew " & FlowsTxt ),

    -- 6. AUM fell even though markets rose (withdrawals were bigger)
    Growth < 0,
        "AUM fell " & GrowthTxt & " in " & SelYear & ": withdrawals of " & FlowsTxt
            & " outweighed " & MktTxt & " of market gains",

    -- 7. AUM grew, but clients withdrew money (market share would be > 100%)
    Flows < 0,
        "Markets drove all of " & SelYear & " growth (+" & MktTxt & "), despite "
            & FlowsTxt & " of net withdrawals",

    -- 8. AUM grew, but markets lost money (new money share would be > 100%)
    Mkt < 0,
        "New money drove all of " & SelYear & " growth (+" & FlowsTxt & "), despite a "
            & MktTxt & " market loss",

    -- 9. Normal year, both positive, markets were the bigger part (e.g. 2024)
    MktShare >= 0.5,
        "Markets drove " & FORMAT ( MktShare, "0%" ) & " of " & SelYear
            & " growth; new money added only " & FlowsTxt,

    -- 10. Normal year, both positive, new money was the bigger part
    "New money drove " & FORMAT ( 1 - MktShare, "0%" ) & " of " & SelYear
        & " growth; markets added " & MktTxt
)