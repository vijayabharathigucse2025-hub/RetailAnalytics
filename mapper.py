import sys
import csv
from datetime import datetime

reader = csv.reader(sys.stdin)
for row in reader:
    if len(row) != 8 or row[0] == "transaction_id":
        continue
    try:
        transaction_id = row[0].strip()
        store = row[1].strip()
        product = row[3].strip()
        category = row[4].strip()
        quantity = int(row[5])
        price = int(row[6])
        timestamp = datetime.strptime(
            row[7], "%Y-%m-%d %H:%M:%S"
        )
        if not all([transaction_id, store, row[2].strip(),
                    product, category]):
            continue
        if quantity <= 0 or price <= 0:
            continue

        revenue = quantity * price
        hour = timestamp.strftime("%H")
        date = timestamp.strftime("%Y-%m-%d")

        print(f"STORE|{store}\t{revenue}")
        print(f"PRODUCT|{product}\t{quantity}")
        print(f"PRODUCT_REVENUE|{product}\t{revenue}")
        print(f"CATEGORY|{category}\t{revenue}")
        print(f"HOUR|{hour}\t{revenue}")
        print(f"DAY|{date}\t{revenue}")
        print(f"TOTAL|Revenue\t{revenue}")
        print("TOTAL|Transactions\t1")
    except (ValueError, IndexError):
        continue
