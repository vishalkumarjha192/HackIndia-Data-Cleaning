from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEANED = ROOT / "data" / "cleaned"
CHARTS = ROOT / "charts"
REPORTS = ROOT / "reports"

for folder in (CLEANED, CHARTS, REPORTS):
    folder.mkdir(parents=True, exist_ok=True)

# Load the original files. Never overwrite files in data/raw/.
orders = pd.read_csv(RAW / "orders.csv")
customers = pd.read_json(RAW / "customers.json")

print("Raw orders:", orders.shape)
print("Raw customers:", customers.shape)
print("Order columns:", orders.columns.tolist())

# Inspect data quality before cleaning.
quality = pd.DataFrame({
    "column": orders.columns,
    "missing_values": [orders[col].isna().sum() for col in orders.columns],
    "data_type": [str(orders[col].dtype) for col in orders.columns],
})
quality.to_csv(REPORTS / "orders_quality_report.csv", index=False)

# Clean orders.
orders.columns = orders.columns.str.strip().str.lower()
orders["status"] = orders["status"].astype("string").str.strip().str.lower()
orders["payment_mode"] = orders["payment_mode"].astype("string").str.strip().str.upper()
orders["city"] = orders["city"].astype("string").str.strip().str.title()
orders["city"] = orders["city"].fillna("Unknown")
orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")

# Remove currency symbols/commas and convert amount to numeric.
orders["amount"] = (
    orders["amount"].astype("string")
    .str.replace("₹", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
)
orders["amount"] = pd.to_numeric(orders["amount"], errors="coerce")

# Invalid negative amounts become missing; do not count them as revenue.
orders.loc[orders["amount"] < 0, "amount"] = np.nan

# Clean customer fields.
customers.columns = customers.columns.str.strip().str.lower()
customers["customer_id"] = customers["customer_id"].astype("string").str.strip()
customers["name"] = customers["name"].astype("string").str.strip()
customers["city"] = customers["city"].astype("string").str.strip().str.title()
customers["email"] = customers["email"].replace("", pd.NA)

# Match key types before joining.
orders["customer_id"] = orders["customer_id"].astype("string").str.strip()

# Join orders to customer details and check join results.
merged = orders.merge(
    customers,
    on="customer_id",
    how="left",
    suffixes=("_order", "_customer"),
    indicator=True,
    validate="many_to_one",
)
merged["_merge"].value_counts().rename_axis("join_result").reset_index(
    name="row_count"
).to_csv(REPORTS / "join_check.csv", index=False)

# Prefer the customer master city where available; otherwise use order city.
merged["city"] = merged["city_customer"].fillna(merged["city_order"]).fillna("Unknown")
merged = merged.drop(columns=["city_order", "city_customer", "_merge"])

# Export the cleaned joined detail.
merged.to_csv(CLEANED / "cleaned_orders_customers.csv", index=False)

# Summarise successful paid orders by city.
valid_paid = merged.loc[
    (merged["status"] == "paid")
    & (merged["amount"].notna())
].copy()

city_summary = (
    valid_paid.groupby("city")
    .agg(
        orders_count=("order_id", "nunique"),
        total_revenue=("amount", "sum"),
        avg_order_value=("amount", "mean"),
        max_order_value=("amount", "max"),
    )
    .reset_index()
    .sort_values("total_revenue", ascending=False)
)
city_summary.to_csv(CLEANED / "city_summary.csv", index=False)

# Missing-value report for the joined data.
merged.isna().sum().sort_values(ascending=False).rename_axis("column").reset_index(name="missing_count").to_csv(REPORTS / "missing_values_report.csv", index=False)

# Chart 1: paid revenue by city.
if not city_summary.empty:
    ax = city_summary.set_index("city")["total_revenue"].plot(
        kind="bar", title="Paid Revenue by City", figsize=(8, 5)
    )
    ax.set_xlabel("City")
    ax.set_ylabel("Revenue (INR)")
    plt.tight_layout()
    plt.savefig(CHARTS / "orders_by_city.png", dpi=160)
    plt.close()

# Chart 2: order status counts.
status_counts = merged["status"].value_counts()
ax = status_counts.plot(kind="bar", title="Orders by Payment Status", figsize=(7, 5))
ax.set_xlabel("Status")
ax.set_ylabel("Number of orders")
plt.tight_layout()
plt.savefig(CHARTS / "payment_status_bar.png", dpi=160)
plt.close()

# Chart 3: fee/amount versus a second available numeric field is not available
# in this dataset, so the project uses two relevant categorical summaries instead.

print("\nCity summary:")
print(city_summary.to_string(index=False))
print("\nDone. See data/cleaned/, charts/, and reports/.")
