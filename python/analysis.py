import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
CSV_PATH = BASE / "data" / "online_retail.csv"
OUT_DIR = BASE / "output"
OUT_DIR.mkdir(exist_ok=True)

# Load
df = pd.read_csv(CSV_PATH)

# Clean
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
df = df.dropna(subset=["CustomerID", "InvoiceDate", "Description"])
df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]
df = df[df["Description"].astype(str).str.strip() != ""]

# Feature engineering
df["Revenue"] = df["Quantity"] * df["UnitPrice"]
df["InvoiceMonth"] = df["InvoiceDate"].dt.to_period("M").astype(str)

# KPIs
total_revenue = df["Revenue"].sum()
total_orders = df["InvoiceNo"].nunique()
total_customers = df["CustomerID"].nunique()
aov = total_revenue / total_orders

cust_orders = df.groupby("CustomerID")["InvoiceNo"].nunique()
repeat_rate = (cust_orders >= 2).mean()

kpi_df = pd.DataFrame([{
    "total_revenue": round(total_revenue, 2),
    "total_orders": int(total_orders),
    "total_customers": int(total_customers),
    "avg_order_value": round(aov, 2),
    "repeat_rate": round(repeat_rate, 4)
}])
kpi_df.to_csv(OUT_DIR / "python_kpis.csv", index=False)
print("✅ Wrote output/python_kpis.csv")

# Chart 1: Monthly revenue
monthly = df.groupby("InvoiceMonth").agg(
    revenue=("Revenue", "sum"),
    orders=("InvoiceNo", "nunique"),
    customers=("CustomerID", "nunique"),
).reset_index()

plt.figure()
plt.plot(monthly["InvoiceMonth"], monthly["revenue"])
plt.xticks(rotation=90)
plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig(OUT_DIR / "monthly_revenue.png", bbox_inches="tight")
plt.close()
print("✅ Wrote output/monthly_revenue.png")

# Chart 2: Top 10 products
top_products = df.groupby("Description")["Revenue"].sum().sort_values(ascending=False).head(10)

plt.figure()
plt.bar(top_products.index.astype(str), top_products.values)
plt.xticks(rotation=90)
plt.title("Top 10 Products by Revenue")
plt.xlabel("Product")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig(OUT_DIR / "top_products.png", bbox_inches="tight")
plt.close()
print("✅ Wrote output/top_products.png")

# Repeat vs one-time counts
repeat_counts = pd.Series({
    "Repeat": int((cust_orders >= 2).sum()),
    "One-time": int((cust_orders < 2).sum())
}).reset_index()
repeat_counts.columns = ["customer_type", "customers"]
repeat_counts.to_csv(OUT_DIR / "repeat_breakdown_python.csv", index=False)
print("✅ Wrote output/repeat_breakdown_python.csv")
