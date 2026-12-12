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

You need Python 3.12 (3.11 works too) and an OpenAI key.

1. Clone the course repo, or `git pull` if you already have it. In VS Code: **Git: Clone** with `https://github.com/hamzafarooq/multi-agent-course`, then open the folder `FDE-03-labs/Module_5/sql_agent_demo`.
2. Copy `.env.example` to `.env` and paste your key into it.
3. In a terminal in this folder:

```bash
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run it

1. Open `overview.ipynb`, choose the `.venv` kernel (top right), and **Run All**.
2. Then the browser view. In the terminal, with `.venv` active:

```bash
adk web
```

Open http://localhost:8000, choose `sql_research` top left, and ask: *"I'm meeting Ana Ruiz next week. Which company is she with, what have we talked about, and what is the deal worth?"* Click a step to see its request and response; open **Trace** to see the assistant, the SQL agent's turn inside it, and each MCP call.

Optional: `uvx --from arize-phoenix phoenix serve` before you run, then http://localhost:6006 for the same runs in Phoenix.

## For Part B

Put your own CSVs in `data/tables/` and run `python load_tables.py`, rewrite both instructions in `sql_research/agent.py` for your user, and add one narrow tool of your own to `sql_server.py`. Then carry it into your Assignment 3 starter.
