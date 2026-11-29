# Retail Sales ETL & Analytics Pipeline

A beginner-friendly Data Engineering project that extracts raw retail order data from CSV, cleans and validates it with Python and Pandas, loads it into a SQLite analytics warehouse, and produces reporting tables.

## Pipeline
1. **Extract** — read raw CSV files from `data/raw/`.
2. **Transform** — normalize text, parse dates, convert numeric fields, remove duplicate order-line records, and validate required fields.
3. **Load** — create a small dimensional warehouse in SQLite (`dim_customer`, `dim_product`, `dim_date`, `fact_sales`).
4. **Report** — generate revenue by month, product category, and region as CSV files.

## Stack
Python 3.10+, Pandas, SQLite, CSV, SQL.

## Run locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_pipeline.py
```

The pipeline reads the included sample dataset and writes:
- `warehouse/retail_warehouse.db`
- `outputs/monthly_revenue.csv`
- `outputs/category_revenue.csv`
- `outputs/region_revenue.csv`
- `outputs/data_quality_report.json`

## Data quality checks
- Required values: order ID, order date, customer ID, product ID, quantity, and unit price
- Valid date and numeric fields
- Positive quantity and non-negative unit price
- Duplicate order-line detection
- Invalid rows are written to `outputs/rejected_rows.csv` for review rather than silently loaded

## Warehouse model
- `dim_customer`: customer attributes
- `dim_product`: product and category attributes
- `dim_date`: calendar attributes
- `fact_sales`: order-line measures and dimension keys

## Notes
This repository contains synthetic demonstration data only. It is a local batch ETL demonstration, not a production cloud pipeline or a live enterprise data platform. Run it locally and inspect the generated database and reports before describing it as completed work. For production use, add orchestration, incremental loading, logging/monitoring, secrets management, tests, and a cloud warehouse.
