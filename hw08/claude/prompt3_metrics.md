Next step. Create hw08/wildcat/metrics.py: plain KPI functions that take an already-filtered build_monthly() DataFrame and return one number. NO Streamlit code in this file. Start from the KPI functions in hw08/ice13_start/wildcat_data.py. Do not change data.py.

Keep from ICE 13 (same logic): ending_aum, total_fees, net_flows, effective_fee_rate_bps (fees x 12 x 10,000 / fee_basis).

Extend money(x): billions "$12.73B", millions "$48.7M", otherwise "$512K". Negative values put the sign first: "-$1.2M" (never "$-1.2M"). Missing values (NaN or None) return "n/a" (never "$nanK").

Add:
1. ending_clients(df): sum of clients in the last month of df that has AUM above 0 (a balance, never summed across months).
2. avg_aum_per_client(df): ending_aum / ending_clients (NaN if 0 clients).
3. fee_yield_bps(df): total fees x 12 x 10,000 / sum of monthly ending_aum (NaN if 0).
4. growth_split(df, year): df is filtered by tier/region but NOT by year. Returns a dict with: ending_aum (last month of year), ending_aum_ly (last month of year - 1), aum_yoy (ending_aum / ending_aum_ly - 1), net_flows (sum for year), market_change = (ending_aum - ending_aum_ly) - net_flows, organic_growth = net_flows / ending_aum_ly. If the prior year has no data (2020, the first year), ending_aum_ly, aum_yoy, market_change and organic_growth are NaN (no prior year), NOT 0.
5. weighted_alpha(df): AUM-weighted alpha at the last month of df that has AUM above 0 = sum of alpha_num / sum of alpha_den in that month (suspect returns are already excluded in data.py). NaN if alpha_den is 0.
6. alpha_signal(alpha): "Outperforming" if alpha >= 0.02, "Lagging" if alpha <= -0.02, otherwise "In line"; "n/a" if alpha is NaN. (Same thresholds as my Assignment 6 Alpha Signal measure.)

Rules: rates are always recomputed from sums, never averaged. Every function has a one-line docstring stating its definition.

How to work with me: Create the file, then run it on my data and show me these 2024 firm-level values: ending_aum, total_fees, net_flows, effective_fee_rate_bps, fee_yield_bps, ending_clients, weighted_alpha, alpha_signal, and growth_split(df, 2024) and growth_split(df, 2020). Also show money(-1234567), money(float("nan")) and money(12729572078.86). Explain each new function in 1-2 sentences. Stop there.

I created hw08\wildcat\metrics.py. It has no Streamlit code, and I didn't change data.py. I ran it on your data:

2024, firm level

KPI	Value
ending_aum	$12,729,572,078.86 ($12.73B)
total_fees	$48,714,005.93 ($48.7M)
net_flows	$77,513,055.26 ($77.5M)
effective_fee_rate_bps	45.53
fee_yield_bps	43.15
ending_clients	2,325
weighted_alpha	1.45%
alpha_signal	In line

growth_split

Key	2024	2020
ending_aum	$12,729,572,078.86	$8,130,190,789.37
ending_aum_ly	$10,644,971,737.00	NaN
aum_yoy	19.58%	NaN
net_flows	$77,513,055.26	$46,436,725.00
market_change	$2,007,087,286.60	NaN
organic_growth	0.73%	NaN

money()

money(-1234567) returns -$1.2M
money(float("nan")) returns n/a
money(12729572078.86) returns $12.73B

The 2024 numbers match your Power BI Page 1: $12.73bn, 19.58%, $77.51M, $2.01bn and 0.73%. I also filtered to UHNW to check the Page 2 tiles. They match too: 244 clients, $39,539,337.81 per client, 36.14 bps fee yield and 1.41% alpha.

The new functions

ending_clients: Finds the last month that has AUM and adds up the clients in that month only. Clients are a headcount at a point in time, so adding them across months would count the same people again and again.
avg_aum_per_client: Ending AUM divided by ending clients, both from that same last month. If there are no clients it returns NaN, so you never divide by zero.
fee_yield_bps: Total fees, annualized and turned into basis points, divided by AUM added up over every month in the data. Unlike the effective fee rate, it measures fees against the AUM you actually held, not the AUM the fees were charged on.
growth_split: Takes a table that is not filtered by year. It compares the year's last month with the prior year's last month and splits the growth into net flows (new money) and market change (everything else). If there's no prior year, as in 2020, the answers that need it come back as NaN, not 0, so the app can't show a fake "0% growth".
weighted_alpha: In the last month with AUM, adds up alpha_num and divides by the sum of alpha_den. Bigger accounts count more, and suspect returns were already left out in data.py.
alpha_signal: Turns an alpha number into a label using your Assignment 6 thresholds: "Outperforming" at 2% or more, "Lagging" at −2% or less, "In line" in between, and "n/a" if there's no number.

I added two small helpers that start with an underscore. _last_month finds the last month with AUM, and _divide returns NaN instead of dividing by zero. Your KPI functions use them, so each rule is written once. ending_aum keeps its ICE 13 behavior and still returns 0 when the table has no AUM.

I've stopped here.