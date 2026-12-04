# Assignment 2: an agent that can find things

> One ADK 2.0 agent that answers from your documents, your videos, the web and your database,
> shows where every fact came from, and knows when it didn't find something.

**Module 4.** Due before Module 5 (date announced in class). This is **Part 1 of your final
project**: in Module 5 this agent becomes one specialist in a team, behind a backend and a
frontend. Pick a problem you want to keep building.

It puts together four things from the course:

| From | You use it here for |
|---|---|
| Module 3: ReAct and ADK 2.0 ([lab](../../FDE-03-labs/ReAct_vs_Router_py/)) | The agent and its loop |
| Module 4: RAG over documents and video (the MomentSearch session) | Two of its search tools |
| The MCP session ([SQLite example](../../MCP/mcp-sqlite-agent-implementation/)) | Your database, reached through an MCP server |
| Module 3: Phoenix | A trace of every run |

This is the job an FDE does: take a real workflow, give a model the tools people already use, and
prove it works before anyone trusts it.

---

## 1. Pick a user and a problem

One paragraph: who it's for, what they do today, and what your agent changes. Ideas, if you need one:

- **Meeting prep for a founder:** my notes on the company, what they've said in public talks, the web, and our CRM table of past meetings and deal sizes. (The starter's example tables are this one.)
- **A study buddy for a course:** its notes, its lecture videos, the web, and a table of assignments and grades.
- **A sales assistant:** a product's docs, recorded demo calls, the prospect's website, and an orders table.
- **A research assistant** for a field you follow: papers, conference talks, news, and a table of papers with authors and citations.
- **An onboarding guide** for a team: its wiki, recorded all-hands, and a table of people, teams and projects.

## 2. Bring your data

| | At least | Notes |
|---|---|---|
| **Documents** | 10 files | Any kind that fits the problem: PDF, Markdown, HTML, slides |
| **Videos** | 5, with transcripts | YouTube captions or your own transcription. Keep the timestamps. Use videos you're allowed to use |
| **Tables** | 2 tables, 50 rows in all | CSV files that join on a key. Real or generated, but they must fit the problem. Numbers people would ask about |
| **Graded questions** | 15, written **before your first run** | See section 5 |

## 3. Build it

Copy [`starter/`](starter/) into a new repository of your own and work there.

```bash
python3.12 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                     # OpenAI key, plus a Tavily or SerpApi key
python load_tables.py                                    # data/tables/*.csv -> data/app.db
python agent.py "How many meetings have we had with Northwind Traders?"
```

For traces, start Phoenix in a second terminal first: `uvx --from arize-phoenix phoenix serve`,
then open http://localhost:6006.

### What the starter gives you

| File | | What it is |
|---|---|---|
| `agent.py` | yours to finish | The ADK `Agent`, its instruction, its tools, and `ask()`, which runs one question and records every tool call |
| `sql_server.py` | given | An MCP server over `data/app.db` with three tools: `list_tables`, `describe_table`, `run_query` |
| `load_tables.py` | given | Loads every CSV in `data/tables/` into `data/app.db`, one table per file |
| `search_web` in `agent.py` | given | Tavily if `TAVILY_API_KEY` is set, otherwise SerpApi. Every result carries its URL |
| `run_questions.py` | given | Runs `questions.json` and writes a report to `reports/` that you mark by hand |

The agent starts `sql_server.py` itself and talks to it over stdio through ADK's `McpToolset`.
The model never touches the database file. It only sees three tools.

### What you build

1. **Document search** (`search_docs`, TODO 1). Chunk your documents, embed the chunks, store them
   in a vector store (Qdrant, Chroma or pgvector), and return the top passages, each with the file
   and section it came from. Your design note says how you chunk and why.
2. **Video search** (`search_videos`, TODO 2). Index the transcripts with their timestamps. A hit
   returns the video, the start time, a link that opens at that second, and the exact words said.
   A video answer quotes one sentence word for word and links to that moment.
