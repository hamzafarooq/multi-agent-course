"""Load every CSV in data/tables/ into data/app.db, one table per file (the file name is the table name).

Run it again whenever you change a CSV: it rebuilds the database from scratch.
"""

import csv
import os
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = os.path.join(HERE, "data", "tables")
DB = os.path.join(HERE, "data", "app.db")


def column_type(values):
    for kind, cast in (("INTEGER", int), ("REAL", float)):
        try:
            [cast(v) for v in values if v != ""]
            return kind
        except ValueError:
            pass
    return "TEXT"


if os.path.exists(DB):
    os.remove(DB)
conn = sqlite3.connect(DB)
for name in sorted(f for f in os.listdir(TABLES) if f.endswith(".csv")):
    table = name[:-4]
    with open(os.path.join(TABLES, name), newline="", encoding="utf-8") as f:
        header, *rows = list(csv.reader(f))
    types = [column_type([r[i] for r in rows]) for i in range(len(header))]
    columns = ", ".join('"%s" %s' % (h, t) for h, t in zip(header, types))
    conn.execute(f'CREATE TABLE "{table}" ({columns})')
    conn.executemany(f'INSERT INTO "{table}" VALUES ({", ".join("?" * len(header))})',
                     [[None if v == "" else v for v in r] for r in rows])
    print(f"{table}: {len(rows)} rows, columns {dict(zip(header, types))}")
conn.commit()
conn.close()
print(f"Wrote {DB}")
