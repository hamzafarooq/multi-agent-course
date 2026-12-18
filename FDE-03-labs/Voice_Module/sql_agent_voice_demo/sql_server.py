"""A read-only MCP server over your SQLite database (data/app.db).

Provided. The agent reaches your tables only through these three tools.
Read-only is enforced here, in code, not in the agent's prompt:
the database is opened in read-only mode, one statement per call, SELECT or WITH only.

Run it on its own to check it starts:  python sql_server.py
The agent starts it for you over stdio (see agent.py).
"""

import os
import re
import sqlite3

from mcp.server.mcpserver import MCPServer

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "app.db")
MAX_ROWS = 50

mcp = MCPServer("app-db")


def connect():
    if not os.path.exists(DB):
        raise FileNotFoundError("data/app.db not found. Run: python load_tables.py")
    return sqlite3.connect(f"file:{DB}?mode=ro", uri=True)


@mcp.tool()
def list_tables() -> str:
    """List every table in the database with its row count. Call this first."""
    with connect() as conn:
        names = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        counts = {n: conn.execute('SELECT COUNT(*) FROM "%s"' % n).fetchone()[0] for n in names}
        return "\n".join(f"{n} ({c} rows)" for n, c in counts.items()) or "No tables."


@mcp.tool()
def describe_table(table: str) -> str:
    """Show a table's columns and types, and three example rows. Call before writing a query on it."""
    with connect() as conn:
        if table not in [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")]:
            return f"Error: no table named {table!r}. Call list_tables."
        cols = conn.execute(f'PRAGMA table_info("{table}")').fetchall()
        rows = conn.execute(f'SELECT * FROM "{table}" LIMIT 3').fetchall()
        return "Columns: " + ", ".join(f"{c[1]} {c[2]}" for c in cols) + "\nExamples:\n" + "\n".join(map(str, rows))


@mcp.tool()
def run_query(sql: str) -> str:
    """Run one read-only SQL query (SELECT or WITH) on the database. Returns the columns and up to 50 rows."""
    statement = sql.strip().rstrip(";").strip()
    if ";" in statement:
        return "Error: one statement per call."
    if not re.match(r"(?is)^(select|with)\b", statement):
        return "Error: read-only. Only SELECT or WITH queries are allowed."
    try:
        with connect() as conn:
            cur = conn.execute(statement)
            cols = [d[0] for d in cur.description or []]
            rows = cur.fetchmany(MAX_ROWS + 1)
    except sqlite3.Error as error:
        return f"Error: {error}"
    more = f"\n(only the first {MAX_ROWS} rows shown)" if len(rows) > MAX_ROWS else ""
    return f"SQL: {statement}\nColumns: {cols}\n" + "\n".join(map(str, rows[:MAX_ROWS])) + more


if __name__ == "__main__":
    mcp.run(transport="stdio")
