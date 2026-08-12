import sqlite3, pandas as pd

tables = {
    "customers": "customers_clean.csv",
    "items": "items_clean.csv",
    "warehouses": "warehouses_clean.csv",
    "orders": "orders_clean.csv",
    "order_lines": "order_lines_clean.csv",
    "inventory": "inventory_clean.csv",
}

conn = sqlite3.connect(":memory:")
for name, path in tables.items():
    df = pd.read_csv(path)
    df.to_sql(name, conn, index=False, if_exists="replace")

sql_text = open("analysis.sql").read()
raw_statements = [s.strip() for s in sql_text.split(";")]
queries = [s for s in raw_statements if "SELECT" in s.upper()]

titles = [
    "1. Revenue by region and customer group",
    "2. Top 10 items by revenue",
    "3. ABC analysis (Pareto revenue classification)",
    "4. Low-stock alerts by warehouse",
    "5. Avg fulfillment lag by warehouse",
    "6. Monthly revenue trend",
    "7. Cancellation rate by customer group",
]

results = {}
for title, q in zip(titles, queries):
    res = pd.read_sql_query(q, conn)
    results[title] = res

for title, res in results.items():
    print("="*70)
    print(title)
    print(res.to_string(index=False))
    print()

results["1. Revenue by region and customer group"].to_csv("result_revenue_by_region.csv", index=False)
results["3. ABC analysis (Pareto revenue classification)"].to_csv("result_abc_analysis.csv", index=False)
results["4. Low-stock alerts by warehouse"].to_csv("result_low_stock.csv", index=False)
results["6. Monthly revenue trend"].to_csv("result_monthly_trend.csv", index=False)
