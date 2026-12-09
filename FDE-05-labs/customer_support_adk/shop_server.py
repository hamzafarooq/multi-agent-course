"""The shop's MCP server: four tools over data/shop.db.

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


@mcp.tool()
def log_action(user_email: str, action_type: str, parameters: str) -> dict:
    """Record a change the customer asked for (cancel, return, new address) for a person to process.
    action_type is short and uppercase, e.g. CANCEL_ORDER. parameters is a JSON string: order_id, reason, new address."""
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
