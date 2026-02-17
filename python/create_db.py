import sqlite3
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
CSV_PATH = BASE / "data" / "online_retail.csv"
DB_PATH = BASE / "data" / "online_retail.sqlite"

df = pd.read_csv(CSV_PATH)

# Parse dates safely
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")

# Save raw table
conn = sqlite3.connect(DB_PATH)
df.to_sql("online_retail_raw", conn, if_exists="replace", index=False)

# Create a cleaned view (so SQL stays simple and consistent)
conn.execute("DROP VIEW IF EXISTS online_retail_clean;")
conn.execute("""
CREATE VIEW online_retail_clean AS
SELECT
  InvoiceNo,
  StockCode,
  Description,
  Quantity,
  InvoiceDate,
  UnitPrice,
  CustomerID,
  Country,
  (Quantity * UnitPrice) AS Revenue,
  substr(InvoiceDate, 1, 7) AS InvoiceMonth
FROM online_retail_raw
WHERE
  CustomerID IS NOT NULL
  AND InvoiceDate IS NOT NULL
  AND Quantity > 0
  AND UnitPrice > 0
  AND Description IS NOT NULL
  AND TRIM(Description) <> '';
""")

conn.commit()
conn.close()

print(f"✅ SQLite DB created at: {DB_PATH}")
print("✅ Use table/view: online_retail_clean")
