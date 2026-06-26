import sqlite3
import random
from datetime import datetime, timedelta

random.seed(42)

DB_PATH = "data/database.db"

def create_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Read and execute schema
    with open("data/schema.sql", "r") as f:
        cursor.executescript(f.read())

    # Sample data
    regions = ["North", "South", "East", "West"]
    categories = ["Electronics", "Clothing", "Books"]
    
    products = [
        (1, "Laptop Pro 15", "Electronics", 999.99, 50),
        (2, "Wireless Headphones", "Electronics", 149.99, 100),
        (3, "Smartphone X12", "Electronics", 799.99, 75),
        (4, "Smart Watch", "Electronics", 299.99, 60),
        (5, "Bluetooth Speaker", "Electronics", 79.99, 120),
        (6, "Winter Jacket", "Clothing", 89.99, 80),
        (7, "Running Shoes", "Clothing", 119.99, 90),
        (8, "Denim Jeans", "Clothing", 59.99, 150),
        (9, "Cotton T-Shirt", "Clothing", 24.99, 200),
        (10, "Sports Hoodie", "Clothing", 49.99, 100),
        (11, "Python Programming", "Books", 39.99, 200),
        (12, "Machine Learning Guide", "Books", 44.99, 150),
        (13, "Data Science Handbook", "Books", 49.99, 100),
        (14, "AI Fundamentals", "Books", 34.99, 175),
        (15, "Deep Learning Book", "Books", 54.99, 80),
    ]

    cursor.executemany(
        "INSERT OR IGNORE INTO products VALUES (?,?,?,?,?)", products
    )

    # Generate 50 customers
    names = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace",
             "Henry", "Iris", "Jack", "Karen", "Leo", "Mia", "Noah", "Olivia",
             "Paul", "Quinn", "Rachel", "Sam", "Tina", "Uma", "Victor",
             "Wendy", "Xavier", "Yara", "Zack", "Anna", "Ben", "Clara", "David",
             "Elena", "Felix", "Gina", "Hugo", "Isla", "James", "Kate", "Liam",
             "Maya", "Nick", "Ora", "Peter", "Rosa", "Sean", "Tara", "Uri",
             "Vera", "Will", "Xena", "Yuri"]

    customers = []
    for i, name in enumerate(names, 1):
        age = random.randint(18, 70)
        region = random.choice(regions)
        is_member = random.choice([0, 1])
        join_date = (datetime(2020, 1, 1) + timedelta(days=random.randint(0, 1000))).strftime("%Y-%m-%d")
        customers.append((i, name, f"{name.lower()}@email.com", age, region, is_member, join_date))

    cursor.executemany(
        "INSERT OR IGNORE INTO customers VALUES (?,?,?,?,?,?,?)", customers
    )

    # Generate 100 orders
    discounts = [0, 5, 10, 15, 20]
    statuses = ["completed", "completed", "completed", "returned"]
    
    orders = []
    order_items = []
    item_id = 1

    for order_id in range(1, 101):
        customer_id = random.randint(1, 50)
        days_ago = random.randint(1, 365)
        order_date = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")
        discount_pct = random.choice(discounts)
        returned = 1 if random.random() < 0.15 else 0
        status = "returned" if returned else "completed"

        # 1-3 items per order
        num_items = random.randint(1, 3)
        total = 0
        for _ in range(num_items):
            product = random.choice(products)
            quantity = random.randint(1, 3)
            unit_price = product[3] * (1 - discount_pct / 100)
            total += unit_price * quantity
            order_items.append((item_id, order_id, product[0], quantity, round(unit_price, 2)))
            item_id += 1

        orders.append((order_id, customer_id, order_date, round(total, 2), discount_pct, status, returned))

    cursor.executemany(
        "INSERT OR IGNORE INTO orders VALUES (?,?,?,?,?,?,?)", orders
    )
    cursor.executemany(
        "INSERT OR IGNORE INTO order_items VALUES (?,?,?,?,?)", order_items
    )

    conn.commit()
    conn.close()
    print(f"Database created successfully at {DB_PATH}")
    print(f"  - {len(products)} products")
    print(f"  - {len(customers)} customers")
    print(f"  - {len(orders)} orders")
    print(f"  - {len(order_items)} order items")

if __name__ == "__main__":
    create_database()