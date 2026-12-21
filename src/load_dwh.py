"""Tasks 3 & 4: Create SQLite Star Schema DWH and load cleaned data (Member 3)."""
import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = Path("Retail_Sales_DWH.db")
SCHEMA_PATH = Path("sql/schema.sql")
CLEAN_DIR = Path("data/cleaned")
REJECT_PATH = Path("reports/rejected_records.csv")


def load_warehouse():
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

    customers = pd.read_csv(CLEAN_DIR / "customers_clean.csv")
    products = pd.read_csv(CLEAN_DIR / "products_clean.csv")
    stores = pd.read_csv(CLEAN_DIR / "stores_clean.csv")
    sales = pd.read_csv(CLEAN_DIR / "sales_clean.csv")

    customers.to_sql("Dim_Customer", conn, if_exists="append", index=False)
    products.to_sql("Dim_Product", conn, if_exists="append", index=False)
    stores.to_sql("Dim_Store", conn, if_exists="append", index=False)

    # Filter orphan foreign keys before loading Fact_Sales
    valid_c = set(customers["customer_id"])
    valid_p = set(products["product_id"])
    valid_s = set(stores["store_id"])
    fk_ok = (
        sales["customer_id"].isin(valid_c)
        & sales["product_id"].isin(valid_p)
        & sales["store_id"].isin(valid_s)
    )
    orphan_rows = sales[~fk_ok].copy()
    sales_valid = sales[fk_ok].copy()

    if not orphan_rows.empty:
        orphan_rows["reject_reason"] = "Orphan foreign key"
        if REJECT_PATH.exists():
            prev = pd.read_csv(REJECT_PATH)
            pd.concat([prev, orphan_rows.drop(columns=["net_sales"], errors="ignore")], ignore_index=True).to_csv(
                REJECT_PATH, index=False
            )
        else:
            orphan_rows.to_csv(REJECT_PATH, index=False)

    # Populate Dim_Date from valid transaction dates
    dates = pd.to_datetime(sales_valid["transaction_date"]).drop_duplicates().sort_values()
    dim_date = pd.DataFrame({
        "date_id": dates.dt.strftime("%Y%m%d").astype(int),
        "full_date": dates.dt.strftime("%Y-%m-%d"),
        "day": dates.dt.day,
        "month": dates.dt.month,
        "month_name": dates.dt.strftime("%B"),
        "quarter": dates.dt.quarter,
        "year": dates.dt.year,
    })
    dim_date.to_sql("Dim_Date", conn, if_exists="append", index=False)

    # Load Fact_Sales
    fact = sales_valid.copy()
    fact["date_id"] = pd.to_datetime(fact["transaction_date"]).dt.strftime("%Y%m%d").astype(int)
    fact = fact[[
        "transaction_id", "customer_id", "product_id", "store_id", "date_id",
        "quantity", "unit_price", "discount", "net_sales", "payment_mode",
    ]]
    fact.to_sql("Fact_Sales", conn, if_exists="append", index=False)

    conn.commit()

    print(f"Loaded SQLite DWH: {DB_PATH}")
    for table in ("Dim_Customer", "Dim_Product", "Dim_Store", "Dim_Date", "Fact_Sales"):
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table}: {count} rows")
    if not orphan_rows.empty:
        print(f"  Rejected {len(orphan_rows)} orphan FK row(s) -> {REJECT_PATH}")
    conn.close()


if __name__ == "__main__":
    load_warehouse()
