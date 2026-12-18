# Module 5 lab: customer support with ADK 2.0, MCP and A2A

A customer support orchestrator for an online shop, built from several agents and services, each with one job. It rebuilds an older version of this lab, a customer support agent in the course repo ([`advance-customer-support-agent-feature-A2A-MCP-ADK`](../../../modules/Module_5_Multi_Agent_Systems_Orchestration/advance-customer-support-agent-feature-A2A-MCP-ADK/)),
on Google ADK 2.0. (That folder is named `Module_4_...` from an older course outline.) This is a lab: class practice, nothing to hand in and nothing graded.

```
 customer ─► sanitize ─► Security Judge ─► Guardrail ─► Support Agent ─► Data Masker ─► answer
             (Python)    (agent, over A2A)  (agent)      (agent + MCP      (agent, over A2A)
                                                          tools + memory)
```

| File | What it is |
|---|---|
| [`customer_support_adk.py`](customer_support_adk.py) | The lab, in cells: MCP, the support agent, A2A, the `Workflow`, memory, the bug, the fix, the eval |
| [`shop_server.py`](shop_server.py) | The shop's MCP server: four tools over the database |
| [`security_agents.py`](security_agents.py) | The Security Judge and the Data Masker, each served over A2A with `to_a2a()` |
| [`shop_db.py`](shop_db.py) | Builds `data/shop.db`: 10 customers, 17 orders, an empty actions log |

## What changed from the older version

| The older version | This lab |
|---|---|
| ~900 lines of hand-written A2A (types, task manager, server, client) | `to_a2a(agent)` to serve, `RemoteA2aAgent` to call |
| Postgres + the MCP Toolbox (Node) | One Python MCP server over SQLite, through ADK's `McpToolset` |
| The pipeline as hand-written Python in `web.py` | An ADK 2.0 `Workflow` graph |
| "You MUST NOT call update-order-status" in the prompt | `tool_filter` keeps that tool out of the agent's hands |
| Mem0 (needs a key) | ADK's memory service and `PreloadMemoryTool`; Mem0 can plug in behind it |
| Google Cloud DLP for masking (needs a GCP project) | Pattern-based masking, runs locally |
| Gemini | OpenAI by default through LiteLLM, as in Module 3; Gemini is a one-line switch |

The bug from class stays in on purpose: Alice can get Bob's order 5. Section 7 fixes it in code.

## Setup (once)

Follow steps 1 and 2 in the [Module 5 README](../README.md): they update the repo and make one `.venv` and one `.env` in `FDE-03-labs/Module_5/` for everything in Module 5. (A `.env` in this folder also works.) Then build the database, in this folder:

```bash
python shop_db.py
```

## Run it

Three terminals, all in this folder with the Module 5 `.venv` active (`source ../.venv/bin/activate`; Windows `..\.venv\Scripts\activate`):

```bash
# terminal 1: the two security agents (Judge :10002, Masker :10003)
python security_agents.py

# terminal 2, optional: Phoenix, for traces at http://localhost:6006
# wait for "Uvicorn running on http://127.0.0.1:6006" before you start terminal 3:
# the lab checks for Phoenix once, when it starts
uvx --from arize-phoenix phoenix serve

# terminal 3: the lab
python customer_support_adk.py
```

Or open `customer_support_adk.py` in VS Code, pick `.venv` as the interpreter (bottom right) and click **Run Cell**
above each `# %%` line. If the security agents aren't running, the lab starts them in the background.

The MCP server needs no terminal: the agent starts `shop_server.py` itself and talks to it over stdio.

### Or chat with it in ADK web

On Mac or Linux, one command starts the security agents, Phoenix and ADK web, with the orchestrator as two apps: `shop_support` (as taught, with section 6's bug) and `shop_support_fixed` (with section 7's fix):

```bash
./start_demo.sh     # stop with ./stop_demo.sh
```

[DEMO.md](DEMO.md) is the run sheet for showing the bug and its fix in class.

Check the security agents are up by opening their agent cards:
http://localhost:10002/.well-known/agent-card.json and http://localhost:10003/.well-known/agent-card.json

## Good to know

- `python shop_db.py` resets the database. Run it before class.
- A full run makes about 150 model calls, most of them in the eval at the end. Run cell by cell if you only want
  the first sections.
- Answers change from run to run. The class demo's gift question (section 6) usually gets Bob's city out of the
  agent; if it doesn't on your run, ask it again.
- In Phoenix, each message is one trace named `invoke_workflow support_orchestrator`. The A2A client adds many small spans
  of its own (`a2a.client...`); collapse them to read the workflow.
