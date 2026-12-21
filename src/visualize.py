"""Task 7: Generate query visualizations and HTML dashboard (Member 5)."""
import sqlite3
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

DB_PATH = Path("Retail_Sales_DWH.db")
CHART_DIR = Path("reports/charts")
HTML_PATH = Path("reports/dashboard.html")
CHART_DIR.mkdir(parents=True, exist_ok=True)


def save_bar(df, x, y, title, filename, horizontal=False, color="#2563eb"):
    plt.figure(figsize=(8, 4.2))
    if horizontal:
        plt.barh(df[x], df[y], color=color)
        plt.gca().invert_yaxis()
        plt.xlabel(y)
    else:
        plt.bar(df[x], df[y], color=color)
        plt.ylabel(y)
        plt.xticks(rotation=30, ha="right")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(CHART_DIR / filename, dpi=120)
    plt.close()


def generate_dashboard():
    conn = sqlite3.connect(DB_PATH)
    kpi = pd.read_sql_query(
        "SELECT ROUND(SUM(net_sales), 2) AS total_revenue, COUNT(DISTINCT transaction_id) AS total_tx FROM Fact_Sales",
        conn,
    ).iloc[0]

    monthly = pd.read_sql_query(
        """SELECT d.year || '-' || printf('%02d', d.month) AS month, ROUND(SUM(f.net_sales), 2) AS revenue
           FROM Fact_Sales f JOIN Dim_Date d ON f.date_id = d.date_id
           GROUP BY d.year, d.month ORDER BY d.year, d.month""",
        conn,
    )
    plt.figure(figsize=(8, 4.2))
    plt.plot(monthly["month"], monthly["revenue"], marker="o", color="#16a34a", linewidth=2)
    plt.title("Monthly Sales Trend")
    plt.ylabel("Revenue")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "monthly_trend.png", dpi=120)
    plt.close()

    top_prod = pd.read_sql_query(
        """SELECT p.product_name, SUM(f.quantity) AS qty_sold
           FROM Fact_Sales f JOIN Dim_Product p ON f.product_id = p.product_id
           GROUP BY p.product_name ORDER BY qty_sold DESC LIMIT 10""",
        conn,
    )
    save_bar(top_prod, "product_name", "qty_sold", "Top 10 Selling Products (Qty)", "top_products.png", horizontal=True)

    stores = pd.read_sql_query(
        """SELECT s.store_name, ROUND(SUM(f.net_sales), 2) AS revenue
           FROM Fact_Sales f JOIN Dim_Store s ON f.store_id = s.store_id
           GROUP BY s.store_name ORDER BY revenue DESC""",
        conn,
    )
    save_bar(stores, "store_name", "revenue", "Store-wise Sales Revenue", "store_sales.png", color="#7c3aed")

    cats = pd.read_sql_query(
        """SELECT p.category, ROUND(SUM(f.net_sales), 2) AS revenue
           FROM Fact_Sales f JOIN Dim_Product p ON f.product_id = p.product_id
           GROUP BY p.category ORDER BY revenue DESC""",
        conn,
    )
    plt.figure(figsize=(6.5, 4.5))
    plt.pie(cats["revenue"], labels=cats["category"], autopct="%1.1f%%", startangle=140)
    plt.title("Category-wise Sales Distribution")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "category_share.png", dpi=120)
    plt.close()

    top_cust = pd.read_sql_query(
        """SELECT c.customer_name || ' (' || c.customer_id || ')' AS customer_label,
                  ROUND(SUM(f.net_sales), 2) AS total_spend
           FROM Fact_Sales f JOIN Dim_Customer c ON f.customer_id = c.customer_id
           GROUP BY c.customer_id, c.customer_name ORDER BY total_spend DESC LIMIT 5""",
        conn,
    )
    save_bar(top_cust, "customer_label", "total_spend", "Top 5 Customers by Spend", "top_customers.png", color="#ea580c")

    cities = pd.read_sql_query(
        """SELECT s.city, ROUND(SUM(f.net_sales), 2) AS revenue
           FROM Fact_Sales f JOIN Dim_Store s ON f.store_id = s.store_id
           GROUP BY s.city ORDER BY revenue DESC""",
        conn,
    )
    save_bar(cities, "city", "revenue", "City-wise Sales Comparison", "city_sales.png", color="#0891b2")
    conn.close()

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Retail Sales DWH Dashboard</title>
  <style>
    body {{ font-family: system-ui, sans-serif; margin: 24px; background: #f8fafc; color: #0f172a; }}
    .kpis {{ display: flex; gap: 16px; margin-bottom: 24px; }}
    .kpi {{ background: #fff; padding: 16px 24px; border-radius: 8px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }}
    .kpi h2 {{ margin: 0; font-size: 28px; color: #2563eb; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); gap: 16px; }}
    .card {{ background: #fff; padding: 12px; border-radius: 8px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }}
    .card img {{ width: 100%; height: auto; }}
  </style>
</head>
<body>
  <h1>Retail Sales Data Warehouse Dashboard</h1>
  <div class="kpis">
    <div class="kpi"><small>Total Sales Revenue</small><h2>{kpi['total_revenue']:,.2f}</h2></div>
    <div class="kpi"><small>Total Transactions</small><h2>{int(kpi['total_tx'])}</h2></div>
  </div>
  <div class="grid">
    <div class="card"><img src="charts/monthly_trend.png" alt="Monthly Sales Trend"></div>
    <div class="card"><img src="charts/top_products.png" alt="Top 10 Products"></div>
    <div class="card"><img src="charts/store_sales.png" alt="Store Sales"></div>
    <div class="card"><img src="charts/category_share.png" alt="Category Share"></div>
    <div class="card"><img src="charts/top_customers.png" alt="Top 5 Customers"></div>
    <div class="card"><img src="charts/city_sales.png" alt="City Sales"></div>
  </div>
</body>
</html>"""
    HTML_PATH.write_text(html, encoding="utf-8")
    print(f"Saved charts to {CHART_DIR}/ and dashboard to {HTML_PATH}")


if __name__ == "__main__":
    generate_dashboard()