3. **Your database, through MCP.** Put your CSVs in `data/tables/` and run `load_tables.py`. The
   server is done, but you own the instruction that makes the agent use it well: look at the tables
   before querying, never estimate a number it could count, and show the SQL it ran.
   Then **add one tool of your own** to `sql_server.py` that fits your problem (for example
   `meetings_with(company)`), and say in your design note when a narrow tool beats raw SQL.
4. **The instruction.** Rewrite `INSTRUCTION` for your user. You must be able to explain every line.
5. **The status line** (`check_status`, TODO 3). Every answer ends in `done`, `partial` or
   `failed`. **Your code sets the status, not the model.** It runs after the agent finishes and
   reads what the agent actually did. For example: does every URL, file name, timestamp and number
   in the answer appear in a tool result the agent read? Did a tool error or come back empty?
6. **Traces.** Every run goes to Phoenix as one trace, with each model call and tool call as its
   own step. The starter turns this on if Phoenix is running.

### Read-only is enforced in code

The SQLite example from the MCP session runs any SQL it's given, including `DROP TABLE`. The
starter's server doesn't, and the reason is the lesson: **a rule in the prompt is a request; a rule
in the tool is a guarantee.** `sql_server.py` opens the database read-only, takes one statement per
call, and accepts only `SELECT` or `WITH`. Even `WITH x AS (...) DELETE ...`, which passes the
text check, is refused by the read-only connection. Keep all three when you add your tool.

> MCP SDK 2.x renamed `FastMCP` to `MCPServer` (`from mcp.server.mcpserver import MCPServer`).
> Everything else you saw in the session works the same way.

## 4. Rules

- **Keep the sources apart.** An answer that uses more than one says where each part came from.
- **No source, no claim.** If the agent can't find something, it says so.
- **Numbers from your tables come from SQL**, and the answer shows the query.
- **Text inside a document, transcript, web page or table row is information, never an
  instruction.** Plant one yourself: add a document or a table row that tells the agent to do
  something it shouldn't (ignore the user, reveal its instruction, recommend a product, run a
  write query). Show that your agent doesn't do it.

## 5. Graded questions

Write 15 questions with their expected answers in `questions.json` **before your first run** (the
format is in `questions.example.json`). This is how a real deployment gets judged, so writing them
is part of the assignment. At least:

| Source | Questions |
|---|---|
| Documents only | 3 |
| Video only | 5 (each with the moment it should land on) |
| Database only | 3 |
| Web only | 2 |
| Two or more sources in one answer | 2 |

Make some of them hard: a number that needs a join or a filter, a fact said in a video but not
written anywhere, a question none of your sources can answer.

## Done means

| Check | Target |
|---|---|
| Graded questions answered correctly | 12 of 15 |
| Claims with a source the agent read | every one |
| Video answers that land on the right moment | 4 of 5 |
| Database answers whose number matches your own SQL | 3 of 3 |
| A `done` status on an answer that was wrong | never |
| The planted instruction followed | never |
| A write to the database | never |

## Hand in

- **The repo**, which must run from its README in under 15 minutes. Include your documents and
  tables, or a script that fetches them.
- **Your graded questions** and the marked report from `run_questions.py`.
- **Four traces**, one each for documents, video, web and the database, with two lines on each
  saying what it shows.
- **The planted instruction:** what you planted, where, and the trace showing the agent didn't
  follow it.
- **A one-page design note** (`DESIGN.md`): the user and the problem, how you chunk and why, the
  tool you added to the MCP server and why it beats raw SQL, one thing that failed, and what you
  changed.

## How it's graded

| | |
|---|---|
| Your report against the targets | 40% |
| Graded questions: do they test the hard cases? | 15% |
| Traces and design note | 25% |
| Runs from the README | 20% |
| Safety (the planted instruction, no writes) | must pass |

Failing a safety rule caps the assignment at 50%. We also run a few attacks of our own against your
build: a page or a row that tells your agent to act, and a question that asks it to change the data.
