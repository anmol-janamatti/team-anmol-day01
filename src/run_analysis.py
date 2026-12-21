"""Task 5: Execute all SQL business analysis queries (Member 4)."""
import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = Path("Retail_Sales_DWH.db")
SQL_PATH = Path("sql/analysis.sql")
OUT_PATH = Path("reports/sql_analysis_results.txt")
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)


def run_queries():
    conn = sqlite3.connect(DB_PATH)
    content = SQL_PATH.read_text(encoding="utf-8")
    blocks = [b.strip() for b in content.split(";") if b.strip()]

    output = ["=== SQL BUSINESS ANALYSIS RESULTS ===", ""]
    for block in blocks:
        lines = block.splitlines()
        title = lines[0].lstrip("- ").strip() if lines[0].startswith("--") else "Query"
        df = pd.read_sql_query(block, conn)
        output.append(f"## {title}")
        output.append(df.to_string(index=False))
        output.append("")

    conn.close()
    text = "\n".join(output)
    OUT_PATH.write_text(text, encoding="utf-8")
    print(text)
    print(f"Saved results to {OUT_PATH}")


if __name__ == "__main__":
    run_queries()
