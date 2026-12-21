# Section 5: Scenario-Based Technical & Troubleshooting Answers

Concise answers aligned to our Python + SQLite implementation (`src/` and `sql/`).

## Part A – Scenario-Based Technical Questions

1. **Duplicate Customer Records:** Sort by `customer_id`, email validity, and `registration_date`, then keep the latest valid record (`drop_duplicates(..., keep="last")` in `src/clean.py`). Archive older versions in a staging/history table if needed.
2. **Missing Foreign Key References:** Before inserting into `Fact_Sales`, check IDs against `Dim_Product` (and other dims). Quarantine unmatched rows in `reports/rejected_records.csv` (`src/load_dwh.py`) instead of crashing or inserting orphan keys.
3. **New Product Category:** No schema change is required — simply insert the new product row into `Dim_Product`. Queries and charts automatically pick up the new category via `GROUP BY p.category`.
4. **Historical Customer Info (SCD Type 1 & 2):**
   - **Type 1:** Overwrite `city`/`state` directly (`UPDATE Dim_Customer SET city = ? WHERE customer_id = ?`).
   - **Type 2:** Add `customer_sk` (surrogate key), `effective_from`, `effective_to`, and `is_current` columns; expire the old row and insert a new active row.
5. **Date Dimension:** `Dim_Date` stores `date_id` (`YYYYMMDD`), `full_date`, `day`, `month`, `month_name`, `quarter`, and `year`, enabling simple `GROUP BY` rollups for monthly, quarterly, and yearly reporting.
6. **Incremental Data Loading:** Track a high-watermark (`MAX(transaction_date)` or load timestamp) and only extract/upsert rows newer than the watermark using `INSERT OR REPLACE` / `ON CONFLICT DO UPDATE`.
7. **Historical Price Changes:** Store `unit_price` at the time of sale directly inside `Fact_Sales` so past `net_sales` values are never recalculated when `Dim_Product.unit_price` changes.
8. **SQL Window Functions for Tied Stores:** Use `DENSE_RANK() OVER (ORDER BY SUM(f.net_sales) DESC)` so tied stores share the same rank without skipping the next rank number (see query 61 in `sql/analysis.sql`).
9. **Customers With Declining Monthly Purchases:** Aggregate monthly spend per customer in a CTE, apply `LAG(monthly_spend) OVER (PARTITION BY customer_id ORDER BY year, month)`, and filter `WHERE monthly_spend < prev_month_spend`.
10. **Scalability (5 → 100 stores):** Migrate from SQLite to PostgreSQL/cloud warehouse (e.g., BigQuery/Snowflake), partition `Fact_Sales` by date, add indexes on FK columns, and move ETL to scheduled incremental batches.

## Part B – Troubleshooting Questions

11. **Inflated SQL Join Totals:** Usually caused by a many-to-many join or duplicate dimension keys. Verify uniqueness of PKs in dimensions (`SELECT id, COUNT(*) FROM Dim_* GROUP BY id HAVING COUNT(*) > 1`) before joining.
12. **Invalid Transaction Records:** Cast numeric columns with `pd.to_numeric(..., errors="coerce")` and reject rows where `quantity <= 0`, `unit_price <= 0`, `discount < 0`, or `discount > quantity * unit_price` (implemented in `src/clean.py`).
13. **Python Data-Loading Error (Unexpected Types):** Inspect failing columns with `df.dtypes` and `pd.to_numeric(..., errors="coerce")` to locate non-numeric rows, log them, and clean or reject them before processing.
14. **Pipeline Failure Halfway:** Wrap database writes in a single transaction (`BEGIN` / `COMMIT` / `ROLLBACK`). In SQLite, `conn.commit()` is only called after all tables load successfully.
15. **Data Count Mismatch:** Reconcile `source_count == loaded_fact_count + rejected_count` using `src/validate.py` and review `reports/rejected_records.csv` for each rejection reason.
16. **Database Connection Failure:** In MySQL, check host, port, credentials, user privileges, firewall, and SSL/auth plugin. Using local SQLite eliminates network/server connection issues completely.
17. **Dashboard vs Database Mismatch:** Ensure dashboard queries run directly against the same `Retail_Sales_DWH.db` and use the same `SUM(net_sales)` logic and filters (no unapplied date filters or stale cached CSVs).
18. **SQL Performance Optimisation:** Add indexes on `Fact_Sales(date_id, store_id, product_id, customer_id)`, select only required columns, pre-aggregate monthly summary tables, and use `EXPLAIN QUERY PLAN`.
19. **Data Recovery:** Keep immutable raw CSV backups, take periodic database snapshots (file copy or `.dump`), and restrict `DELETE`/`DROP` permissions. Re-run `clean.py` + `load_dwh.py` to rebuild cleanly from raw data.
20. **Incorrect Net Sales Transformation:** Spot-check sample rows and run automated SQL validation: `WHERE ABS(net_sales - ((quantity * unit_price) - discount)) > 0.01` (`src/validate.py`).
21. **Duplicate Records After Incremental Load:** Enforce `PRIMARY KEY (transaction_id)` on `Fact_Sales` and use `INSERT OR IGNORE` / `ON CONFLICT DO NOTHING` so reruns are idempotent.
22. **Missing Records During Integration (10,000 → 8,500):** Perform a left anti-join between raw and cleaned/loaded IDs and group the 1,500 missing records by reason (deduplicated, null key, invalid format, rejected).
23. **Database Constraint Violation:** Validate FKs in staging (`src/load_dwh.py`) before inserting into `Fact_Sales`, quarantine orphan rows into `reports/rejected_records.csv`, and keep `PRAGMA foreign_keys = ON`.
24. **Mixed Date Formats:** Try explicit formats in order (`%Y-%m-%d`, `%d-%m-%Y`, `%m/%d/%Y`) via `parse_mixed_date()` in `src/clean.py`; return `NaT` and reject any unparseable dates.
25. **End-to-End Pipeline Validation:** Reconcile row counts, check PK uniqueness, verify FK integrity, verify `net_sales` formula accuracy, and confirm KPI totals match between SQL and dashboard (`src/validate.py` + `src/visualize.py`).
