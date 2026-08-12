"""
Generates a realistic synthetic ERP dataset modeled on SAP Business One's
table structure (Business Partners, Items, Sales Orders/Lines, Inventory)
so the SQL joins and analysis mirror real SAP B1 / SAP HANA reporting work.
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(7)

# ---- Master data: Business Partners (OCRD-style) ----
REGIONS = ["North", "South", "East", "West", "Central"]
CUST_GROUPS = ["Retail", "Wholesale", "Distributor", "Online"]
N_CUSTOMERS = 120

customers = pd.DataFrame({
    "CardCode": [f"C{str(i).zfill(5)}" for i in range(1, N_CUSTOMERS+1)],
    "CardName": [f"Customer {i}" for i in range(1, N_CUSTOMERS+1)],
    "Region": np.random.choice(REGIONS, N_CUSTOMERS, p=[0.25,0.2,0.2,0.2,0.15]),
    "CustomerGroup": np.random.choice(CUST_GROUPS, N_CUSTOMERS, p=[0.4,0.3,0.15,0.15]),
})

# ---- Master data: Items (OITM-style) ----
CATEGORIES = {
    "Industrial Pumps": (8000, 22000),
    "Valves & Fittings": (500, 4500),
    "Electrical Components": (200, 3000),
    "Safety Equipment": (150, 2000),
    "Spare Parts": (100, 1800),
}
N_ITEMS = 60
item_rows = []
cat_list = list(CATEGORIES.keys())
for i in range(1, N_ITEMS+1):
    cat = np.random.choice(cat_list)
    low, high = CATEGORIES[cat]
    price = round(np.random.uniform(low, high), 2)
    cost = round(price * np.random.uniform(0.55, 0.75), 2)
    item_rows.append([f"ITM{str(i).zfill(4)}", f"{cat} Model-{i}", cat, price, cost])
items = pd.DataFrame(item_rows, columns=["ItemCode","ItemName","Category","UnitPrice","UnitCost"])

# ---- Master data: Warehouses (OWHS-style) ----
warehouses = pd.DataFrame({
    "WhsCode": ["WH-N","WH-S","WH-E","WH-W","WH-C"],
    "WhsName": ["North DC","South DC","East DC","West DC","Central DC"],
    "Region": REGIONS,
})

# ---- Transactional: Sales Order headers + lines (ORDR/RDR1-style) ----
START_DATE = datetime(2025, 1, 1)
N_ORDERS = 4200
STATUSES = ["Closed", "Open", "Cancelled"]

order_rows = []
line_rows = []
doc_entry = 90001

region_to_whs = dict(zip(warehouses.Region, warehouses.WhsCode))

for i in range(N_ORDERS):
    cust = customers.sample(1).iloc[0]
    order_date = START_DATE + timedelta(days=int(np.random.uniform(0, 395)))
    whs = region_to_whs[cust["Region"]]
    status = np.random.choice(STATUSES, p=[0.78, 0.14, 0.08])

    # delivery lag: closed orders have a real fulfillment lag; open/cancelled don't
    lag_days = None
    if status == "Closed":
        lag_days = int(np.clip(np.random.gamma(2.2, 1.6), 1, 21))

    order_rows.append([doc_entry, cust["CardCode"], order_date.strftime("%Y-%m-%d"),
                        whs, status, lag_days])

    n_lines = np.random.randint(1, 6)
    chosen_items = items.sample(n_lines)
    for line_num, (_, item) in enumerate(chosen_items.iterrows(), start=1):
        qty = int(np.random.gamma(2.0, 4.0)) + 1
        unit_price = item["UnitPrice"] * np.random.uniform(0.95, 1.05)  # slight negotiated variance
        line_total = round(qty * unit_price, 2)
        line_rows.append([doc_entry, line_num, item["ItemCode"], qty,
                           round(unit_price, 2), line_total])

    doc_entry += 1

orders = pd.DataFrame(order_rows, columns=["DocEntry","CardCode","DocDate","WhsCode","Status","FulfillmentLagDays"])
order_lines = pd.DataFrame(line_rows, columns=["DocEntry","LineNum","ItemCode","Quantity","UnitPrice","LineTotal"])

# ---- Transactional: Inventory snapshot (OITW-style) ----
inv_rows = []
for _, item in items.iterrows():
    for _, whs in warehouses.iterrows():
        on_hand = int(np.random.gamma(3.0, 25))
        reorder_level = int(np.random.uniform(20, 60))
        inv_rows.append([item["ItemCode"], whs["WhsCode"], on_hand, reorder_level])
inventory = pd.DataFrame(inv_rows, columns=["ItemCode","WhsCode","OnHandQty","ReorderLevel"])

# ---- Inject realistic messiness (this is the "SAP query modification /
#      data cleaning" story) ----
messy_idx = customers.sample(frac=0.05, random_state=1).index
customers.loc[messy_idx, "Region"] = customers.loc[messy_idx, "Region"].str.upper()
dup_lines = order_lines.sample(frac=0.01, random_state=2)
order_lines = pd.concat([order_lines, dup_lines], ignore_index=True)
null_idx = orders.sample(frac=0.02, random_state=3).index
orders.loc[null_idx, "WhsCode"] = None

customers.to_csv("raw_customers.csv", index=False)
items.to_csv("raw_items.csv", index=False)
warehouses.to_csv("raw_warehouses.csv", index=False)
orders.to_csv("raw_sales_orders.csv", index=False)
order_lines.to_csv("raw_sales_order_lines.csv", index=False)
inventory.to_csv("raw_inventory.csv", index=False)

print("customers:", len(customers))
print("items:", len(items))
print("warehouses:", len(warehouses))
print("orders:", len(orders))
print("order_lines:", len(order_lines))
print("inventory:", len(inventory))
