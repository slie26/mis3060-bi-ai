# AI Use Log — HW8

MIS3060 · Sarah Lie

**How I worked:** describe → run → check → understand → save (as in ICE 13). Claude Desktop drafted each file from a five-part prompt (who I am · goal · data · business rules · how to work with me). I ran everything in VS Code, checked every number against my Assignment 6 values, ICE 13 checkpoints and my Assignment 7 Power BI report, and committed after each step. Claude Code reviewed the finished folder.

The full prompt and Claude's full reply for each step are saved in this folder as `prompt1_spec.md` … `prompt8_summary.md`.

---

## Prompt 1 — App spec from my Power BI screenshots (Claude Desktop) · `prompt1_spec.md`

**Prompt (summary):** I attached screenshots of both Assignment 7 Power BI pages and asked for `spec.md` with four sections (users and questions; every Power BI visual → Streamlit element, with what I add and change; data plan with balances vs. flows; shared vs. page filters). I listed the four changes I already knew about (KPI tiles, slicers, drill-through, waterfall).

**What I used:** the structure, the visual-by-visual tables for both pages, and the change list.

**What I changed:** a follow-up prompt added things Claude left out (the AUM trend on Growth Overview, the advisor scorecard and top-10 table, the client return-vs-benchmark view) and named the columns for `build_monthly()` and `client_snapshots()`. Claude had also listed **Market Change as a flow "summed over months"**. I corrected it: Market Change is derived once per year, (Ending AUM − Ending AUM LY) − Net Flows.

**Error Claude made (caught by my check):** the fee-rate formula in `spec.md` was "fees ÷ fee_basis × 10,000", **missing the × 12** that annualizes monthly fees. That gives about 3.8 bps instead of the correct **45.5 bps** (ICE 13 Checkpoint 2b). I fixed the line by hand. `test_firm_2024_kpis` now asserts 45.53 bps, so the error can't come back.

## Prompt 2 — `wildcat/data.py` (Claude Desktop) · `prompt2_data.md`

**Prompt (summary):** split my ICE 13 `wildcat_data.py`. Keep `load_tables()` and `build_monthly()`, add `dim_benchmark`, add `alpha_num` / `alpha_den` counting only `is_return_suspect = 0`, add `client_snapshots()`. Build the path from the folder above (`parent.parent`). No Streamlit code.

**What I used:** the whole file, unchanged.

**What I checked:** I ran it myself. It returned `(4500, 13) (129547, 15)`. 2024 Ending AUM $12,729,572,078.86 and alpha (firm 1.448%, Retail 2.404%, HNW 1.399%, UHNW 1.410%) match Assignment 6 exactly.

## Prompt 3 — `wildcat/metrics.py` (Claude Desktop) · `prompt3_metrics.md`

**Prompt (summary):** KPI functions on a filtered monthly table: the ICE 13 ones, an extended `money()` (sign first, `n/a` for NaN), `ending_clients`, `avg_aum_per_client`, `fee_yield_bps`, `growth_split(df, year)` (NaN, not 0, for 2020), `weighted_alpha`, `alpha_signal` (±2% thresholds from my Assignment 6 measure). One-line docstrings, no Streamlit.

**What I used:** the whole file. Claude added two helpers (`_last_month`, `_divide`), so each rule is written once.

**What I checked:** every 2024 value against Assignment 6: Ending AUM, fees $48,714,005.93, net flows, 45.53 bps, fee yield 43.15 bps, 2,325 clients, alpha 1.45%, Market Change $2,007,087,286.60, organic growth 0.73%. All match. 2022 Market Change shows as **-$777.7M** (sign first).

## Prompt 4 — `tests/test_metrics.py` (Claude Desktop) · `prompt4_tests.md`

**Prompt (summary):** eight pytest tests with my Assignment 6 values: firm KPIs, growth split, a tier (UHNW), a region (Northeast), the trap test, the first-year test, `money()`, and suspect-return exclusion. Load the data once with a module-scoped fixture. Don't run it for me.

**What I used:** all eight tests. Claude made the suspect-return test first check that December 2024 really has suspect rows, so it can't pass by accident.

**What I changed / problem I hit:** `pytest -q` failed with "CommandNotFoundException" because pytest and Streamlit weren't installed in my `.venv`. I installed them with `python -m pip install "streamlit>=1.50" pytest`, then `python -m pytest -q` → **8 passed**. Later (Prompt 8) I added two tests so every number in the About summary has a test → **10 passed**.

## Prompt 5 — Screenshot-to-page: app shell and Growth Overview (Claude Desktop) · `prompt5_growth_page.md`

**Prompt (summary):** I attached my Power BI Page 1 screenshot and asked Claude to rebuild it, copying the layout, not the numbers. It covered: `streamlit_app.py` (cached load, shared sidebar filters with `key=`, filtering in one place, `st.navigation`), the Growth Overview page (4 cards, waterfall, tier and region splits, AUM trend, caveat, empty states), `config.toml` and `requirements.txt`.

