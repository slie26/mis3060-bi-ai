Don't write code yet. Write a 120-150 word summary for Wildcat Capital's managing director about 2024, using ONLY these verified numbers (do not add any other number or claim):

- Ending AUM $12,729,572,078.86 at Dec 2024, up 19.58% from $10,644,971,737.00 at Dec 2023 (+$2.08B)
- Market Change $2,007,087,286.60 = 96% of the increase; Net Flows $77,513,055.26; Organic Growth Rate 0.73%
- Total fees $48,714,005.93; effective fee rate 45.5 bps
- UHNW: Ending AUM $9,647,598,426.64; AUM-weighted alpha 1.41% ("In line")
- Northeast: Ending AUM $4.53B; Net Flows $32,200,393.44 (the largest region)
- Firm AUM-weighted alpha 1.45% ("In line"), suspect returns excluded
- 6 of 25 advisors price more than 3 bps away from the firm's 45.5 bps

End with one sentence on a limitation: Market Change is a residual (performance plus fees and other cash effects), not a pure market return.

Plain business English, no bullet points. Give me only the summary text and its word count.

Wildcat Capital ended 2024 with $12.73B in assets under management, up 19.58% from $10.64B at the end of 2023, an increase of $2.08B. Most of the increase came from Market Change: $2.01B, or 96%, while Net Flows added only $77.5M, an Organic Growth Rate of 0.73%. The firm earned $48.7M in fees, an effective fee rate of 45.5 bps. UHNW clients hold $9.65B of the total, with AUM-weighted alpha of 1.41%, rated In line. Northeast is the largest region, with $4.53B in AUM and $32.2M in Net Flows. Firm-wide AUM-weighted alpha is 1.45%, also In line, with suspect returns excluded. On pricing, 6 of 25 advisors price more than 3 bps away from the firm's 45.5 bps. One limitation: Market Change is a residual, covering performance plus fees and other cash effects, so it is not a pure market return.

MY EDITED VERSION (147 words):
Wildcat Capital's 2024 growth came from markets, not new money. Assets under management ended the year at $12.73B, up 19.58% from $10.64B at the end of 2023, an increase of $2.08B. Market Change supplied $2.01B, or 96% of that increase, while net flows added only $77.5M, an organic growth rate of 0.73%. The firm earned $48.7M in fees, an effective fee rate of 45.5 bps, and 6 of our 25 advisors price more than 3 bps away from that firm rate. UHNW clients hold $9.65B of our assets, and their AUM-weighted alpha of 1.41% is in line with their benchmarks, as is the firm-wide 1.45% (suspect returns excluded). The Northeast is our largest region, with $4.53B in AUM and $32.2M in net flows. One limitation: Market Change is a residual that includes performance plus fees and other cash effects, so it is not a pure market return.

WHAT I CHANGED: led with the answer (markets, not new money); removed the repeated 45.5 bps; moved the advisor-pricing sentence next to fees; merged the two alpha sentences. No numbers changed: all of Claude's numbers were correct.

About page prompt:
Now build hw08/app_pages/about.py (replace the placeholder) and add 2 tests. Do NOT change wildcat/ or the other pages.

about.py, static text only (no API calls):
1. Title "About". Short intro: what the app is and that it rebuilds my Assignment 7 Power BI report.
2. "KPI definitions": a table (st.dataframe with st.column_config, or st.table) with KPI, definition, balance/flow/rate, and the metrics.py function: Ending AUM, Ending Clients, Avg AUM per Client, Total Fees, Net Flows, Effective Fee Rate, Fee Yield, Market Change, Organic Growth Rate, AUM YoY %, AUM-Weighted Alpha, Alpha Signal (thresholds ±2%).
3. "Data limitations": synthetic data (Wildcat Capital is a fictional firm); Market Change is a residual (performance plus fees and other cash effects), not a pure market return; suspect returns (is_return_suspect = 1) are excluded from alpha and can be excluded on the Client Explorer; "December" AUM is the snapshot dated the 1st of the month, while flows cover the whole month; region comes from the advisor on each fact row; 2020 has no prior year.
4. "Summary for the managing director": under a clear label "AI-assisted (drafted by Claude), edited and audited by Sarah Lie", show EXACTLY this text in an st.info or st.container(border=True):
"Wildcat Capital's 2024 growth came from markets, not new money. Assets under management ended the year at $12.73B, up 19.58% from $10.64B at the end of 2023, an increase of $2.08B. Market Change supplied $2.01B, or 96% of that increase, while net flows added only $77.5M, an organic growth rate of 0.73%. The firm earned $48.7M in fees, an effective fee rate of 45.5 bps, and 6 of our 25 advisors price more than 3 bps away from that firm rate. UHNW clients hold $9.65B of our assets, and their AUM-weighted alpha of 1.41% is in line with their benchmarks, as is the firm-wide 1.45% (suspect returns excluded). The Northeast is our largest region, with $4.53B in AUM and $32.2M in net flows. One limitation: Market Change is a residual that includes performance plus fees and other cash effects, so it is not a pure market return."
   Be careful: Streamlit Markdown treats "$...$" as math, so escape every dollar sign (use "\$") or show it with st.text, and check the text renders exactly.
