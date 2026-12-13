# Clean Order and Customer Data

A reproducible data-cleaning project using **pandas** and **NumPy**. It loads two raw files (CSV and JSON), inspects and cleans them, joins customer information to orders, summarises paid revenue by city, and saves charts and reports.

## Repository structure

```text
clean-data-project/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/
│   │   ├── orders.csv
│   │   └── customers.json
│   └── cleaned/
│       ├── cleaned_orders_customers.csv
│       └── city_summary.csv
├── reports/
│   ├── orders_quality_report.csv
│   ├── join_check.csv
│   └── missing_values_report.csv
├── charts/
│   ├── orders_by_city.png
│   └── payment_status_bar.png
└── src/
    └── clean_data.py
```

## What the project does

- Loads `orders.csv` with `pd.read_csv()` and `customers.json` with `pd.read_json()`.
- Checks dataset shape, columns, data types, and missing values.
- Standardises text fields such as city, status, and payment mode.
- Converts rupee-formatted order amounts into numeric values.
- Marks negative amounts as missing rather than counting them as revenue.
- Converts order dates to datetime.
- Joins orders and customers using `customer_id`.
- Checks matched and unmatched join rows.
- Groups paid orders by city and calculates order count, total revenue, average order value, and maximum order value.
- Saves cleaned data, summary CSVs, quality reports, and charts.
- Leaves all original files in `data/raw/` unchanged.

## Install and run

Python 3.9 or newer is recommended.

```bash
python -m venv .venv
```

Activate the environment:

**Windows**
```bash
.venv\Scripts\activate
```

**macOS/Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the project from the repository root:

```bash
python src/clean_data.py
```

Then inspect:
- `data/cleaned/` for cleaned CSV files
- `charts/` for PNG charts
- `reports/` for quality and join reports