**What I used:** all of it. The 4 cards match my Power BI tiles ($12.73B, +19.58%, $77.5M, $2.01B, 0.73%), and the computed titles match my Power BI titles ("Markets drove 96% of 2024 growth…", "Northeast led with $735.3M").

**What I changed:** the waterfall colored **Market Change blue**, but on the tier and region charts blue means Net Flows (and in Assignment 7 I accepted "blue means only net flows"). I asked Claude to make Market Change grey. Since `go.Waterfall` gives all rising steps one color, Claude rebuilt it with floating `go.Bar` bars. I also asked it to hide labels squashed or rotated inside tiny bars (Retail, Midwest).

## Prompt 6 — Advisor Explorer (Claude Desktop) · `prompt6_advisor_page.md`

**Prompt (summary):** a scorecard for all advisors (Ending AUM, clients, fee rate, gap vs. firm, flag) with `st.column_config`, plus a drill-down into one advisor (5 KPI cards, AUM trend, top 10 clients).

**What I used:** the page. The top advisor is Jeffery Wagner ($903.5M, 42.1 bps), matching ICE 13 Checkpoint 6. The firm rate is 45.5 bps.

**What I changed:** Claude's flag rule ("more than 5 bps below the firm") **never flagged anyone in any year**; the lowest gap is −3.4 bps. I changed it to ±3 bps ("▼ below firm" / "▲ above firm"), which flags 6 of 25 advisors in 2024, and updated `spec.md` to match.

## Prompt 7 — Client Explorer (Claude Desktop) · `prompt7_client_page.md`

**Prompt (summary):** page filters (risk profile, AUM slider, exclude suspect returns), a client list with a CSV download, and a detail view (return vs. benchmark). I told Claude to reset the slider if the saved range no longer fits after a sidebar change.

**What I used:** the page. I tested the default (1,342 of 2,177 clients beat their benchmark), unticking suspect returns (1,422 of 2,325), narrowing the slider and then switching to Retail only (the slider reset with no error), and an empty risk selection (warning, no crash). The CSV opens in Excel.

## Prompt 8 — Audited summary and About page (Claude Desktop) · `prompt8_summary.md`

**Prompt (summary):** I gave Claude only my verified 2024 numbers and asked for a 120–150-word summary for the managing director, then asked it to build the About page (KPI definitions, data limitations, the summary under an "AI-assisted, edited and audited" label, and an audit table) plus two tests for the summary numbers that had none.

**What I used:** the About page and the two new tests (`test_firm_alpha_2024`, `test_advisor_pricing_flags_2024`).

**What I changed in the summary:** I led with the answer ("growth came from markets, not new money"), removed the repeated 45.5 bps, moved the advisor-pricing sentence next to fees, and merged the two alpha sentences. Claude's numbers were all correct; I checked each one against Assignment 6 before editing. Final version: 147 words.

## Claude Code review of the whole folder · `claude_code_review.md`

**Prompt (summary):** review `hw08/` for balances vs. flows, caching, shared filters, empty states, deployment readiness and unused or deprecated code; list problems with line numbers; don't change files.

**What it found:** no high-severity problems. Medium: (1) the theme would be ignored on Community Cloud because `config.toml` wasn't at the repo root; (2) `$` signs in a Client Explorer caption rendered as math; (3) **the waterfall cut off its own first bar when AUM fell** (2022, Retail only); (4) `_last_month` means "last month that has AUM". Plus several low ones.

**My decisions:** fixed 1, 2, 3 and the low-severity title/arrow/unused-import issues. Won't fix 4, because it matches the Power BI `LASTNONBLANK` logic from Assignment 6 and I checked that it never changes a number in this data. Won't fix the fee-yield denominator (it's the Assignment 6 definition) or version pinning (HW8 asks for `>=`). The full decision table is at the end of `claude_code_review.md`. After the fixes: 10 passed.

---

## Errors Claude made that my tests or checks caught

| # | Error | How I caught it | Fix |
|---|---|---|---|
| 1 | Fee-rate formula in `spec.md` missing × 12 (≈ 3.8 bps instead of 45.5 bps) | Compared it with ICE 13 Checkpoint 2b (45.5 bps) | Fixed by hand; `test_firm_2024_kpis` asserts 45.53 bps |
| 2 | Market Change described as a flow "summed over months" | Compared it with the Assignment 6 definition | Spec corrected: derived once per year |
| 3 | Waterfall colored Market Change blue, contradicting the report's color rule | Checked the page against my Assignment 7 color decision | Market Change grey, Net Flows blue |
| 4 | Advisor flag that never fires (−5 bps rule; lowest gap −3.4) | Checked the scorecard's gaps for every year | ±3 bps rule; tested by `test_advisor_pricing_flags_2024` |
| 5 | Waterfall y-axis cut off bars when AUM fell | Claude Code's review ran every year × filter | Axis now based on the tallest bar |
