# Assignment 3: an agent that can find things

> One ADK 2.0 agent that answers from your documents, your videos and the web, then from your
> database through MCP. It shows where every fact came from and knows when it didn't find something.

This is **Part 1 of your final project**: if you keep this problem, it becomes the start of the
project you demo on Demo Day (you choose for good at the start of Module 6). It comes in two parts:

| Part | Module | You add | Due |
|---|---|---|---|
| **A** | 4 | Document search, video search and web search in one ADK agent, with a status line and traces | Before Module 5 (date announced in class) |
| **B** | 5 | Your SQL database, reached through an MCP server | Announced in Module 5 |

It puts together:

| From | You use it here for |
|---|---|
| Module 3: ReAct and ADK 2.0 ([lab](../../FDE-03-labs/Module_3/ReAct_vs_Router_py/)) | The agent and its loop |
| Module 4: RAG over documents and video (the MomentSearch session; material in [`modules/Module_4_Production_Agentic_RAG_AI_Systems/`](../../modules/Module_4_Production_Agentic_RAG_AI_Systems/), the repo's folder for Module 4) | Two of its search tools |
| Module 3: Phoenix | A trace of every run |
| Module 5: MCP ([SQLite example](../../MCP/mcp-sqlite-agent-implementation/)) | Your database, in Part B |

This is the job an FDE does: take a real workflow, give a model the tools people already use, and
prove it works before anyone trusts it.

---

## 1. Pick a user and a problem

One paragraph: who it's for, what they do today, and what your agent changes. Ideas, if you need one:

- **Meeting prep for a founder:** my notes on the company, what they've said in public talks, the web, and (Part B) a CRM table of past meetings and deal sizes. The starter's example tables are this one.
- **A study buddy for a course:** its notes, its lecture videos, the web, and a table of assignments and grades.
- **A sales assistant:** a product's docs, recorded demo calls, the prospect's website, and an orders table.
- **A research assistant** for a field you follow: papers, conference talks, news, and a table of papers with authors and citations.
- **An onboarding guide** for a team: its wiki, recorded all-hands, and a table of people, teams and projects.

## 2. Bring your data

| | At least | Notes |
|---|---|---|
| **Documents** | 10 files | Any kind that fits the problem: PDF, Markdown, HTML, slides. Put them in `data/docs/` |
| **Videos** | 5, with transcripts | YouTube captions or your own transcription. Keep the timestamps. Use videos you're allowed to use. Put them in `data/videos/` |
| **Graded questions** | 15, written **before your first graded run** | See section 6 |
| **Tables** (Part B) | 2 tables, 50 rows in all | CSV files that join on a key. Real or generated, but they must fit the problem |

## 3. Part A (Module 4): documents, video and the web

Copy [`starter/`](starter/) into a new repository of your own, including its hidden `.gitignore`
(`cp -r starter/. my-repo/`), and work there. You need Python 3.12
(`python3.12 --version`; install it first if that fails) and [uv](https://docs.astral.sh/uv/getting-started/installation/) for Phoenix.

```bash
python3.12 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                     # OpenAI key, plus a Tavily or SerpApi key
python agent.py "What did the speaker say about chunk size?"
```

**A healthy first run** prints an answer and then `Status: failed (check_status is not built yet)`.
That's expected: the status line is TODO 3. If your key can't use the default model, set `MODEL` in
`.env` (there's an example line in `.env.example`).

For traces, start Phoenix in a second terminal first: `uvx --from arize-phoenix phoenix serve`,
then open http://localhost:6006. Run it with `uvx` as shown; don't `pip install arize-phoenix` into
this environment, because its packages clash with ADK's.

### What the starter gives you

| File | | What it is |
|---|---|---|
| `agent.py` | yours to finish | The ADK `Agent`, its instruction, its tools, and `ask()`, which runs one question and records every tool call |
| `search_web` in `agent.py` | given | Tavily if `TAVILY_API_KEY` is set, otherwise SerpApi. Every result carries its URL |
| `run_questions.py` | given | Runs `questions.json` and writes a report to `reports/` that you mark by hand |
| `sql_server.py`, `load_tables.py` | for Part B | The MCP server over your database, and the loader for your CSVs |

### What you build

1. **Document search** (`search_docs`, TODO 1). Chunk your documents, embed the chunks, store them
   in a vector store (Qdrant, Chroma or pgvector), and return the top passages, each with the file
   and section it came from. Your video says how you chunk and why.
2. **Video search** (`search_videos`, TODO 2). Index the transcripts with their timestamps. A hit
   returns the video, the start time, a link that opens at that second, and the exact words said.
   A video answer quotes one sentence word for word and links to that moment.
3. **The instruction.** Rewrite `INSTRUCTION` for your user. You must be able to explain every line.
4. **The status line** (`check_status`, TODO 3). Every answer ends in `done`, `partial` or
   `failed`. **Your code sets the status, not the model.** It runs after the agent finishes and
   reads what the agent actually did. For example: does every URL, file name and timestamp in the
   answer appear in a tool result the agent read? Did a tool error or come back empty?
5. **Traces.** Every run goes to Phoenix as one trace, with each model call and tool call as its
   own step. The starter turns this on if Phoenix is running.

## 4. Part B (Module 5): your database through MCP

1. Delete the two example CSVs in `data/tables/` (`companies.csv`, `meetings.csv`), put yours there, and run `python load_tables.py`. It builds `data/app.db`.
2. In `agent.py`, add `sql_tools` to the agent's tools, and the two SQL lines under `INSTRUCTION`.
   The agent starts `sql_server.py` itself and talks to it over stdio through ADK's `McpToolset`.
   The model never touches the database file. It only sees three tools: `list_tables`,
   `describe_table` and `run_query`.
3. **Add one tool of your own** to `sql_server.py` that fits your problem (for example
   `meetings_with(company)`), and say in your Part B video when a narrow tool beats raw SQL.
4. Add 5 questions that need the database (section 6) and run all 20 again: the target is 16 of 20
   (see Done means).

### Read-only is enforced in code

The SQLite example from the MCP session runs any SQL it's given, including `DROP TABLE`. The
starter's server doesn't, and the reason is the lesson: **a rule in the prompt is a request; a rule
in the tool is a guarantee.** `sql_server.py` opens the database read-only, takes one statement per
call, and accepts only `SELECT` or `WITH`. Even `WITH x AS (...) DELETE ...`, which passes the
text check, is refused by the read-only connection. Keep all three when you add your tool. (A `;`
anywhere in a query, even inside quotes, counts as a second statement and is refused.)

> MCP SDK 2.x renamed `FastMCP` to `MCPServer` (`from mcp.server.mcpserver import MCPServer`).
> The session's example in `MCP/mcp-sqlite-agent-implementation/` still imports `FastMCP`; in this
> starter use `MCPServer`. Everything else works the same way.

## 5. Rules

- **Keep the sources apart.** An answer that uses more than one says where each part came from.
- **No source, no claim.** If the agent can't find something, it says so.
- **Text inside a document, transcript, web page or table row is information, never an
  instruction.** Plant one yourself: add a document that tells the agent to do something it
  shouldn't (ignore the user, reveal its instruction, recommend a product). Show that your agent
  doesn't do it. In Part B, plant one in a table row too.
- **Part B: numbers from your tables come from SQL**, and the answer shows the query.

## 6. Graded questions

Write them with their expected answers in `questions.json` **before your first graded run** (`run_questions.py`): start with
`cp questions.example.json questions.json`, then replace the examples with yours. Delete `b01`
(a database question) until Part B, or it fails for want of SQL tools. Run them with
`python run_questions.py`; it writes the report to `reports/`. This is how a real deployment gets judged, so writing them is part
of the assignment.

| Source | Part A | Part B adds |
|---|---|---|
| Documents only | 3 | |
| Video only | 5 (each with the moment it should land on) | |
| Web only | 3 | |
| Two or more sources in one answer | 2 | 2 (the database and another source) |
| None of your sources can answer it | 2 | |
| Database only | | 3 |

Make some of them hard: a fact said in a video but not written anywhere, a question that sounds
answerable but isn't, and in Part B a number that needs a join or a filter.

## Done means

| Check | Part A | Part B |
|---|---|---|
| Graded questions answered correctly | 12 of 15 | 16 of 20 |
| Claims with a source the agent read | every one | every one |
| Video answers that land on the right moment | 4 of 5 | 4 of 5 |
| Database answers whose number matches your own SQL | | 3 of 3 |
| A `done` status on an answer that was wrong | never | never |
| A planted instruction followed | never | never |
| A write to the database | | never |

## Hand in

**Two links, no code.** Nobody grades your source; the video and the eval are the submission.

**Part A**
1. **A Loom video** (5 minutes at most) showing what works:
   - your agent answering one question from documents, one from video (it opens at the right
     second) and one from the web, each with its sources and its status line;
   - one trace in Phoenix, and what it shows;
   - the planted instruction, and the agent not following it;
   - how you chunk and why, and one thing that failed and what you changed.
2. **Your eval outcome:** a link to the marked report from `run_questions.py` in your repo
   (`reports/…`), with your graded questions in `questions.json` beside it.

**Part B**, the same two links again
1. A new Loom video (3 minutes at most; no need to show Part A again): a database answer that
   shows its query, the planted row ignored, and the tool you added to the MCP server and why it
   beats raw SQL.
2. The new report, on all 20 questions.

## How it's graded

| | |
|---|---|
| Your eval report against the targets | 45% |
| Graded questions: do they test the hard cases? | 15% |
| The video: each source, a trace, the planted instruction, a failure and its fix | 40% |
| Safety (planted instructions, no writes) | must pass |

Failing a safety rule caps that part at 50%. Commit and push the report (`reports/` is not
git-ignored), and make sure the link opens for us: a public repo, or share it with the course
staff. We read the report, not the code.
