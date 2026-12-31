# Retail Big Data Analytics Using Hadoop and MapReduce

End-to-end batch analytics pipeline (Big Data Analytics – Unit I, Use Case 1) that generates 100,000 retail POS transactions, ingests them into **HDFS**, aggregates revenue and sales metrics via **Hadoop Streaming MapReduce** (Python), and produces business intelligence charts and CSV reports.

## Project Structure

```text
RetailAnalytics/
├── generate_dataset.py     # Generates 100,000 synthetic POS transactions (seed=42)
├── mapper.py               # Validates rows and emits key-value pairs
├── reducer.py              # Aggregates values per key
├── dashboard.py            # Generates 5 PNG charts & 5 CSV reports
├── results.txt             # Aggregated MapReduce output
├── reports/
│   ├── store_revenue.png
│   ├── top_products.png
│   ├── category_revenue.png
│   ├── hourly_sales.png
│   ├── daily_sales.png
│   ├── top_stores.csv
│   ├── bottom_stores.csv
│   ├── top_products.csv
│   ├── daily_sales.csv
│   └── sales_alerts.csv
├── RetailAnalytics_HDFS_Links.docx
├── README.md
└── .gitignore
```

## Key Verified Results

| Metric | Result |
| :--- | :--- |
| Total Transactions | `100,000` |
| Total Revenue (INR) | `2,497,708,920` (`INR 249.77 crore`) |
| Highest Revenue Store | `S155` – INR `16,111,050` |
| Lowest Revenue Store | `S106` – INR `9,444,410` |
| Best-Selling Product | `Headphones` – `15,485` units |
| Peak Sales Hour | `00:00–00:59` – INR `112,317,175` |
| Daily Sales-Drop Alerts (≥ 10%) | None detected (largest dip: `-1.50%` on `2026-12-06`) |
| HDFS Block Demo (`1 MiB` block size) | `7` blocks (`6 × 1,048,576 B` + `1 × 205,499 B`), `HEALTHY` |

## Category Revenue Breakdown

- **Electronics**: INR `1,466,622,300` (`58.72%`)
- **Appliances**: INR `504,524,000` (`20.20%`)
- **Furniture**: INR `434,452,500` (`17.39%`)
- **Clothing**: INR `77,560,600` (`3.11%`)
- **Grocery**: INR `14,549,520` (`0.58%`)

## How to Run

### 1. Generate dataset & test locally
```bash
python3 generate_dataset.py
head -n 11 retail_sales.csv | python3 mapper.py | sort | python3 reducer.py | grep "^TOTAL|"
```

### 2. Upload to HDFS & run Hadoop Streaming MapReduce
```bash
hdfs dfs -mkdir -p /retail/input
hdfs dfs -put -f retail_sales.csv /retail/input/

FS=$(hdfs getconf -confKey fs.defaultFS)
JAR=$(ls "$HADOOP_HOME"/share/hadoop/tools/lib/hadoop-streaming-*.jar | head -n 1)
OUTPUT="/retail/output-$(date +%Y%m%d-%H%M%S)"

hadoop jar "$JAR" \
  -D mapreduce.framework.name=local \
  -D fs.defaultFS="$FS" \
  -D mapreduce.job.reduces=1 \
  -files mapper.py,reducer.py \
  -input /retail/input/retail_sales.csv \
  -output "$OUTPUT" \
  -mapper "python3 mapper.py" \
  -reducer "python3 reducer.py"

hdfs dfs -get -f "$OUTPUT/part-00000" results.txt
```

### 3. Generate BI dashboard & charts
```bash
python3 -m pip install pandas matplotlib
python3 dashboard.py
```

### 4. Demonstrate HDFS block splitting (`1 MiB`) & replication
```bash
hdfs dfs -mkdir -p /retail/blockdemo
hdfs dfs -D dfs.blocksize=1048576 -put -f retail_sales.csv /retail/blockdemo/
hdfs dfs -setrep -w 1 /retail/blockdemo/retail_sales.csv
hdfs fsck /retail/blockdemo/retail_sales.csv -files -blocks -locations
```

## HDFS Web UI

Open `http://localhost:9870/explorer.html#/retail` while HDFS is running.
