"""Task 1: Dataset exploration and profiling report (Member 1)."""
from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
REPORT_PATH = Path("reports/profiling_report.txt")
REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

datasets = {
    "customers": pd.read_csv(RAW_DIR / "customers.csv"),
    "products": pd.read_csv(RAW_DIR / "products.csv"),
    "stores": pd.read_csv(RAW_DIR / "stores.csv"),
    "sales_transactions": pd.read_csv(RAW_DIR / "sales_transactions.csv"),
}

lines = ["=== RETAIL DATA PROFILING REPORT ===", ""]

for name, df in datasets.items():
    lines.append(f"--- {name.upper()} ---")
    lines.append(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns")
    lines.append("Data types:")
    for col, dtype in df.dtypes.items():
        lines.append(f"  {col}: {dtype}")
    lines.append("Missing values:")
    for col, cnt in df.isna().sum().items():
        if cnt > 0:
            lines.append(f"  {col}: {cnt}")
    if df.isna().sum().sum() == 0:
        lines.append("  None")
    lines.append(f"Full duplicate rows: {df.duplicated().sum()}")
    if name == "customers":
        lines.append(f"Duplicate customer_id: {df.duplicated(subset=['customer_id']).sum()}")
    if name == "sales_transactions":
        lines.append(f"Duplicate transaction_id: {df.duplicated(subset=['transaction_id']).sum()}")
        qty = pd.to_numeric(df["quantity"], errors="coerce")
        price = pd.to_numeric(df["unit_price"], errors="coerce")
        disc = pd.to_numeric(df["discount"], errors="coerce")
        lines.append(f"Invalid quantity (<=0 or NaN): {((qty <= 0) | qty.isna()).sum()}")
        lines.append(f"Invalid unit_price (<=0 or NaN): {((price <= 0) | price.isna()).sum()}")
        lines.append(f"Invalid discount (<0 or >gross): {((disc < 0) | (disc > qty * price)).sum()}")
    lines.append("")

report = "\n".join(lines)
REPORT_PATH.write_text(report, encoding="utf-8")
print(report)
print(f"Saved profiling report to {REPORT_PATH}")
