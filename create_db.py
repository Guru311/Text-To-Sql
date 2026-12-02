import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).with_name("sales.db")


def create_database() -> None:
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT,
                city TEXT
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL REFERENCES customers(id),
                product TEXT NOT NULL,
                amount REAL NOT NULL,
                order_date TEXT NOT NULL
            );

            INSERT OR REPLACE INTO customers (id, name, email, city) VALUES
                (1, 'Aarav Sharma', 'aarav.sharma@example.in', 'Mumbai'),
                (2, 'Ananya Verma', 'ananya.verma@example.in', 'Delhi'),
                (3, 'Rohan Rao', 'rohan.rao@example.in', 'Bangalore'),
                (4, 'Priya Iyer', 'priya.iyer@example.in', 'Chennai'),
                (5, 'Kabir Reddy', 'kabir.reddy@example.in', 'Hyderabad');

            INSERT OR REPLACE INTO orders (id, customer_id, product, amount, order_date) VALUES
                (1, 1, 'Laptop', 64999, '2026-01-15'),
                (2, 1, 'Phone', 32999, '2026-02-02'),
                (3, 2, 'Tablet', 24999, '2026-02-10'),
                (4, 2, 'Laptop', 72999, '2026-02-18'),
                (5, 3, 'Phone', 45999, '2026-03-05'),
                (6, 3, 'Tablet', 18999, '2026-03-12'),
                (7, 4, 'Laptop', 58999, '2026-03-20'),
                (8, 4, 'Phone', 27999, '2026-04-02'),
                (9, 5, 'Tablet', 31999, '2026-04-11'),
                (10, 5, 'Laptop', 84999, '2026-04-19');
            """
        )
    print("Database ready: sales.db")


if __name__ == "__main__":
    create_database()
