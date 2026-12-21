"""Task 2: Data cleaning and transformation (Member 2)."""
import re
from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
CLEAN_DIR = Path("data/cleaned")
REJECT_PATH = Path("reports/rejected_records.csv")
CLEAN_DIR.mkdir(parents=True, exist_ok=True)
REJECT_PATH.parent.mkdir(parents=True, exist_ok=True)

STATE_MAP = {
    "mh": "Maharashtra",
    "maharashtra": "Maharashtra",
    "delhi": "Delhi",
    "karnataka": "Karnataka",
    "tamil nadu": "Tamil Nadu",
    "telangana": "Telangana",
    "west bengal": "West Bengal",
}
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def clean_city_state(df, city_col, state_col):
    df[city_col] = df[city_col].fillna("Unknown").astype(str).str.strip().str.title()
    df[state_col] = (
        df[state_col].fillna("Unknown").astype(str).str.strip().str.lower()
        .map(lambda s: STATE_MAP.get(s, s.title()))
    )
    return df


def parse_mixed_date(val):
    if pd.isna(val):
        return pd.NaT
    s = str(val).strip()
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y"):
        dt = pd.to_datetime(s, format=fmt, errors="coerce")
        if pd.notna(dt):
            return dt
    return pd.NaT


def clean_customers():
    df = pd.read_csv(RAW_DIR / "customers.csv")
    df["customer_name"] = df["customer_name"].fillna("Unknown").astype(str).str.strip()
    df["Email"] = df["Email"].apply(
        lambda e: e.strip().lower() if isinstance(e, str) and EMAIL_RE.match(e.strip()) else "unknown@invalid.local"
    )
    df = clean_city_state(df, "City", "State")
    df["registration_date"] = df["registration_date"].apply(parse_mixed_date)
    df["valid_email"] = df["Email"] != "unknown@invalid.local"
    # Keep latest registration_date per customer_id, preferring valid emails
    df = df.sort_values(["customer_id", "valid_email", "registration_date"]).drop_duplicates(
        subset=["customer_id"], keep="last"
    )
    df = df.drop(columns=["valid_email"])
    df["registration_date"] = df["registration_date"].dt.strftime("%Y-%m-%d")
    df.columns = ["customer_id", "customer_name", "email", "city", "state", "registration_date"]
    df.to_csv(CLEAN_DIR / "customers_clean.csv", index=False)
    return df


def clean_products():
    df = pd.read_csv(RAW_DIR / "products.csv")
    df["category"] = df["category"].fillna("Uncategorized").astype(str).str.strip().str.title()
    df["supplier_name"] = df["supplier_name"].fillna("Unknown Supplier").astype(str).str.strip()
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce").fillna(0.0)
    df = df[df["unit_price"] > 0].drop_duplicates(subset=["product_id"], keep="last")
    df.to_csv(CLEAN_DIR / "products_clean.csv", index=False)
    return df


def clean_stores():
    df = pd.read_csv(RAW_DIR / "stores.csv")
    df = clean_city_state(df, "city", "state")
    df["store_manager"] = df["store_manager"].fillna("Unassigned").astype(str).str.strip()
    df = df.drop_duplicates(subset=["store_id"], keep="last")
    df.to_csv(CLEAN_DIR / "stores_clean.csv", index=False)
    return df


def clean_sales():
    df = pd.read_csv(RAW_DIR / "sales_transactions.csv")
    df["parsed_date"] = df["transaction_date"].apply(parse_mixed_date)
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["discount"] = pd.to_numeric(df["discount"], errors="coerce").fillna(0.0)
    df["payment_mode"] = df["payment_mode"].fillna("Unknown").astype(str).str.strip()

    reasons = []
    seen_tx = set()
    for _, r in df.iterrows():
        tid = r["transaction_id"]
        if pd.isna(r["customer_id"]) or pd.isna(r["product_id"]) or pd.isna(r["store_id"]):
            reasons.append("Missing foreign key")
        elif tid in seen_tx:
            reasons.append("Duplicate transaction_id")
        elif pd.isna(r["parsed_date"]):
            reasons.append("Invalid date")
        elif pd.isna(r["quantity"]) or r["quantity"] <= 0:
            reasons.append("Invalid quantity")
        elif pd.isna(r["unit_price"]) or r["unit_price"] <= 0:
            reasons.append("Invalid unit_price")
        elif r["discount"] < 0 or r["discount"] > r["quantity"] * r["unit_price"]:
            reasons.append("Invalid discount")
        else:
            seen_tx.add(tid)
            reasons.append("")

    df["reject_reason"] = reasons
    rejected = df[df["reject_reason"] != ""].drop(columns=["parsed_date"])
    clean = df[df["reject_reason"] == ""].copy()
    clean["transaction_date"] = clean["parsed_date"].dt.strftime("%Y-%m-%d")
    clean["net_sales"] = (clean["quantity"] * clean["unit_price"]) - clean["discount"]
    clean = clean.drop(columns=["parsed_date", "reject_reason"])
    clean["quantity"] = clean["quantity"].astype(int)

    clean.to_csv(CLEAN_DIR / "sales_clean.csv", index=False)
    rejected.to_csv(REJECT_PATH, index=False)
    return clean, rejected


if __name__ == "__main__":
    c = clean_customers()
    p = clean_products()
    s = clean_stores()
    tx, rej = clean_sales()
    print(f"Cleaned -> customers: {len(c)}, products: {len(p)}, stores: {len(s)}, sales: {len(tx)}")
    print(f"Rejected sales rows: {len(rej)} (saved to {REJECT_PATH})")
