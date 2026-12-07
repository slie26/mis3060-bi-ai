Who I am: I'm new to Python. My hw08 folder is shared with you. Explain what you build in plain English.

Goal: Create hw08/wildcat/data.py, the data layer of my multi-page Streamlit app. Start from my ICE 13 file hw08/ice13_start/wildcat_data.py: copy load_tables() and build_monthly() into the new file and extend them. Do NOT copy the KPI functions or money(); those go into metrics.py in the next step. Do not change ice13_start/.

Data: pandas only. NO Streamlit code in data.py (no "import streamlit", no @st.cache_data; I will cache it in streamlit_app.py).

1. DATA_DIR: data.py now sits in hw08/wildcat/, one folder below hw08/, so build the path from the folder above:
   DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "wildcat"

2. load_tables(): as in ICE 13, plus dim_benchmark. Also add a column client = first_name + " " + last_name to dim_client.

3. build_monthly(tables): exactly the ICE 13 monthly table (month x client_tier x advisor_id, 4,500 rows, same columns and rules), plus two new columns:
   - alpha_num = sum of (aum x active_alpha_ytd)
   - alpha_den = sum of aum
   Both count ONLY snapshot rows with is_return_suspect = 0. Compute them in the snapshot step (a). Fill missing with 0 like the other numbers.
   Final column order: month, year, client_tier, advisor_id, advisor, region, ending_aum, clients, fees, fee_basis, net_flows, alpha_num, alpha_den.

4. client_snapshots(tables): one row per client per month, from fact_portfolio_snapshot, with columns in this order:
   month (= snapshot_date), year, client_id, client, client_tier, risk_profile (from dim_client), advisor_id, advisor, region (from dim_advisor, joined on the advisor_id of the snapshot row), benchmark (= dim_benchmark name, joined on benchmark_id), aum, return_ytd, benchmark_return_ytd, active_alpha_ytd, is_return_suspect.
   Sorted by client_id and month.

5. Every function has a one-line docstring stating what it returns.

Business rule: AUM is a balance. Summing AUM across clients within one month is correct; never across months.

How to work with me: Create the file, explain each function in 2-3 plain-English sentences, and stop. Do not write metrics.py or any app code yet.

I created hw08\wildcat\data.py in your folder. The wildcat folder was empty, so nothing got overwritten. I didn't touch ice13_start\. The file has no Streamlit code and no KPI functions or money().

DATA_DIR
This is the path to your CSV files. data.py sits one folder lower than your ICE 13 file did, so the path first goes up one folder to hw08\ (that's the second .parent) and then into data\wildcat. It's built from the file's own location, so it works on any computer.

load_tables()
This reads the six CSV files into a dictionary of tables. You get each one by its file name, for example tables["dim_benchmark"]. As in ICE 13, it adds the full advisor name. It now also reads dim_benchmark and adds a client column to dim_client (for example "Cassie Shelton").

build_monthly(tables)
This is your ICE 13 monthly table, one row per month × client tier × advisor. It has two new columns, alpha_num (sum of AUM × alpha) and alpha_den (sum of AUM). In the snapshot step, any row with is_return_suspect = 1 contributes 0 to both columns, so only clean rows count. Later, AUM-weighted alpha is just alpha_num.sum() / alpha_den.sum() for one month, because it's a balance like AUM.

client_snapshots(tables)
This gives one row per client per month, starting from the portfolio snapshots. It adds the client's name, tier and risk profile, then the advisor's name and region. The advisor comes from the snapshot row itself, as you asked. Last it adds the benchmark's name. The snapshot file already has a "month" column holding a plain number (1–12). I drop that one so month can be the snapshot date, the same date type as in build_monthly().

Checks I ran on your data:

Monthly table: 4,500 rows and 13 columns in your order, with no duplicate or missing values. Its first 11 columns are identical to your ICE 13 output.
2024 numbers: Ending AUM is $12.73B and the fee rate is 45.5 bps, which match ICE 13. For UHNW, AUM is $9,647,598,426.64 and AUM-weighted alpha is 1.41%, which match your Power BI Page 2.
Client snapshots: 129,547 rows in your column order, with no duplicate client-month rows and no missing values.