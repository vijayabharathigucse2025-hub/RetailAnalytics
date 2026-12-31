import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

Path("reports").mkdir(exist_ok=True)
records = []
with open("results.txt", encoding="utf-8") as file:
    for line in file:
        if not line.strip():
            continue
        key, value = line.strip().split("\t", 1)
        metric, name = key.split("|", 1)
        records.append([metric, name, int(value)])

df = pd.DataFrame(records,
                  columns=["Metric", "Name", "Value"])
def get_metric(metric):
    return df[df["Metric"] == metric].copy()

stores = get_metric("STORE")
products = get_metric("PRODUCT")
categories = get_metric("CATEGORY")
hourly = get_metric("HOUR").sort_values("Name")
daily = get_metric("DAY").sort_values("Name")
total = get_metric("TOTAL")
top_stores = stores.nlargest(10, "Value")
bottom_stores = stores.nsmallest(10, "Value")
top_products = products.nlargest(10, "Value")

print("\n===== RETAIL BUSINESS SUMMARY =====")
for _, row in total.iterrows():
    print(f"{row['Name']}: {row['Value']:,}")

print("\nHighest revenue store:")
print(top_stores.head(1).to_string(index=False))
print("\nLowest revenue store:")
print(bottom_stores.head(1).to_string(index=False))
print("\nTop 10 best-selling products:")
print(top_products[["Name", "Value"]].to_string(index=False))
print("\nPeak sales hour:")
print(hourly.nlargest(1, "Value").to_string(index=False))

# Daily sales-drop alert: 10% or more
daily["Change_Percent"] = daily["Value"].pct_change() * 100
alerts = daily[daily["Change_Percent"] <= -10]
print("\n===== SALES DROP ALERTS =====")
if alerts.empty:
    print("No daily sales drop of 10% or more detected.")
else:
    for _, row in alerts.iterrows():
        print(f"ALERT: {row['Name']} - sales declined by "
              f"{abs(row['Change_Percent']):.2f}%")

# Export reports
for filename, data in [
    ("top_stores", top_stores),
    ("bottom_stores", bottom_stores),
    ("top_products", top_products),
    ("daily_sales", daily),
    ("sales_alerts", alerts)
]:
    data.to_csv(f"reports/{filename}.csv", index=False)

def create_chart(data, title, ylabel,
                 filename, kind="bar"):
    plt.figure(figsize=(10, 5))
    if kind == "line":
        plt.plot(data["Name"], data["Value"],
                 marker="o", color="#176B87")
    else:
        plt.bar(data["Name"], data["Value"],
                color="#176B87")
    plt.title(title)
    plt.ylabel(ylabel)
    plt.xticks(rotation=45, ha="right")
    plt.ticklabel_format(style="plain", axis="y")
    plt.tight_layout()
    plt.savefig("reports/" + filename, dpi=150)
    plt.close()

create_chart(top_stores, "Top 10 Stores by Revenue",
             "Revenue (INR)", "store_revenue.png")
create_chart(top_products, "Top 10 Best-Selling Products",
             "Units Sold", "top_products.png")
create_chart(categories, "Category-wise Revenue",
             "Revenue (INR)", "category_revenue.png")
create_chart(hourly, "Revenue by Hour of Day",
             "Revenue (INR)", "hourly_sales.png", "line")
create_chart(daily, "Daily Sales Performance",
             "Revenue (INR)", "daily_sales.png", "line")
print("\nAll reports generated in the reports folder.")
