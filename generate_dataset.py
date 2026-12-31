import csv
import random
from datetime import datetime, timedelta

random.seed(42)
products = [
    ("P001", "Laptop", "Electronics", 45000),
    ("P002", "Mobile", "Electronics", 18000),
    ("P003", "Headphones", "Electronics", 1500),
    ("P004", "Television", "Electronics", 32000),
    ("P005", "Keyboard", "Electronics", 1200),
    ("P006", "Rice", "Grocery", 650),
    ("P007", "Milk", "Grocery", 60),
    ("P008", "Bread", "Grocery", 45),
    ("P009", "Sugar", "Grocery", 55),
    ("P010", "Cooking Oil", "Grocery", 150),
    ("P011", "Shirt", "Clothing", 900),
    ("P012", "Jeans", "Clothing", 1500),
    ("P013", "Shoes", "Clothing", 2200),
    ("P014", "T-Shirt", "Clothing", 600),
    ("P015", "Chair", "Furniture", 2500),
    ("P016", "Table", "Furniture", 5000),
    ("P017", "Sofa", "Furniture", 22000),
    ("P018", "Mixer", "Appliances", 3500),
    ("P019", "Fan", "Appliances", 2000),
    ("P020", "Refrigerator", "Appliances", 28000)
]

start_date = datetime(2026, 12, 1)
with open("retail_sales.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow([
        "transaction_id", "store_id", "product_id",
        "product_name", "category", "quantity",
        "unit_price", "timestamp"
    ])
    for i in range(1, 100001):
        store = f"S{random.randint(1, 200):03d}"
        pid, name, category, price = random.choice(products)
        quantity = random.randint(1, 5)
        timestamp = start_date + timedelta(
            seconds=random.randint(0, 7 * 86400 - 1)
        )
        writer.writerow([
            f"TXN{i:06d}", store, pid, name, category,
            quantity, price,
            timestamp.strftime("%Y-%m-%d %H:%M:%S")
        ])

print("Dataset generated successfully: 100000 records")
