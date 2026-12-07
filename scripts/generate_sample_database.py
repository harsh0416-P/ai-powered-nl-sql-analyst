import sqlite3
import random
from pathlib import Path

random.seed(42)

ROOT = Path(__file__).resolve().parents[1]

products = [
    ("Laptop", "Electronics", 45000, 85000),
    ("Mobile", "Electronics", 12000, 45000),
    ("Tablet", "Electronics", 15000, 40000),
    ("Chair", "Furniture", 3000, 12000),
    ("Table", "Furniture", 8000, 25000),
    ("Desk", "Furniture", 10000, 30000),
    ("Headphones", "Electronics", 1000, 8000),
    ("Sofa", "Furniture", 15000, 50000)
]

cities = [
    "Bengaluru", "Mumbai", "Delhi",
    "Chennai", "Pune", "Hyderabad",
    "Ahmedabad", "Kolkata"
]

records = []

for i in range(1000):
    product, category, low, high = random.choice(products)

    records.append((
        f"Customer-{random.randint(1, 300):04d}",
        product,
        category,
        random.randint(low, high),
        random.choice(cities),
        random.randint(1, 10)
    ))

folders = [
    "week-6-day-1-vanna",
    "week-6-day-5-nl-sql-dashboard",
    "week-7-day-4-vanna-integration"
]

for folder in folders:
    data_dir = ROOT / folder / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    db_path = data_dir / "sales.db"

    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT,
                product TEXT,
                category TEXT,
                amount REAL,
                city TEXT,
                quantity INTEGER
            )
        """)

        conn.execute("DELETE FROM sales")

        conn.executemany("""
            INSERT INTO sales
            (customer_name, product, category,
             amount, city, quantity)
            VALUES (?, ?, ?, ?, ?, ?)
        """, records)

        count = conn.execute(
            "SELECT COUNT(*) FROM sales"
        ).fetchone()[0]

        print(f"Database: {db_path}")
        print(f"Records: {count}")

print("Synthetic databases generated successfully.")