5. "Audit table": one row per number in the summary -> metric function -> test in tests/test_metrics.py -> Assignment 6 value. Rows: $12.73B (ending_aum, test_firm_2024_kpis); 19.58% and $10.64B (growth_split aum_yoy / ending_aum_ly, test_growth_split_2024); $2.08B (growth_split ending_aum - ending_aum_ly, test_growth_split_2024); $2.01B and 96% (growth_split market_change, and market_change / increase, test_growth_split_2024); $77.5M (net_flows, test_firm_2024_kpis); 0.73% (growth_split organic_growth, test_growth_split_2024); $48.7M (total_fees, test_firm_2024_kpis); 45.5 bps (effective_fee_rate_bps, test_firm_2024_kpis); 6 of 25 (effective_fee_rate_bps per advisor, test_advisor_pricing_flags_2024); $9.65B and 1.41% (ending_aum, weighted_alpha on UHNW, test_segment_uhnw_2024); 1.45% (weighted_alpha, test_firm_alpha_2024); $4.53B and $32.2M (ending_aum, net_flows on Northeast, test_segment_region_northeast_2024). Add a status column "Verified".

tests/test_metrics.py: add two tests, keep the 8 existing ones unchanged:
- test_firm_alpha_2024: weighted_alpha for 2024, all tiers and regions = 0.0144799468 (abs=0.0001) and alpha_signal = "In line".
- test_advisor_pricing_flags_2024: for 2024, compute effective_fee_rate_bps per advisor minus the firm rate; exactly 6 of 25 advisors have |gap| > 3 bps, and the largest gap belongs to Jeffrey Lawrence (about +8.2 bps).

How to work with me: Explain briefly. Tell me to run python -m pytest -q (expect 10 passed) and then the app. Stop there.

I've written the About page and the two new tests, and saved app_pages/about.py and tests/test_metrics.py to your hw08 folder. Nothing else changed. I didn't run pytest or the app.

about.py is static text in five parts:

Intro: says what the app is and that it rebuilds your Assignment 7 Power BI report.
KPI definitions: a table of all 12 KPIs, each with its definition, whether it's a balance, flow or rate, and its metrics.py function.
Data limitations: the six points you listed.
Summary for the managing director: the summary sits under your "AI-assisted (drafted by Claude), edited and audited by Sarah Lie" label, in an st.info box. The text is stored exactly as you wrote it; I checked it character by character. Just before it's shown, every $ becomes \$, so Streamlit prints dollar signs instead of reading the text as math. I checked that no unescaped $ is left.
Audit table: one row per number in the summary: the function, the test, the Assignment 6 value, and a "Verified" status.

Two rows in the audit table need a note:

$2.08B and 96%: test_growth_split_2024 doesn't check these directly. They're worked out from Ending AUM, Ending AUM LY and Market Change, which the tests do check. A caption under the table says so.
6 of 25: this flag rule is new in the app, so there's no Assignment 6 value. That row says "New in the app (no Power BI value)".

tests/test_metrics.py: the 8 existing tests are unchanged, and two new ones are added at the end:

test_firm_alpha_2024: firm-wide 2024 alpha is 0.0144799468 (within 0.0001), with the signal "In line".
test_advisor_pricing_flags_2024: there are 25 advisors and exactly 6 are more than 3 bps from the firm's rate. The furthest away is Jeffrey Lawrence, at about +8.2 bps.

I worked out these values in my own workspace and they match what the tests expect.