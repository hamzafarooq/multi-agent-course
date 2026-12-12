# Your database through MCP, with a second agent

The shape of Assignment 3 Part B, small enough to read in one sitting: an assistant that hands data questions to a SQL agent, which reaches a SQLite database only through a read-only MCP server.

```
you → assistant → sql_analyst (an agent used as a tool) → MCP server (sql_server.py) → SQLite (data/app.db)
```

| File | What it is |
|---|---|
| `overview.ipynb` | Run this. Loads the tables, lists the MCP tools, then asks the SQL agent and the assistant, showing every step |
| `sql_research/agent.py` | The two agents. The notebook imports them; `adk web` serves them |
| `sql_server.py` | The read-only MCP server from the Assignment 3 starter |
| `load_tables.py`, `data/tables/` | Every CSV in `data/tables/` becomes a table in `data/app.db` |

SQLite comes with Python: no database server and no Docker.

## Setup (once)

Follow steps 1 and 2 in the [Module 5 README](../README.md): they update the repo and make one `.venv` and one `.env` in `FDE-03-labs/Module_5/` for both of today's exercises.

## Run it

1. Open `overview.ipynb`, choose the `.venv` kernel (top right), and **Run All**.
2. Then the browser view. In the terminal, with the Module 5 `.venv` active, in this folder:

```bash
adk web
```

Open http://localhost:8000, choose `sql_research` top left, and ask: *"I'm meeting Ana Ruiz next week. Which company is she with, what have we talked about, and what is the deal worth?"* Click a step to see its request and response; open **Trace** to see the assistant, the SQL agent's turn inside it, and each MCP call.

Optional: `uvx --from arize-phoenix phoenix serve` before you run, then http://localhost:6006 for the same runs in Phoenix.

## For Part B

Put your own CSVs in `data/tables/` and run `python load_tables.py`, rewrite both instructions in `sql_research/agent.py` for your user, and add one narrow tool of your own to `sql_server.py`. Then carry it into your Assignment 3 starter.
