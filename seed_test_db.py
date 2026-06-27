"""
seed_test_db.py
Creates local SQLite test databases with sample data.
Run once: python seed_test_db.py
"""

import sqlite3
import random
from datetime import datetime, timedelta


def create_db(path: str, row_multiplier: float = 1.0):
    conn = sqlite3.connect(path)
    cur = conn.cursor()

    # users
    cur.execute("DROP TABLE IF EXISTS users")
    cur.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, created_at TEXT)")
    user_count = int(1000 * row_multiplier)
    cur.executemany("INSERT INTO users VALUES (?, ?, ?, ?)", [
        (i, f"User {i}", f"user{i}@example.com" if i % 20 != 0 else None,
         (datetime(2024, 1, 1) + timedelta(days=i % 365)).isoformat())
        for i in range(1, user_count + 1)
    ])

    # orders
    cur.execute("DROP TABLE IF EXISTS orders")
    cur.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, amount REAL, status TEXT, created_at TEXT)")
    order_count = int(5000 * row_multiplier)
    statuses = ["COMPLETED", "PENDING", "FAILED", "REFUNDED"]
    cur.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", [
        (i, random.randint(1, 1000), round(random.uniform(10.0, 5000.0), 2),
         random.choice(statuses), (datetime(2024, 1, 1) + timedelta(hours=i)).isoformat())
        for i in range(1, order_count + 1)
    ])

    # transactions (intentional ~4% shortfall in reporting)
    cur.execute("DROP TABLE IF EXISTS transactions")
    cur.execute("CREATE TABLE transactions (id INTEGER PRIMARY KEY, order_id INTEGER, amount REAL, type TEXT, created_at TEXT)")
    txn_count = int(4800 * row_multiplier)
    txn_types = ["DEBIT", "CREDIT", "REFUND"]
    cur.executemany("INSERT INTO transactions VALUES (?, ?, ?, ?, ?)", [
        (i, random.randint(1, 5000), round(random.uniform(10.0, 5000.0), 2),
         random.choice(txn_types), (datetime(2024, 1, 1) + timedelta(hours=i)).isoformat())
        for i in range(1, txn_count + 1)
    ])

    conn.commit()
    conn.close()
    print(f"✅ {path}: {user_count} users, {order_count} orders, {txn_count} transactions")


if __name__ == "__main__":
    create_db("source.db", row_multiplier=1.0)
    create_db("reporting.db", row_multiplier=0.95)
    print("\nDone! Run: streamlit run app.py")
