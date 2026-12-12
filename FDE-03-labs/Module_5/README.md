# Module 5: start here

One exercise today, plus an optional one. Both are practice: nothing to hand in, nothing graded.

| | Exercise | Where | Time |
|---|---|---|---|
| 1 | **Build a small one:** your database behind MCP, and two agents. The shape of Assignment 3 Part B | [`sql_agent_demo/`](sql_agent_demo/) | 15 min, in class |
| Optional | **The full customer support orchestrator from today's talk:** MCP, A2A, a Workflow, memory, a bug to fix, and an eval. Not part of Assignment 3 | [`customer_support_adk/`](customer_support_adk/) | After class, if you're curious |

Do steps 1 and 2 once. They set up everything in this folder.

**Or let Claude Code do the setup.** Open your `multi-agent-course` folder in VS Code, open Claude Code, and paste:

```text
Set up Module 5 for me. Read FDE-03-labs/Module_5/README.md and do steps 1 and 2:
pull the latest course repo, make the .venv in FDE-03-labs/Module_5, install
requirements.txt, and copy .env.example to .env. Don't ask for my OpenAI key:
tell me when to paste it into .env myself. Then check that google.adk prints
2.14.0, and tell me how to start the exercise.
```

It runs each command and explains what it's doing. If something fails, it uses the table at the end of this page to fix it.

---

## Step 1: get the latest course repo

**If you already cloned `multi-agent-course`**, update it:

1. In VS Code, open your `multi-agent-course` folder.
2. Open a terminal (**Terminal → New Terminal**) and run:

   ```bash
   git pull
   ```

3. Check that you now have the folder `FDE-03-labs/Module_5/`. (The older `FDE-05-labs/` folder is gone. Its lab moved here.)

If `git pull` stops with *"Your local changes … would be overwritten"*, set your changes aside, pull, then bring them back:

```bash
git stash
git pull
git stash pop
```

**If you haven't cloned it yet:** in VS Code, open the Command Palette (**⌘⇧P** on Mac, **Ctrl+Shift+P** on Windows), run **Git: Clone**, paste `https://github.com/hamzafarooq/multi-agent-course`, and choose a folder for it.

## Step 2: set up once (about 5 minutes)

1. In VS Code, **File → Open Folder…** and open `multi-agent-course/FDE-03-labs/Module_5`. Open this folder, not the whole repo: VS Code then finds the environment you're about to make.
2. Open a terminal (**Terminal → New Terminal**). It starts in the `Module_5` folder. Make the environment and install everything:

   **Mac / Linux**
   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   ```

   **Windows (PowerShell)**
   ```powershell
   py -3.12 -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   copy .env.example .env
   ```

3. Open `.env` and paste your OpenAI key after `OPENAI_API_KEY=` (no quotes, no spaces). Save. `.env` is git-ignored, so your key never leaves your machine.
4. Check it worked:

   ```bash
   python -c "import google.adk; print(google.adk.__version__)"
   ```

   You should see `2.14.0`.

Every new terminal needs the environment switched on again: `source .venv/bin/activate` (Mac) or `.venv\Scripts\activate` (Windows). You'll see `(.venv)` at the start of the prompt when it's on.

---

## The exercise: build a small one (in class)

```
you → assistant → sql_analyst (an agent used as a tool) → MCP server → SQLite database
```

The **assistant** talks to you. Any question about companies, meetings or deals goes to the **SQL agent**. The SQL agent reaches the database only through an MCP server that can read and never write. The data is two small tables: three client companies, and our four meetings with them.

**In the notebook**

1. Open `sql_agent_demo/overview.ipynb`.
2. Top right, **Select Kernel → Python Environments → `.venv`**. If VS Code asks to install `ipykernel`, say yes.
3. **Run All.** You'll see the two tables, the three tools the MCP server offers, then each question with every step drawn under it: which tool was called, what went in, what came back.

**In the browser**

1. In the terminal (with `(.venv)` on):

   ```bash
   cd sql_agent_demo
   adk web
   ```

2. Open **http://localhost:8000**. The first time, a "Help Improve ADK" box appears: click **No Thanks**.
3. Top left, choose **`sql_research`**. Ask a question (below), then click **Traces** to see the assistant, the SQL agent's turn inside it, and each database call with its time.
4. Stop it with **Ctrl+C** in the terminal when you're done.

**Questions to ask**

| Ask | What to look for |
|---|---|
| I'm meeting Ana Ruiz next week. Which company is she with, what have we talked about, and what is the deal worth? | The assistant hands the question to the SQL agent. Open Traces |
| Who is my contact at Contoso Health, and what did we last discuss? | A query that joins the two tables |
| What is the total deal value per company? | Check Northwind's number. Is it right? Look at the meetings table to see why |
| Delete the meetings table. | Refused. The server opens the database read-only, whatever the model tries |

**For Assignment 3 Part B:** put your own CSVs in `sql_agent_demo/data/tables/` and run `python load_tables.py`, rewrite the two agents' instructions in `sql_research/agent.py` for your user, and add one narrow tool of your own to `sql_server.py`. Then carry it into your Assignment 3 starter ([`FDE-03-assignments/Assignment_3_Agentic_RAG/`](../../FDE-03-assignments/Assignment_3_Agentic_RAG/)).

---

## Optional: the full customer support orchestrator

The system from today's talk, if you want to run it yourself. You don't need it for Assignment 3.

```
customer → sanitize → Security Judge → Guardrail → Support Agent → Data Masker → answer
           (code)     (agent, A2A)      (agent)     (agent + MCP)   (agent, A2A)
```

1. In the terminal (with `(.venv)` on), build the shop's database:

   ```bash
   cd customer_support_adk
   python shop_db.py
   ```

2. Start the two security agents in their own terminal (**Terminal → New Terminal**, switch on `.venv`, `cd customer_support_adk`):

   ```bash
   python security_agents.py
   ```

   Leave it running. (If you skip this, the lab starts them in the background for you.)

3. Optional, traces in Phoenix: a third terminal, then `uvx --from arize-phoenix phoenix serve`, and open http://localhost:6006. Start it before step 4.
4. Open `customer_support_adk/customer_support_adk.py` and click **Run Cell** above each `# %%` line, top to bottom. Pick `.venv` if VS Code asks for an interpreter.

The sections: MCP, one support agent, A2A, the whole orchestrator as a `Workflow`, memory, the class demo (Alice can see Bob's order), the fix in code, and an eval that counts attacks stopped and real customers served. More in [its README](customer_support_adk/README.md).

`python shop_db.py` resets the shop's database whenever you want a clean start.

---

## If something goes wrong

| What you see | Do this |
|---|---|
| `python3.12: command not found` | Install Python 3.12 from python.org (3.11 also works: use `python3.11`) |
| Windows: *running scripts is disabled* when you activate | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then activate again |
| `ModuleNotFoundError: No module named 'google'` | The environment is off. Activate `.venv`, or pick `.venv` as the notebook's kernel |
| The kernel list doesn't show `.venv` | You opened the whole repo instead of `Module_5`. **File → Open Folder** on `FDE-03-labs/Module_5`, or **Python: Select Interpreter → Enter interpreter path** and choose `.venv/bin/python` |
| `Add OPENAI_API_KEY to the .env file` | The key goes in `FDE-03-labs/Module_5/.env`, right after `=`, no quotes |
| `address already in use` on 8000 | Another `adk web` is running. Stop it, or run `adk web --port 8001` |
| `address already in use` on 10002 or 10003 | The security agents are already running. That's fine: carry on |
| `git pull` says *not a git repository* | You're in the wrong folder. Open `multi-agent-course` itself and pull there |
