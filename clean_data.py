"""
Cleaning / prep step for the ERP (SAP B1-style) dataset.
Mirrors real ERP reporting prep work: standardize master-data text,
remove duplicate transaction lines, handle missing dimension keys,
validate referential integrity across tables before loading into
the reporting layer.
"""
import pandas as pd

customers = pd.read_csv("raw_customers.csv")
items = pd.read_csv("raw_items.csv")
warehouses = pd.read_csv("raw_warehouses.csv")
orders = pd.read_csv("raw_sales_orders.csv")
order_lines = pd.read_csv("raw_sales_order_lines.csv")
inventory = pd.read_csv("raw_inventory.csv")

# 1. Standardize Region casing in customer master data
customers["Region"] = customers["Region"].str.strip().str.title()

# 2. Remove duplicate order line entries (same DocEntry + LineNum)
before_lines = len(order_lines)
order_lines = order_lines.drop_duplicates(subset=["DocEntry", "LineNum"], keep="first")
dupes_removed = before_lines - len(order_lines)

# 3. Handle missing warehouse code on order headers: re-derive it from
#    the customer's region instead of dropping the order
region_whs = dict(zip(warehouses["Region"], warehouses["WhsCode"]))
cust_region = dict(zip(customers["CardCode"], customers["Region"]))
missing_whs = orders["WhsCode"].isna().sum()
orders.loc[orders["WhsCode"].isna(), "WhsCode"] = (
    orders.loc[orders["WhsCode"].isna(), "CardCode"].map(cust_region).map(region_whs)
)

# 4. Referential integrity check: drop order lines pointing to an
#    order/item that doesn't exist in the master tables (none expected,
#    but validated rather than assumed)
valid_orders = set(orders["DocEntry"])
valid_items = set(items["ItemCode"])
before_ref = len(order_lines)
order_lines = order_lines[
    order_lines["DocEntry"].isin(valid_orders) & order_lines["ItemCode"].isin(valid_items)
]
ref_dropped = before_ref - len(order_lines)

customers.to_csv("customers_clean.csv", index=False)
items.to_csv("items_clean.csv", index=False)
warehouses.to_csv("warehouses_clean.csv", index=False)
orders.to_csv("orders_clean.csv", index=False)
order_lines.to_csv("order_lines_clean.csv", index=False)
inventory.to_csv("inventory_clean.csv", index=False)

print(f"Duplicate order lines removed: {dupes_removed}")
print(f"Order headers with missing warehouse re-derived: {missing_whs}")
print(f"Order lines dropped for failed referential integrity: {ref_dropped}")
print(f"Final orders: {len(orders):,} | order_lines: {len(order_lines):,}")
