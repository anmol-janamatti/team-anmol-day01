# Retail Sales Data Warehouse (SQLite + Python)

Simple, end-to-end Retail Sales Data Warehouse built with **Python**, **SQLite** (replacing MySQL for ease), and **matplotlib + HTML dashboard** (replacing Power BI).

## Quick Run Order
```bash
pip install pandas matplotlib
python src/generate_data.py   # Member 1: create raw CSVs
python src/explore.py         # Member 1: profile raw data
python src/clean.py           # Member 2: clean & transform
python src/load_dwh.py        # Member 3: build Retail_Sales_DWH.db
python src/run_analysis.py    # Member 4: run 15 SQL queries
python src/validate.py        # Member 4: validate data quality
python src/visualize.py       # Member 5: charts + reports/dashboard.html
```

## 5-Member Team Split
| Member | Contribution | Zip File |
|---|---|---|
| **Member 1** | Raw datasets generator, raw CSVs & data profiling (`explore.py`) | `zips/member1.zip` |
| **Member 2** | Data cleaning & transformation (`clean.py`, cleaned CSVs, rejected log) | `zips/member2.zip` |
| **Member 3** | Star Schema (`schema.sql`, `star_schema.md`) & SQLite DWH loader (`load_dwh.py`) | `zips/member3.zip` |
| **Member 4** | 15 SQL business queries (`analysis.sql`) & validation report (`validate.py`) | `zips/member4.zip` |
| **Member 5** | Query visualizations (`dashboard.html`, charts), 25 Q&A & `README.md` | `zips/member5.zip` |

Each member extracts their zip directly into the repo root and runs:
```bash
git add . && git commit -m "Add Member X deliverables" && git push
```

## Outputs
- **Raw & cleaned CSVs:** `data/raw/`, `data/cleaned/`
- **SQLite Warehouse:** `Retail_Sales_DWH.db`
- **Reports:** `reports/profiling_report.txt`, `reports/rejected_records.csv`, `reports/sql_analysis_results.txt`, `reports/validation_report.txt`
- **Dashboard & Charts:** `reports/dashboard.html`, `reports/charts/*.png`
- **Docs:** `docs/star_schema.md`, `docs/scenario_answers.md`
