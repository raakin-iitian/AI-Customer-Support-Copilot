from pathlib import Path
import json
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "orders.csv"
WAREHOUSE_DIR = ROOT / "warehouse"
OUTPUT_DIR = ROOT / "outputs"
DB_FILE = WAREHOUSE_DIR / "retail_warehouse.db"

REQUIRED = ["order_id", "order_date", "customer_id", "customer_name",
            "region", "product_id", "product_name", "category", "quantity", "unit_price"]

def extract(path=RAW_FILE):
    """Extract source records from CSV."""
    return pd.read_csv(path, dtype={"order_id": "string", "customer_id": "string", "product_id": "string"})

def transform(raw):
    """Clean source data, separate rejected rows, and calculate line revenue."""
    df = raw.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    missing_columns = [c for c in REQUIRED if c not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    for col in ["order_id", "customer_id", "customer_name", "region",
                "product_id", "product_name", "category"]:
        df[col] = df[col].astype("string").str.strip()

    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

    valid = df[REQUIRED].notna().all(axis=1)
    valid &= df["quantity"].gt(0) & df["unit_price"].ge(0)
    valid &= df[["order_id", "customer_id", "product_id"]].apply(
        lambda col: col.str.len().gt(0)
    ).all(axis=1)

    rejected = df.loc[~valid].copy()
    accepted = df.loc[valid].copy()

    before = len(accepted)
    accepted = accepted.drop_duplicates(
        subset=["order_id", "product_id"], keep="first"
    ).copy()
    duplicate_count = before - len(accepted)

    accepted["order_date"] = accepted["order_date"].dt.strftime("%Y-%m-%d")
    accepted["quantity"] = accepted["quantity"].astype(int)
    accepted["unit_price"] = accepted["unit_price"].astype(float)
    accepted["revenue"] = accepted["quantity"] * accepted["unit_price"]

    quality = {
        "source_rows": int(len(df)),
        "accepted_rows": int(len(accepted)),
        "rejected_rows": int(len(rejected)),
        "duplicate_rows_removed": int(duplicate_count),
        "quality_rule": "Required fields present; valid dates; quantity > 0; unit_price >= 0"
    }
    return accepted, rejected, quality

def load_to_warehouse(clean):
    """Load dimensions and fact rows into a local SQLite star-schema warehouse."""
    WAREHOUSE_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_FILE) as conn:
        conn.executescript("""
        PRAGMA foreign_keys = ON;
        DROP TABLE IF EXISTS fact_sales;
        DROP TABLE IF EXISTS dim_customer;
        DROP TABLE IF EXISTS dim_product;
        DROP TABLE IF EXISTS dim_date;

        CREATE TABLE dim_customer (
            customer_key INTEGER PRIMARY KEY,
            customer_id TEXT UNIQUE NOT NULL,
            customer_name TEXT NOT NULL,
            region TEXT NOT NULL
        );
        CREATE TABLE dim_product (
            product_key INTEGER PRIMARY KEY,
            product_id TEXT UNIQUE NOT NULL,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL
        );
        CREATE TABLE dim_date (
            date_key INTEGER PRIMARY KEY,
            full_date TEXT UNIQUE NOT NULL,
            year INTEGER NOT NULL,
            month INTEGER NOT NULL,
            month_name TEXT NOT NULL
        );
        CREATE TABLE fact_sales (
            sales_key INTEGER PRIMARY KEY,
            order_id TEXT NOT NULL,
            customer_key INTEGER NOT NULL,
            product_key INTEGER NOT NULL,
            date_key INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            revenue REAL NOT NULL,
            FOREIGN KEY(customer_key) REFERENCES dim_customer(customer_key),
            FOREIGN KEY(product_key) REFERENCES dim_product(product_key),
            FOREIGN KEY(date_key) REFERENCES dim_date(date_key)
        );
        """)

        customers = clean[["customer_id", "customer_name", "region"]].drop_duplicates("customer_id")
        products = clean[["product_id", "product_name", "category"]].drop_duplicates("product_id")
        dates = pd.to_datetime(clean["order_date"]).drop_duplicates().sort_values()
        date_dim = pd.DataFrame({"full_date": dates.dt.strftime("%Y-%m-%d")})
        parsed = pd.to_datetime(date_dim["full_date"])
        date_dim["year"] = parsed.dt.year
        date_dim["month"] = parsed.dt.month
        date_dim["month_name"] = parsed.dt.month_name()

        customers.to_sql("dim_customer", conn, if_exists="append", index=False)
        products.to_sql("dim_product", conn, if_exists="append", index=False)
        date_dim.to_sql("dim_date", conn, if_exists="append", index=False)

        customer_map = pd.read_sql_query("SELECT customer_key, customer_id FROM dim_customer", conn).set_index("customer_id")["customer_key"]
        product_map = pd.read_sql_query("SELECT product_key, product_id FROM dim_product", conn).set_index("product_id")["product_key"]
        date_map = pd.read_sql_query("SELECT date_key, full_date FROM dim_date", conn).set_index("full_date")["date_key"]

        fact = clean[["order_id", "customer_id", "product_id", "order_date",
                      "quantity", "unit_price", "revenue"]].copy()
        fact["customer_key"] = fact["customer_id"].map(customer_map)
        fact["product_key"] = fact["product_id"].map(product_map)
        fact["date_key"] = fact["order_date"].map(date_map)
        fact = fact[["order_id", "customer_key", "product_key", "date_key",
                     "quantity", "unit_price", "revenue"]]
        fact.to_sql("fact_sales", conn, if_exists="append", index=False)

def create_reports():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_FILE) as conn:
        monthly = pd.read_sql_query("""
            SELECT d.year, d.month, d.month_name, ROUND(SUM(f.revenue), 2) AS revenue
            FROM fact_sales f JOIN dim_date d ON f.date_key = d.date_key
            GROUP BY d.year, d.month, d.month_name ORDER BY d.year, d.month
        """, conn)
        category = pd.read_sql_query("""
            SELECT p.category, ROUND(SUM(f.revenue), 2) AS revenue
            FROM fact_sales f JOIN dim_product p ON f.product_key = p.product_key
            GROUP BY p.category ORDER BY revenue DESC
        """, conn)
        region = pd.read_sql_query("""
            SELECT c.region, ROUND(SUM(f.revenue), 2) AS revenue
            FROM fact_sales f JOIN dim_customer c ON f.customer_key = c.customer_key
            GROUP BY c.region ORDER BY revenue DESC
        """, conn)
    monthly.to_csv(OUTPUT_DIR / "monthly_revenue.csv", index=False)
    category.to_csv(OUTPUT_DIR / "category_revenue.csv", index=False)
    region.to_csv(OUTPUT_DIR / "region_revenue.csv", index=False)
    return {"monthly": monthly, "category": category, "region": region}

def run():
    raw = extract()
    clean, rejected, quality = transform(raw)
    load_to_warehouse(clean)
    reports = create_reports()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    rejected.to_csv(OUTPUT_DIR / "rejected_rows.csv", index=False)
    (OUTPUT_DIR / "data_quality_report.json").write_text(json.dumps(quality, indent=2), encoding="utf-8")
    print("ETL pipeline completed.")
    print(json.dumps(quality, indent=2))
    print("\nMonthly revenue:")
    print(reports["monthly"].to_string(index=False))
    print(f"\nWarehouse: {DB_FILE}")
    print(f"Reports: {OUTPUT_DIR}")

if __name__ == "__main__":
    run()
