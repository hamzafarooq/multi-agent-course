# Agent: the support agent behind an API

Module 5's support orchestrator (Sanitize → Security Judge → Guardrail → support agent with MCP tools → Data Masker → Finish), wrapped in a FastAPI service. One process holds everything: the Workflow, the MCP server over the shop's SQLite database (a child process), and the two security agents served over A2A on ports only this machine can reach.

It is the Python half of the [backend](../README.md). Only the gateway calls it, from inside the same container, on `127.0.0.1:8081`. Nothing outside the container can reach it. It also owns the database, so it checks passwords for the gateway's sign-in.

## Run it

With Docker, from `Module_6_Deployment/`: `docker compose up --build`.

Without Docker (Python 3.12 or 3.13), with `backend/.env` filled in, including `INTERNAL_API_KEY` (see [`../.env.example`](../.env.example)):

```bash
python -m venv .venv
.venv/Scripts/activate            # Mac: source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python -m app.shop_db             # make the shop's database
uvicorn app.main:app --port 8081
```

`curl http://localhost:8081/health` should say `"status": "ok"`, list both A2A agents as `true`, and name three MCP tools.

Tests (no network, no key): `pytest` and `ruff check app tests`.

## The API

Every `/v1` call needs the header `X-Internal-Key` (the gateway's; `start.sh` gives both the same one). A chat body:

```json
{"user_email": "alice.jones@example.com", "message": "What is the status of order 3?", "session_id": null}
```

`user_email` is who the customer is. The gateway sets it from the sign-in token; the customer never chooses it. Leave `session_id` out to start a conversation; send the one you got back to continue it.

| Route | Gives back |
|---|---|
| `GET /health` | `{"status", "variant", "model", "a2a": {...}, "mcp_tools": [...]}`. 503 if an A2A agent is down. No key needed |
| `POST /v1/auth/login` | `{"email", "password"}` in; `{"email", "name"}` if they match, otherwise 401. The gateway's sign-in asks this |
| `POST /v1/chat` | One JSON answer: `{"session_id", "answer", "blocked", "blocked_by", "steps", "tools", "latency_ms"}` |
| `POST /v1/chat/stream` | The same run as server-sent events, as it happens (below) |

The stream's events, in order:

| Event | Data |
|---|---|
| `session` | `{"session_id"}` |
| `step` | `{"node", "status": "running" / "done" / "blocked", "summary", "t_ms"}` for each of the six steps |
| `tool` | `{"name", "args", "ok", "t_ms"}` for each MCP tool call |
| `answer` | `{"text", "blocked", "blocked_by"}`. `blocked_by` is `sanitize`, `security_judge` or `guardrail` |
| `done` | `{"latency_ms"}` |
| `error` | `{"code": "timeout" / "failed", "message"}` instead of `answer` and `done` |

**The stream never carries a tool's result.** `get_order_status` can return another customer's order (that's the Module 5 bug), and the stream goes to whoever is signed in. The `tool` event says which tool ran, with what arguments, and whether it was allowed; the result stays on the server. `tests/test_api.py` checks this with a tool result that holds Bob's data.

Errors: `401` wrong or missing key; `404` a `session_id` that doesn't exist or belongs to another customer (the same answer either way); `422` a bad body; `503 busy` when the queue is full.

## Settings

| Variable | Default | What it does |
|---|---|---|
| `OPENAI_API_KEY` | (required) | A secret: `fly secrets set` on Fly |
| `INTERNAL_API_KEY` | (required) | Shared with the gateway. In the container `start.sh` makes one |
| `DEMO_PASSWORD` | (required) | A secret: the password for the class's one login |
| `DEMO_USER_EMAIL` | `alice.jones@example.com` | The customer who gets that login. Every other customer is in the database but can't sign in |
| `MODEL` | `openai/gpt-5.6-luna` | Any LiteLLM model name |
| `SUPPORT_VARIANT` | `fixed` | `fixed` has Module 5's fix (`only_my_orders`). `leaky` leaves the bug in, for the demo |
| `MAX_CONCURRENT_RUNS` | `16` | Messages running at once. Runs mostly wait on OpenAI, so one small machine holds many |
| `MAX_QUEUED_RUNS` | `64` | Messages that may wait for a slot. Past that, `503 busy` |
| `RUN_TIMEOUT_S` | `90` | Waiting for a slot counts too |
| `MAX_MESSAGE_CHARS` | `500` | Longer messages are refused by Sanitize |
| `PHOENIX_COLLECTOR_ENDPOINT` | empty | Set it to send traces to Phoenix. Empty: no tracing |

One worker on purpose: conversations (in memory), the MCP child process and the A2A ports all live in one process. To serve more, run more machines; each keeps its own conversations, so Fly would need to send a customer to the same machine (Phase 2 stretch).

## What changed from Module 5

Copied from `FDE-03-labs/Module_5/customer_support_adk/` at commit `c609cd9`. Module 5 itself is not changed.

| File | Change |
|---|---|
| `app/shop_db.py` | One new column on `orders`: `delivery_date`, the day an order arrived or is expected (delivered 3 days after ordering, shipped 4, processing 5; none if cancelled or returned). The database is `app/data/shop.db`, made at image build time, so each machine starts with a fresh shop |
| `app/shop_server.py` | A fifth tool, `get_shop_policy(topic)`: the shop's rules on cancellations, delivery (moving a delivery day, holding at the depot), returns (30 days), refunds and warranty (1 year). The agent answers policy questions only from it, so it can't invent a rule. `log_action`'s description lists the new kinds of request |
| `app/security_agents.py` | Added `build_servers()`, so the agent service can run both A2A servers inside its own event loop. Their uvicorn configs use `log_config=None` and no access log: otherwise they reset logging and hide the main server's log lines. `main()` still runs them on their own, as in Module 5 |
| `app/orchestrator.py` | The notebook's sections 2 to 4 and the fix, as functions. `build_workflow(variant)` picks fixed or leaky. Agent card URLs come from settings. `sanitize`, `after_judge` and `after_guardrail` also set `state["blocked_by"]`, so the API can say which step said no; `sanitize` also sets `state["today"]`. Same routes. For a real conversation the support agent's instruction now covers delivery dates, policies (check before offering a change) and standing preferences, and it has two more tools: `get_shop_policy` and `remember_preference`, which saves a preference in `user:preferences`. ADK keeps `user:` state for every conversation of that user, so a preference set in one chat is in the next one's instruction. The Guardrail's list of on-topic subjects adds refunds, warranty claims, delivery days and the shop's policies |
| New: `app/main.py`, `app/steps.py`, `app/settings.py`, `app/tracing.py` | The API, the step events, the settings, optional Phoenix tracing |
| `app/main.py`: whose conversation | A conversation (and its remembered preferences) belongs to one sign-in: the ADK `user_id` is `email#signin`, where `signin` is the id of the gateway's token. The whole class signs in as Alice, so this keeps one student's "leave parcels with my neighbour" out of everyone else's chats. Without `signin` (tests, `curl`) it's the email |
| New: `app/users.py` | The class's login: a `logins` table next to Module 5's `users` table (which is unchanged), passwords salted and hashed with scrypt. At startup `DEMO_USER_EMAIL` gets the password `DEMO_PASSWORD` |
