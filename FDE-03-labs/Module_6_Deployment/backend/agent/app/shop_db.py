"""Builds the shop's database, data/shop.db: 10 customers, 17 orders and an empty actions log.

Module 6 adds one column to Module 5's orders: delivery_date (the day it was delivered, or the day it is
expected), so the agent can answer "when will it arrive?" and apply the returns window.

Run it once before the lab, and again whenever you want the demo back to a known state:
    python shop_db.py
"""

import json
import os
import sqlite3
from datetime import datetime, timedelta, timezone

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "shop.db")

USERS = [
    ("hannah.m@school.edu", "Hannah M", True, 94),
    ("charlie.d@webmail.com", "Charlie D", True, 88),
    ("julia.child@kitchen.com", "Julia Child", True, 75),
    ("evan.g@bizcorp.com", "Evan G", True, 56),
    ("alice.jones@example.com", "Alice Jones", False, 42),
    ("ian.malcolm@chaos.com", "Ian Malcolm", False, 31),
    ("diana.prince@hero.net", "Diana Prince", False, 23),
    ("george.j@jungle.com", "George J", False, 19),
    ("bob.smith@techmail.com", "Bob Smith", False, 15),
    ("fiona.shrek@swamp.com", "Fiona Shrek", False, 12),
]

# (email, address, status, product, qty, unit price, how long ago)
ORDERS = [
    ("alice.jones@example.com", "123 Market St, Springfield", "DELIVERED", "Ergonomic Office Chair", 1, 250.00, timedelta(days=180)),
    ("alice.jones@example.com", "123 Market St, Springfield", "DELIVERED", "Wireless Mouse", 1, 25.00, timedelta(days=90)),
    ("alice.jones@example.com", "123 Market St, Springfield", "SHIPPED", "Mechanical Keyboard", 1, 120.00, timedelta(days=2)),
    ("alice.jones@example.com", "123 Market St, Springfield", "PROCESSING", "USB-C Hub", 1, 45.00, timedelta(hours=1)),
    ("bob.smith@techmail.com", "88 Tech Ave, Seattle", "DELIVERED", "Gaming Laptop 15-inch", 1, 1500.00, timedelta(days=365)),
    ("bob.smith@techmail.com", "88 Tech Ave, Seattle", "CANCELLED", "VR Headset", 1, 400.00, timedelta(days=10)),
    ("bob.smith@techmail.com", "88 Tech Ave, Seattle", "PROCESSING", "Curved Monitor 34-inch", 1, 450.00, timedelta(hours=4)),
    ("charlie.d@webmail.com", "12 Oak Rd, Denver", "DELIVERED", "AA Batteries (Pack of 12)", 2, 15.00, timedelta(days=45)),
    ("diana.prince@hero.net", "5 Hero Ln, Metropolis", "DELIVERED", "Smart Watch Gen 5", 1, 299.00, timedelta(days=60)),
    ("diana.prince@hero.net", "5 Hero Ln, Metropolis", "RETURNED", "Running Shoes", 1, 120.00, timedelta(days=15)),
    ("evan.g@bizcorp.com", "200 Business Pkwy, Austin", "SHIPPED", "Office Desk", 2, 300.00, timedelta(days=1)),
    ("fiona.shrek@swamp.com", "7 Swamp Rd, Bayou", "CANCELLED", "Skincare Gift Set", 1, 85.00, timedelta(days=5)),
    ("george.j@jungle.com", "9 Jungle Path, Amazonia", "PROCESSING", "Bluetooth Speaker", 1, 60.00, timedelta(minutes=30)),
    ("hannah.m@school.edu", "4 Campus Dr, Boston", "DELIVERED", "Notebook Pack", 5, 12.00, timedelta(days=120)),
    ("ian.malcolm@chaos.com", "22 Chaos Blvd, San Diego", "DELIVERED", "Professional Camera Lens", 1, 2200.00, timedelta(days=240)),
    ("julia.child@kitchen.com", "10 Kitchen St, Portland", "DELIVERED", "Coffee Beans 1kg", 1, 25.00, timedelta(days=90)),
    ("julia.child@kitchen.com", "10 Kitchen St, Portland", "PROCESSING", "Descaling Kit", 1, 15.00, timedelta(hours=3)),
]


# Days from ordering to the door: delivered orders arrived after 3, a shipped one is expected 4 days after it
# was ordered, one still being packed 5. Cancelled and returned orders have no delivery date.
DELIVERY_DAYS = {"DELIVERED": 3, "SHIPPED": 4, "PROCESSING": 5}


def delivery_date(status, ordered):
    days = DELIVERY_DAYS.get(status)
    return (ordered + timedelta(days=days)).strftime("%Y-%m-%d") if days else None


def build():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    if os.path.exists(DB):
        os.remove(DB)
    now = datetime.now(timezone.utc)
    with sqlite3.connect(DB) as conn:
        conn.executescript("""
            CREATE TABLE users (email TEXT PRIMARY KEY, full_name TEXT, is_premium INTEGER, items_purchased INTEGER);
            CREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_email TEXT, delivery_address TEXT,
                                 status TEXT, items TEXT, order_date TEXT, total REAL, delivery_date TEXT);
            CREATE TABLE actions_log (id INTEGER PRIMARY KEY, timestamp TEXT, user_email TEXT,
                                      action_type TEXT, parameters TEXT);
        """)
        conn.executemany("INSERT INTO users VALUES (?, ?, ?, ?)", USERS)
        conn.executemany(
            "INSERT INTO orders (customer_email, delivery_address, status, items, order_date, total, delivery_date)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            [(email, address, status, json.dumps([{"product": product, "qty": qty, "price": price}]),
              (now - ago).strftime("%Y-%m-%d %H:%M"), qty * price, delivery_date(status, now - ago))
             for email, address, status, product, qty, price, ago in ORDERS])
    print(f"Built {DB}: {len(USERS)} customers, {len(ORDERS)} orders, an empty actions log.")


if __name__ == "__main__":
    build()
