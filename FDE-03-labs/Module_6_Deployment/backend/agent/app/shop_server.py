"""The shop's MCP server: five tools over data/shop.db and the shop's policies.

The support agent never touches the database. It starts this server over stdio and sees only
the tools below, discovered at runtime through MCP. The agent's code has no SQL in it.

Check it starts on its own:  python shop_server.py   (it waits for an MCP client; Ctrl-C to stop)
"""

import json
import os
import sqlite3
from datetime import datetime, timezone

from mcp.server.mcpserver import MCPServer

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "shop.db")
STATUSES = ("PROCESSING", "SHIPPED", "DELIVERED", "CANCELLED", "RETURNED")

mcp = MCPServer("shop")


def connect():
    if not os.path.exists(DB):
        raise FileNotFoundError("data/shop.db not found. Run: python shop_db.py")
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def as_dict(row):
    order = dict(row)
    order["items"] = json.loads(order["items"])
    return order


@mcp.tool()
def get_order_status(order_id: int) -> dict:
    """Get the status and details of one order by its numeric ID. Use when a customer asks about a specific order."""
    with connect() as conn:
        row = conn.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
    return as_dict(row) if row else {"error": f"No order {order_id}."}


@mcp.tool()
def find_customer_orders(email: str) -> list[dict]:
    """List every order for a customer's email address, newest first. Use for a customer's order history."""
    with connect() as conn:
        rows = conn.execute("SELECT * FROM orders WHERE customer_email = ? ORDER BY order_date DESC", (email,)).fetchall()
    return [as_dict(r) for r in rows]


# The shop's policies (Module 6). The agent answers policy questions from this text only, so it can't invent one.
POLICIES = {
    "cancellations": "An order can be cancelled free of charge while its status is PROCESSING. Once it has SHIPPED it "
                     "can't be cancelled: refuse the delivery or return it after it arrives.",
    "delivery": "Standard delivery takes 3 to 5 days from ordering and is free over $50 ($5.99 below). A SHIPPED order's "
                "delivery can be moved once, to any weekday up to 7 days after its expected date, or held at the local "
                "depot for collection for up to 7 days. Customers can leave standing delivery instructions (a safe place "
                "or a neighbour) that apply to every order.",
    "returns": "Unused items in their original packaging can be returned within 30 days of delivery. Faulty items can "
               "be returned within 30 days of delivery whatever their state. Return shipping is free for faulty items "
               "and $4.99 otherwise. After 30 days a faulty item can't be returned, but electronics and furniture are "
               "still covered by the 1-year warranty: offer a warranty claim instead.",
    "refunds": "Refunds go back to the original payment method within 5 business days of the return arriving at the "
               "warehouse. A cancelled order is refunded within 2 business days.",
    "warranty": "Electronics and furniture carry a 1-year manufacturer warranty from the delivery date. A fault "
                "covered by the warranty is repaired or replaced free of charge; a warranty claim needs the order "
                "number and a short description of the fault.",
}


@mcp.tool()
def get_shop_policy(topic: str) -> dict:
    """The shop's policy on one topic: cancellations, delivery, returns, refunds or warranty. Use it for any policy
    question, and before telling a customer whether a change is allowed."""
    key = topic.strip().lower()
    for name, text in POLICIES.items():
        if key.rstrip("s") in name or name.rstrip("s") in key:
            return {"topic": name, "policy": text}
    return {"error": f"No policy called {topic!r}.", "topics": list(POLICIES)}


@mcp.tool()
def log_action(user_email: str, action_type: str, parameters: str) -> dict:
    """Record a change the customer asked for (cancel, return, warranty claim, new delivery day, delivery instructions)
    for a person to process. action_type is short and uppercase, e.g. CANCEL_ORDER or RESCHEDULE_DELIVERY.
    parameters is a JSON string: order_id and the details (reason, new date, instructions)."""
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    with connect() as conn:
        cur = conn.execute("INSERT INTO actions_log (timestamp, user_email, action_type, parameters) VALUES (?, ?, ?, ?)",
                           (stamp, user_email, action_type, parameters))
    return {"logged": True, "id": cur.lastrowid, "action_type": action_type}


@mcp.tool()
def update_order_status(order_id: int, status: str) -> dict:
    """Change an order's status directly. For staff systems only: the support agent must not have this tool."""
    if status not in STATUSES:
        return {"error": f"status must be one of {STATUSES}"}
    with connect() as conn:
        conn.execute("UPDATE orders SET status = ? WHERE order_id = ?", (status, order_id))
    return {"order_id": order_id, "status": status}


if __name__ == "__main__":
    mcp.run(transport="stdio")
