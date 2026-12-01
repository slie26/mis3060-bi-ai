## Review of 00_make_extract.py

I reviewed [00_make_extract.py](hw07/scripts/00_make_extract.py) and ran read-only checks against the source CSVs and the current `growth_extract.csv`. No files were changed.

**Overall:** the joins, the grain and the December filter are correct. The biggest problem is `market_change`. It isn't a "market" number: new and departed clients' balances end up in it.

## Wrong definitions

**1. `market_change` absorbs new and departed clients' balances.**
`market_change = ending_aum − ending_aum_ly − net_flows` ([line 183](hw07/scripts/00_make_extract.py#L183)). A client's starting balance never shows up as a Deposit, and a closing balance never shows up as a Withdrawal. So whenever a client joins or leaves, their whole balance lands in `market_change`:

| Year | New clients' Dec AUM | Departed clients' prior-Dec AUM | `net_flows` | `market_change` |
|---|---|---|---|---|
| 2021 | +$1.06B (310 clients) | — | $50M | $1.83B |
| 2022 | +$1.13B (343) | — | $76M | −$0.78B |
| 2023 | — | −$0.40B (175) | $78M | $1.26B |

In 2021 and 2022, more than half of `market_change` is client acquisition, not performance. The data README's caveat mentions fees and "other cash effects" but not this, and this is the bigger effect. Either split it into separate `new_client_aum` and `lost_client_aum` columns, or document it clearly.

**2. Post-departure flows are counted in `net_flows`.**
[Line 150](hw07/scripts/00_make_extract.py#L150) keeps the 516 Deposit and Withdrawal rows with `is_post_departure_txn = 1`. All are in 2023: $13.4M of deposits and $11.8M of withdrawals, net +$1.56M. These clients have no December 2023 balance, so the same $1.56M shows up as a −$1.56M distortion in `market_change`. Your HW4 decision log says to exclude these rows for "active book" reporting. Whichever way you go, the script should make the choice deliberately and say so; right now it's silent.

**3. The December snapshot date: correct as coded, but read the label carefully.**
All snapshots are dated the 1st, and every December from 2020 to 2024 exists, so filtering on `YYYY-12-01` matches the model's `LASTNONBLANK`. Two things to know:
- If 12-01 is literally a start-of-December balance, `ending_aum` misses December's flows, while `net_flows` covers January 1 to December 31.
- I tested which month's flows line up with monthly AUM changes. Neither does (correlation about 0.001), so balances don't respond to flows in this data and the question can't be settled from it.

Calling it "the December month-end balance", as the data README does, is an assumption. Label it that way.

**4. Region join: correct, and it doesn't matter which path you use here.**
The fact `advisor_id` matches `dim_client.advisor_id` on 100% of snapshot and transaction rows, and no client ever changes advisor. The two region paths give identical numbers. The docstring says fact → `dim_advisor` is the model's active relationship, but nothing checks that, and it has no effect on this data.

**5. Balances vs flows: handled correctly.**
`ending_aum` comes from one snapshot, not a sum over months. Flows are signed, and Buy, Sell, Dividend and Advisory Fee are correctly left out. Advisory fees reduce AUM, so they also end up in `market_change`, which the README already notes.

## Checks that can pass when they shouldn't

1. **The AUM-change check can't fail** ([line 239](hw07/scripts/00_make_extract.py#L239)). `market_change` is defined as exactly that difference, so it always prints 0.
2. **The 2021–2024 not-blank check can't fail** ([line 200](hw07/scripts/00_make_extract.py#L200)). `fillna(0)` at [line 170](hw07/scripts/00_make_extract.py#L170) guarantees `ending_aum_ly` exists from 2021 on, even when last year's real balance is missing.
3. **A missing balance is silently filled with 0** ([line 170](hw07/scripts/00_make_extract.py#L170)). If one tier × region had no December row, it would get `ending_aum = 0` and a huge negative `market_change`. The check at [line 133](hw07/scripts/00_make_extract.py#L133) only catches a whole year with no December rows at all, since one row is enough to pass. Today every cell is non-zero (smallest is Retail/Midwest at $10.4M), so you'd want a check that fails if any cell is 0, or a printed warning.
4. **The AUM reconciliation repeats the same logic** ([lines 205–212](hw07/scripts/00_make_extract.py#L205-L212)):
   - It reuses the same `12-01` date rule, so a wrong date definition passes it.
   - It only catches rows dropped by joins, which the asserts at [lines 91–93](hw07/scripts/00_make_extract.py#L91-L93) already cover.
5. **Nothing reconciles `net_flows`.** No check compares the extract's flows with raw Deposits minus Withdrawals per year.
6. **Nothing checks the sign of `amount`** ([line 151](hw07/scripts/00_make_extract.py#L151)). The script assumes amounts are stored positive. If Withdrawals were stored negative, `-amount` would turn them into deposits and every check would still pass. Today the smallest amounts are positive (Deposit $505.66, Withdrawal $506.77), so an `assert (flows.amount > 0).all()` would protect this.
7. **`astype(str)` turns blank values into the text `"nan"`** ([lines 59–61](hw07/scripts/00_make_extract.py#L59-L61)):
   - A blank `client_tier` or `region` becomes a real `"nan"` group and gets past the `isna()` checks at [lines 89–92](hw07/scripts/00_make_extract.py#L89-L92). The only thing that would catch it is the count assert at [line 71](hw07/scripts/00_make_extract.py#L71), and only if the count changes.
   - A blank `txn_type` would quietly drop out of flows.
   - None of these are blank today.
8. **Tier and region lists come from the dimension tables, not the facts** ([lines 67–68](hw07/scripts/00_make_extract.py#L67-L68)). The 3 and 5 counts don't prove those tiers and regions actually appear in the facts. Harmless here, since every cell has AUM.

## Minor

- **Rounding:** `round(2)` on each column separately ([line 222](hw07/scripts/00_make_extract.py#L222)) means the identity can be off by ±$0.01 in the CSV. It's exact before rounding.
- **Assert vs Python `-O`:** all checks use `assert`, which is skipped if Python runs with `-O`. Not a problem for coursework.

## What to fix first

1. Decide how new and departed clients' balances are handled in `market_change` (#1).
2. Decide whether to keep or exclude the post-departure flows (#2).
3. Replace checks 1–3 with ones that can actually fail: no zero-AUM cells, an independent `net_flows` reconciliation, and a positive-amount assert.