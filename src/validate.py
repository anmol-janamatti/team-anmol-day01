"""Task 6: Data quality and warehouse validation report (Member 4)."""
import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = Path("Retail_Sales_DWH.db")
RAW_SALES = Path("data/raw/sales_transactions.csv")
REJECT_PATH = Path("reports/rejected_records.csv")
OUT_PATH = Path("reports/validation_report.txt")
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)


def validate():
    conn = sqlite3.connect(DB_PATH)
    raw_count = len(pd.read_csv(RAW_SALES))
    fact_count = conn.execute("SELECT COUNT(*) FROM Fact_Sales").fetchone()[0]
    rej_count = len(pd.read_csv(REJECT_PATH)) if REJECT_PATH.exists() else 0

    dup_tx = conn.execute(
        "SELECT COUNT(*) FROM (SELECT transaction_id FROM Fact_Sales GROUP BY transaction_id HAVING COUNT(*) > 1)"
    ).fetchone()[0]
    bad_cust = conn.execute(
        "SELECT COUNT(*) FROM Fact_Sales f LEFT JOIN Dim_Customer c ON f.customer_id = c.customer_id WHERE c.customer_id IS NULL"
    ).fetchone()[0]
    bad_prod = conn.execute(
        "SELECT COUNT(*) FROM Fact_Sales f LEFT JOIN Dim_Product p ON f.product_id = p.product_id WHERE p.product_id IS NULL"
    ).fetchone()[0]
    bad_store = conn.execute(
        "SELECT COUNT(*) FROM Fact_Sales f LEFT JOIN Dim_Store s ON f.store_id = s.store_id WHERE s.store_id IS NULL"
    ).fetchone()[0]
    bad_calc = conn.execute(
        "SELECT COUNT(*) FROM Fact_Sales WHERE ABS(net_sales - ((quantity * unit_price) - discount)) > 0.01"
    ).fetchone()[0]

    lines = [
        "=== DATA QUALITY & VALIDATION REPORT ===",
        "",
        f"Source sales rows:              {raw_count}",
        f"Loaded Fact_Sales rows:         {fact_count}",
        f"Rejected rows:                  {rej_count}",
        f"Reconciled (loaded + rejected): {fact_count + rej_count} (Match: {raw_count == fact_count + rej_count})",
        "",
        f"Duplicate transaction_ids:      {dup_tx}",
        f"Orphan customer_ids:            {bad_cust}",
        f"Orphan product_ids:             {bad_prod}",
        f"Orphan store_ids:               {bad_store}",
        f"Net sales formula mismatches:   {bad_calc}",
        "",
    ]

    if REJECT_PATH.exists():
        rej = pd.read_csv(REJECT_PATH)
        lines.append("Rejected rows by reason:")
        for reason, cnt in rej["reject_reason"].value_counts().items():
            lines.append(f"  {reason}: {cnt}")

    conn.close()
    report = "\n".join(lines)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(report)
    print(f"Saved validation report to {OUT_PATH}")


if __name__ == "__main__":
    validate()
