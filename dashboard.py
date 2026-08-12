import pandas as pd
import matplotlib.pyplot as plt

monthly = pd.read_csv("result_monthly_trend.csv")
abc = pd.read_csv("result_abc_analysis.csv")
low_stock = pd.read_csv("result_low_stock.csv")
region_rev = pd.read_csv("result_revenue_by_region.csv")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("ERP Sales & Inventory Analytics Dashboard", fontsize=18, fontweight="bold", y=0.98)

# Panel 1: Monthly revenue trend
axes[0,0].plot(monthly["order_month"], monthly["revenue"]/1e6, marker="o", color="#2563eb")
axes[0,0].set_title("Monthly Revenue Trend (₹ Millions)", fontweight="bold")
axes[0,0].tick_params(axis='x', rotation=45)
axes[0,0].set_ylabel("Revenue (₹M)")

# Panel 2: ABC classification (Pareto)
abc_counts = abc["abc_class"].value_counts().reindex(["A","B","C"])
abc_revenue = abc.groupby("abc_class")["revenue"].sum().reindex(["A","B","C"])
colors = ["#16a34a","#f59e0b","#dc2626"]
axes[0,1].bar(abc_counts.index, abc_counts.values, color=colors)
axes[0,1].set_title("ABC Item Classification (Item Count)", fontweight="bold")
axes[0,1].set_ylabel("# of Items")
for i, (cls, cnt) in enumerate(abc_counts.items()):
    pct = 100*abc_revenue[cls]/abc_revenue.sum()
    axes[0,1].text(i, cnt+0.5, f"{pct:.0f}% of revenue", ha="center", fontsize=9)

# Panel 3: Revenue by region
region_totals = region_rev.groupby("Region")["total_revenue"].sum().sort_values(ascending=True)
axes[1,0].barh(region_totals.index, region_totals.values/1e6, color="#7c3aed")
axes[1,0].set_title("Revenue by Region (₹ Millions)", fontweight="bold")
axes[1,0].set_xlabel("Revenue (₹M)")

# Panel 4: Top 10 low-stock items (units short)
top_low = low_stock.nlargest(10, "units_short")
axes[1,1].barh(top_low["ItemName"], top_low["units_short"], color="#dc2626")
axes[1,1].set_title("Top 10 Low-Stock Items (Units Short)", fontweight="bold")
axes[1,1].set_xlabel("Units Below Reorder Level")
axes[1,1].invert_yaxis()
axes[1,1].tick_params(axis='y', labelsize=8)

plt.tight_layout(rect=[0,0,1,0.96])
plt.savefig("dashboard.png", dpi=150, bbox_inches="tight")
print("Dashboard saved")
