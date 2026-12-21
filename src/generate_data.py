"""Generate sample retail datasets with intentional data-quality issues (Member 1)."""
from pathlib import Path
import random
import pandas as pd

random.seed(42)
RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)


def make_customers():
    cities = [
        ("Mumbai", "Maharashtra"), ("mumbai", "maharashtra"), ("MUMBAI", "MH"),
        ("Delhi", "Delhi"), ("delhi ", "DELHI"),
        ("Bengaluru", "Karnataka"), ("bengaluru", "karnataka"),
        ("Chennai", "Tamil Nadu"), ("Hyderabad", "Telangana"),
        ("Pune", "Maharashtra"), ("Kolkata", "West Bengal"),
    ]
    rows = []
    for i in range(1, 31):
        city, state = cities[i % len(cities)]
        email = f"cust{i}@example.com"
        if i in (5, 19):
            email = "invalid-email"
        elif i == 12:
            email = None
        name = f"Customer_{i}" if i != 8 else None
        rows.append({
            "customer_id": f"C{i:03d}",
            "customer_name": name,
            "Email": email,
            "City": city,
            "State": state,
            "registration_date": f"2025-{(i % 12) + 1:02d}-{(i % 27) + 1:02d}",
        })
    # Intentional duplicates with different email/date (keep latest valid)
    rows.append({
        "customer_id": "C003", "customer_name": "Customer_3",
        "Email": "cust3_old@example.com", "City": "Mumbai", "State": "Maharashtra",
        "registration_date": "2024-01-10",
    })
    rows.append({
        "customer_id": "C007", "customer_name": "Customer_7",
        "Email": "cust7_new@example.com", "City": "pune", "State": "maharashtra",
        "registration_date": "2026-01-15",
    })
    pd.DataFrame(rows).to_csv(RAW_DIR / "customers.csv", index=False)


def make_products():
    catalog = [
        ("Wireless Mouse", "Electronics", 650),
        ("Mechanical Keyboard", "Electronics", 2400),
        ("USB-C Hub", "Electronics", 1200),
        ("Bluetooth Speaker", "Electronics", 1800),
        ("Cotton T-Shirt", "Apparel", 550),
        ("Denim Jeans", "Apparel", 1500),
        ("Running Shoes", "Footwear", 2800),
        ("Casual Sneakers", "Footwear", 2100),
        ("Ceramic Mug", "Home", 300),
        ("LED Desk Lamp", "Home", 950),
        ("Water Bottle", "Home", 450),
        ("Backpack", "Accessories", 1300),
        ("Leather Wallet", "Accessories", 850),
        ("Notebook Set", "Stationery", 250),
        ("Smart Watch", "Electronics", 4500),  # Never sold
    ]
    rows = []
    for i, (name, cat, price) in enumerate(catalog, 1):
        rows.append({
            "product_id": f"P{i:03d}",
            "product_name": name,
            "category": cat if i != 9 else None,
            "unit_price": float(price),
            "supplier_name": f"Supplier_{(i % 4) + 1}" if i != 14 else None,
        })
    pd.DataFrame(rows).to_csv(RAW_DIR / "products.csv", index=False)


def make_stores():
    stores = [
        ("S001", "Central Plaza", "Mumbai", "Maharashtra", "Aarav Mehta"),
        ("S002", "North Square", "delhi", "DELHI", "Priya Nair"),
        ("S003", "Tech Park Mart", "Bengaluru", "karnataka", "Rohan Iyer"),
        ("S004", "Marina Outlet", "Chennai", "Tamil Nadu", "Divya Rao"),
        ("S005", "Deccan Hub", "Hyderabad", "Telangana", "Kabir Sharma"),
    ]
    cols = ["store_id", "store_name", "city", "state", "store_manager"]
    pd.DataFrame(stores, columns=cols).to_csv(RAW_DIR / "stores.csv", index=False)


def make_sales():
    prices = {f"P{i:03d}": p for i, p in enumerate(
        [650, 2400, 1200, 1800, 550, 1500, 2800, 2100, 300, 950, 450, 1300, 850, 250, 4500], 1
    )}
    # Leave C028, C029, C030 with no purchases & P015 never sold
    cust_ids = [f"C{i:03d}" for i in range(1, 28)]
    prod_ids = [f"P{i:03d}" for i in range(1, 15)]
    store_ids = [f"S{i:03d}" for i in range(1, 6)]
    modes = ["Card", "UPI", "Cash", "NetBanking"]

    rows = []
    for i in range(1, 151):
        pid = random.choice(prod_ids)
        qty = random.randint(1, 5)
        price = float(prices[pid])
        discount = float(random.choice([0, 0, 50, 100, 150]))
        month = random.randint(1, 12)
        day = random.randint(1, 28)
        if i % 15 == 0:
            tx_date = f"{day:02d}-{month:02d}-2026"   # DD-MM-YYYY
        elif i % 11 == 0:
            tx_date = f"{month:02d}/{day:02d}/2026"   # MM/DD/YYYY
        else:
            tx_date = f"2026-{month:02d}-{day:02d}"   # YYYY-MM-DD
        rows.append({
            "transaction_id": f"T{i:04d}",
            "customer_id": random.choice(cust_ids),
            "product_id": pid,
            "store_id": random.choice(store_ids),
            "transaction_date": tx_date,
            "quantity": qty,
            "unit_price": price,
            "discount": discount,
            "payment_mode": random.choice(modes),
        })

    # Intentional bad transactions
    rows.extend([
        {"transaction_id": "T0151", "customer_id": "C001", "product_id": "P001", "store_id": "S001",
         "transaction_date": "2026-05-10", "quantity": -2, "unit_price": 650.0, "discount": 0.0, "payment_mode": "Card"},
        {"transaction_id": "T0152", "customer_id": "C002", "product_id": "P002", "store_id": "S002",
         "transaction_date": "2026-06-12", "quantity": 1, "unit_price": 0.0, "discount": 0.0, "payment_mode": "UPI"},
        {"transaction_id": "T0153", "customer_id": "C003", "product_id": "P003", "store_id": "S003",
         "transaction_date": "2026-07-08", "quantity": 1, "unit_price": 1200.0, "discount": 2000.0, "payment_mode": "Cash"},
        {"transaction_id": "T0154", "customer_id": "C004", "product_id": "P999", "store_id": "S001",
         "transaction_date": "2026-08-14", "quantity": 1, "unit_price": 500.0, "discount": 0.0, "payment_mode": "Card"},
        {"transaction_id": "T0155", "customer_id": "C005", "product_id": "P005", "store_id": "S004",
         "transaction_date": "invalid-date", "quantity": 2, "unit_price": 550.0, "discount": 0.0, "payment_mode": "UPI"},
        {"transaction_id": "T0156", "customer_id": None, "product_id": "P006", "store_id": "S005",
         "transaction_date": "2026-09-01", "quantity": 1, "unit_price": 1500.0, "discount": 50.0, "payment_mode": "Cash"},
        {"transaction_id": "T0010", "customer_id": "C001", "product_id": "P001", "store_id": "S001",
         "transaction_date": "2026-03-05", "quantity": 1, "unit_price": 650.0, "discount": 0.0, "payment_mode": "Card"},
    ])
    pd.DataFrame(rows).to_csv(RAW_DIR / "sales_transactions.csv", index=False)


if __name__ == "__main__":
    make_customers()
    make_products()
    make_stores()
    make_sales()
    print("Generated raw datasets in data/raw/")
