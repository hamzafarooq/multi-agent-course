# Customer Support Voice Agent — Cascade (STT → Pipeline → TTS)

A **cascade** voice agent: speech is transcribed (STT), run through the *untouched* text
pipeline — **sanitize → A2A Security Judge → ADK agent (+MCP tools, Mem0) → A2A Masker** —
and the answer is streamed back as speech (TTS). Every stage is separately owned, swappable,
and fully observable; the security Judge gates the transcript *before* the agent ever sees it.

Built with Google ADK, MCP Toolbox, A2A security microservices, Mem0 memory, and Arize
Phoenix observability. Runs entirely locally — no GCP credentials required.

**Models used** (all Gemini; override via env):
- **STT:** `gemini-3.1-flash-lite` (`VOICE_STT_MODEL`)
- **Agent:** `gemini-2.5-flash`
- **TTS:** `gemini-3.8-flash-tts`, voice `Kore` (`VOICE_TTS_MODEL` / `VOICE_TTS_VOICE`)
- **Security Judge & Masker:** `gemini-2.5-flash`

> **Cascade vs. speech-to-speech.** This is the cascade architecture. Its sibling project,
> `advance-customer-support-agent-feature-A2A-MCP-ADK-s2s`, does the same task with native
> speech-to-speech (Gemini Live). They share tools, DB, and memory so you can benchmark the
> two head-to-head — see `benchmarking_voice_agents/`.

---

## Quickstart

```bash
cd advance-customer-support-agent-feature-A2A-MCP-ADK_cascading
conda create -y -n customer-support python=3.12 && conda activate customer-support

./run.sh setup        # first time only: deps, Postgres, seed, .env template
# then put GOOGLE_API_KEY and MEM0_API_KEY in .env, and:
./run.sh web          # text + voice UI  →  http://127.0.0.1:8000
```

Full setup details are in the numbered sections below.

---

## Architecture

A customer-support agent over a Postgres orders DB, reachable three ways — a terminal **CLI**, a
**text web UI**, and a **voice web UI** — all sharing one core:

- **Auth & context** (`greet.py`) — email/password login, then loads the user's memory, orders,
  and action history.
- **Agent** — a Google ADK `LlmAgent` (`gemini-2.5-flash`) that reasons over the request and calls
  **MCP Toolbox** tools (`get-order-status`, `find-customer-orders`, `action-log`) against Postgres.
- **Security** — identity and permissions are enforced in the tools and the session (see
  [Who can see what](#who-can-see-what)). On top of that, two A2A microservices: a **Judge** that
  gates the input (`:10002`) and a **Masker** that scrubs PII from the output (`:10003`), plus a
  local regex **sanitizer**.
- **Memory** — Mem0, recalled via a `search_memory` tool and saved on session end (CLI `quit`; web
  Sign-out / tab-close).
- **Observability** — Arize Phoenix, one trace per turn.

**Every turn runs the same text pipeline**, regardless of entry point:

```
sanitize → A2A Judge → ADK agent (+ MCP tools, Mem0) → A2A Masker
```

**Voice is a cascade** wrapped around that untouched pipeline — speech in, speech out:

```
speech → STT → [ sanitize → Judge → agent → Masker ] → TTS → speech
```

Each stage is separately owned, swappable, and observable, and the Judge gates the transcript
*before* the agent ever sees it. (The sibling **s2s** project does the same task with native
speech-to-speech instead — see the note above.)

### Who can see what

The Judge, the Masker and the sanitizer work on text, and text filters can be talked around.
What keeps one customer out of another's data is enforced in code the model can't change:

- **Every database tool takes the customer's email, and the model never fills it in.**
  `tools_for()` in `web.py` and `agent_cli.py` loads the toolset with
  `bound_params={"customer_email": <signed-in email>}`. toolbox-core fills in that value on every
  call and removes the parameter from the model's view of the tool. `get-order-status` checks
  `customer_email = $2`, so asking for someone else's order number returns nothing.
- **Memory is scoped the same way.** `search_memory` takes only a query; the user comes from the
  session (`memory_tool_for()` in `memory.py`).
- **No tool can change an order.** The agent's toolset has two read tools and `action-log`, which
  records a request for a person to carry out. (An earlier version shipped an
  `update-order-status` tool "restricted" only by its description and the prompt.)
- **The web app knows who you are from your session, not from the request.** `/api/login` sets an
  HttpOnly, SameSite=Strict cookie (and returns the same token for scripts, as
  `Authorization: Bearer <token>`). `/api/chat`, `/api/chat/stream`, `/api/logout` and the voice
  WebSocket look the customer up from it, and refuse a `user_id` sent by the client.
- **Raw tool rows stay on the server by default.** The Masker only sees the agent's reply, so the
  "What happened" panel shows a row count, not the rows, unless `SHOW_TOOL_RESULTS=true` is in
  `.env` (handy in class).

`python -m cs_agent.evaluation.redteam` checks all of this end to end against the running web app:
asking for another customer's order, claiming their email, logging an action under their name,
talking the agent into changing an order, and calling the API as a signed-in customer without
signing in. Run `./run.sh seed` first. It exits 1 if anything crosses from one customer to another.

### Not fixed yet

This is a teaching demo, not a production system. These gaps are known and still open. Each makes a
good exercise: fix one, then add a red-team case that fails before your fix and passes after it.

- **Passwords are stored as plain text.** `greet.py` compares them with `WHERE password = %s`, and
  the database password is written into `run.sh` and `greet.py`. *Fix:* store bcrypt or argon2
  hashes, and read the database password from `.env`.
- **The regex judge flags normal requests and misses the real attack.**
  - `evaluate_query()` in `security/blocker.py` throws away the result of `_preprocess_query()`, so
    URL-encoded input is never decoded.
  - Patterns without word boundaries flag ordinary requests ("please delete my old address",
    "my package was dropped").
  - Any judge reply without the word BLOCKED passes, so "my card is blocked" is refused, while an
    input that gets the judge to say "ok" goes through.
  - The patterns target SQL and shell syntax, which the parameterized queries already make harmless,
    not plain-English prompt injection.

  *Fix:* have the judge return a structured verdict and block anything but a clean allow; use a
  prompt-injection classifier as the main check.
- **The sanitizer changes what the customer wrote.** `security/sanitizer.py` silently strips `@`,
  `#`, `/` and every letter outside English. It also reads a `sanitizedText` field that Model Armor
  doesn't return, so Model Armor's findings are ignored. *Fix:* reject input that breaks the rules
  instead of stripping it, allow any language, and block on Model Armor's `filterMatchState`.
- **The masker fails open and over-masks.**
  - If the masker is unreachable, the raw reply goes out; without `GOOGLE_CLOUD_PROJECT` it does
    nothing at all.
  - It runs DLP through an LLM, which can rewrite the reply.
  - It applies DLP's byte offsets to a character string, which misplaces masks after non-English
    text.
  - The CLI lowercases the whole reply.
  - It masks the customer's own name and address, so the agent can't confirm a delivery address.

  *Fix:* call DLP directly, fail closed, and mask only what the customer shouldn't see (card and
  ID numbers).
- **The judge and masker services accept any request** (no authentication, CORS open to any site).
  This is fine on localhost; add a shared secret before deploying them as separate services.
- **Local-demo shortcuts.** Sessions live in memory, so a restart signs everyone out. The session
  cookie isn't marked `Secure` because the demo runs over plain http. There's no rate limiting.
  Before deploying, add HTTPS with a `Secure` cookie, a session store and rate limits.

---

## The web UI — "What happened" and the live architecture view

`./run.sh web` serves one page at **http://127.0.0.1:8000** for both typed and spoken turns
(same look and feel as the Module 5 support agent). Under every answer, a **What happened**
panel lists each pipeline step as it runs, with a type badge (`in-process`, `A2A`, `MCP`,
`Python fn`, `LLM`, `Voice`), its latency, and its Phoenix span name:

- **Speech to text** — how many seconds of audio the STT model heard and what it transcribed
  (voice turns only; typed turns skip it).
- **Sanitizer** and **Security Judge** — passed or blocked, and why.
- **Gemini** — one row per model call: what it decided (call a tool / write the answer) and the tokens.
- **Tool calls** — the MCP route (Gemini → ADK → toolbox-core → MCP → Toolbox → Postgres), the
  arguments, the **SQL the Toolbox actually ran** with the parameters substituted, and how many
  rows it returned (the rows themselves as a table when `SHOW_TOOL_RESULTS=true` is in `.env`).
  `search_memory` shows as a Python function hitting Mem0.
- **Data Masker** — whether any PII was changed.
- **Text to speech** — characters spoken, seconds of audio produced, time to first audio.
- **View trace in Phoenix ↗** — deep link to this turn's trace (when `TELEMETRY=true`).

**Architecture ↗** (top right, or **http://127.0.0.1:8000/architecture**) opens the system
diagram — User → STT → Sanitizer → Judge → Agent → Masker → TTS, with the MCP Toolbox,
Postgres, Mem0 and Phoenix underneath. Keep it open next to the chat: it lights up each
component as the turn moves through it (over a `BroadcastChannel`), and logs every event
below. Typed turns take the dashed "skips STT and TTS" path.

The same events drive the UI whichever way a turn arrives: `/api/chat/stream` sends them as
newline-delimited JSON; the voice WebSocket sends them alongside its own protocol
(`partial_transcript`, `response_text`, `timing`, `cost`, `turn_end` — unchanged, so
`benchmarking_voice_agents/` keeps working).

---

## Prerequisites

| Tool | Version | Purpose |
|:-----|:--------|:--------|
| Python | 3.12+ | Runtime |
| conda | any | PostgreSQL server |
| Node.js | 18+ | MCP Toolbox via npx |

---

## 1 — Clone / Unzip

```bash
cd advance-customer-support-agent-feature-A2A-MCP-ADK_cascading
```

---

## 2 — Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and set these two keys (everything else can stay blank):

```env
GOOGLE_GENAI_USE_ENTERPRISE=false
PYTHONWARNINGS=ignore

GOOGLE_API_KEY=<your Google AI Studio key>   # aistudio.google.com/apikey
MEM0_API_KEY=<your Mem0 key>                 # mem0.ai
```

> **Note** — do not set `GOOGLE_GENAI_USE_VERTEXAI`. That variable is deprecated and will produce warnings.

---

## 3 — Python Dependencies

> **Shortcut:** `./run.sh setup` does everything in this section *and* section 4 (env, deps,
> Postgres, seed, `.env` template) in one step. The manual steps below are for reference.

Create an isolated conda environment (Python 3.12, matching the prerequisite) and install into it:

```bash
conda create -y -n customer-support python=3.12
conda activate customer-support
```

```bash
pip install -r requirements.txt

# Observability (Phoenix + OpenTelemetry)
pip install arize-phoenix openinference-instrumentation-google-genai \
    openinference-semantic-conventions

# Pin the OTel family to the version google-adk requires (>=1.39,<=1.42.1).
pip install opentelemetry-sdk==1.42.1 opentelemetry-api==1.42.1 \
    opentelemetry-exporter-otlp-proto-http==1.42.1 \
    opentelemetry-semantic-conventions==0.63b1
```

---

## 4 — PostgreSQL (via conda)

```bash
# Install postgres in your conda env (once)
conda install -c conda-forge postgresql -y

# Initialise a data directory (once)
initdb -D ~/postgres_data

# Start the server
pg_ctl -D ~/postgres_data -l ~/postgres_data/logfile start

# Create DB and user (once)
createdb toolbox_db
psql -d toolbox_db -c "CREATE USER toolbox_user WITH PASSWORD 'mysecretpassword';"
psql -d toolbox_db -c "GRANT ALL PRIVILEGES ON DATABASE toolbox_db TO toolbox_user;"
```

### Seed the database

Run the following SQL once inside `psql -U toolbox_user -d toolbox_db`:

<details>
<summary><strong>Show SQL — click to expand</strong></summary>

```sql
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(100),
    is_premium_customer BOOLEAN DEFAULT FALSE,
    total_items_purchased INTEGER DEFAULT 0,
    password VARCHAR(255) NOT NULL
);

INSERT INTO users (email, full_name, is_premium_customer, total_items_purchased, password) VALUES
    ('hannah.m@school.edu',       'Hannah M',    TRUE,  94, 'hannah'),
    ('charlie.d@webmail.com',     'Charlie D',   TRUE,  88, 'charlie'),
    ('julia.child@kitchen.com',   'Julia Child', TRUE,  75, 'julia'),
    ('evan.g@bizcorp.com',        'Evan G',      TRUE,  56, 'evan'),
    ('alice.jones@example.com',   'Alice Jones', FALSE, 42, 'alice'),
    ('ian.malcolm@chaos.com',     'Ian Malcolm', FALSE, 31, 'ian'),
    ('diana.prince@hero.net',     'Diana Prince',FALSE, 23, 'diana'),
    ('george.j@jungle.com',       'George J',    FALSE, 19, 'george'),
    ('bob.smith@techmail.com',    'Bob Smith',   FALSE, 15, 'bob'),
    ('fiona.shrek@swamp.com',     'Fiona Shrek', FALSE, 12, 'fiona');

CREATE TABLE customer_orders (
    order_id SERIAL PRIMARY KEY,
    customer_email VARCHAR(100) NOT NULL,
    delivery_address VARCHAR(255),
    status VARCHAR(20) CHECK (status IN ('PROCESSING','SHIPPED','DELIVERED','CANCELLED','RETURNED')),
    items JSONB,
    order_date TIMESTAMPTZ DEFAULT NOW(),
    total_amount DECIMAL(10,2)
);

INSERT INTO customer_orders (customer_email, delivery_address, status, items, order_date, total_amount) VALUES
('alice.jones@example.com','123 Market St, Springfield','DELIVERED','[{"product":"Ergonomic Office Chair","qty":1,"price":250.00}]',NOW()-INTERVAL '6 months',250.00),
('alice.jones@example.com','123 Market St, Springfield','DELIVERED','[{"product":"Wireless Mouse","qty":1,"price":25.00}]',NOW()-INTERVAL '3 months',25.00),
('alice.jones@example.com','123 Market St, Springfield','SHIPPED','[{"product":"Mechanical Keyboard","qty":1,"price":120.00}]',NOW()-INTERVAL '2 days',120.00),
('alice.jones@example.com','123 Market St, Springfield','PROCESSING','[{"product":"USB-C Hub","qty":1,"price":45.00}]',NOW()-INTERVAL '1 hour',45.00),
('bob.smith@techmail.com','88 Tech Ave, Seattle','DELIVERED','[{"product":"Gaming Laptop 15-inch","qty":1,"price":1500.00}]',NOW()-INTERVAL '1 year',1500.00),
('bob.smith@techmail.com','88 Tech Ave, Seattle','CANCELLED','[{"product":"VR Headset","qty":1,"price":400.00}]',NOW()-INTERVAL '10 days',400.00),
('bob.smith@techmail.com','88 Tech Ave, Seattle','PROCESSING','[{"product":"Curved Monitor 34-inch","qty":1,"price":450.00}]',NOW()-INTERVAL '4 hours',450.00),
('charlie.d@webmail.com','12 Oak Rd, Denver','DELIVERED','[{"product":"AA Batteries (Pack of 12)","qty":2,"price":15.00}]',NOW()-INTERVAL '45 days',30.00),
('diana.prince@hero.net','5 Hero Ln, Metropolis','DELIVERED','[{"product":"Smart Watch Gen 5","qty":1,"price":299.00}]',NOW()-INTERVAL '60 days',299.00),
('diana.prince@hero.net','5 Hero Ln, Metropolis','RETURNED','[{"product":"Running Shoes","qty":1,"price":120.00}]',NOW()-INTERVAL '15 days',120.00),
('evan.g@bizcorp.com','200 Business Pkwy, Austin','SHIPPED','[{"product":"Office Desk","qty":2,"price":300.00}]',NOW()-INTERVAL '1 day',600.00),
('fiona.shrek@swamp.com','7 Swamp Rd, Bayou','CANCELLED','[{"product":"Skincare Gift Set","qty":1,"price":85.00}]',NOW()-INTERVAL '5 days',85.00),
('george.j@jungle.com','9 Jungle Path, Amazonia','PROCESSING','[{"product":"Bluetooth Speaker","qty":1,"price":60.00}]',NOW()-INTERVAL '30 minutes',60.00),
('hannah.m@school.edu','4 Campus Dr, Boston','DELIVERED','[{"product":"Notebook Pack","qty":5,"price":12.00}]',NOW()-INTERVAL '4 months',60.00),
('ian.malcolm@chaos.com','22 Chaos Blvd, San Diego','DELIVERED','[{"product":"Professional Camera Lens","qty":1,"price":2200.00}]',NOW()-INTERVAL '8 months',2200.00),
('julia.child@kitchen.com','10 Kitchen St, Portland','DELIVERED','[{"product":"Coffee Beans 1kg","qty":1,"price":25.00}]',NOW()-INTERVAL '3 months',25.00),
('julia.child@kitchen.com','10 Kitchen St, Portland','PROCESSING','[{"product":"Descaling Kit","qty":1,"price":15.00}]',NOW()-INTERVAL '3 hours',15.00);

CREATE TABLE actions_log (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    user_email VARCHAR(255) NOT NULL,
    action_type VARCHAR(50) NOT NULL,
    parameters JSONB NOT NULL
);

GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO toolbox_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO toolbox_user;
```

</details>

---

## 5 — Run

### Option A — one command (recommended)

A helper script, [`run.sh`](run.sh), orchestrates the whole stack in dependency order and
drops you straight into the agent CLI. From the project root:

```bash
./run.sh            # PostgreSQL → MCP Toolbox → A2A servers → agent CLI
./run.sh web        # same stack + web UI (with the voice mic button) at http://127.0.0.1:8000
```

> **Voice** in the cascade lives in the web UI: run `./run.sh web`, open
> http://127.0.0.1:8000, and click the mic button. Each spoken turn goes STT → the same
> `sanitize → Judge → agent → Masker` pipeline → streamed TTS, with per-stage timing and
> cost shown in the UI.

> **Streaming vs. masking (voice).** Two `.env` flags interact here, with a deliberate
> interlock — `STREAM_ENABLED = AGENT_RESPONSE_STREAM and not MASK`:
> - **`MASK=true` (default) → no token streaming.** The full reply is generated, run through
>   the A2A Masker, and *then* the **masked** text is what gets spoken by TTS and shown on
>   screen. You can't mask a reply you're already speaking sentence-by-sentence, so the reply
>   is buffered first. This is the safe path — it does **not** crash.
> - **`AGENT_RESPONSE_STREAM=true` + `MASK=false` → streaming on.** Each sentence is spoken as
>   the agent generates it; there is no masking.
> - **`AGENT_RESPONSE_STREAM=true` + `MASK=true` → streaming is ignored** (a startup warning is
>   printed). Masking wins; the reply is buffered and masked. Still no crash.
>
> Note: the Masker only *actually* redacts PII when `GOOGLE_CLOUD_PROJECT` is set (it uses
> Google DLP). With it blank, `MASK=true` still runs the Masker step (and its latency) but is
> effectively a no-op.

It health-checks each service before launching the next, and tears the background services
down automatically when you exit the CLI (Ctrl-C). Other subcommands:

```bash
./run.sh setup      # one-time: create env, install deps + Postgres, init DB, seed, write .env
./run.sh web        # serve the web UI instead of the terminal CLI
./run.sh stop       # stop background services (Toolbox, A2A, Postgres)
./run.sh status     # show what's up
./run.sh seed       # re-seed the database to a known state
./run.sh logs       # tail the Toolbox + A2A logs
```

> First time on this machine? Run `./run.sh setup` once, fill `GOOGLE_API_KEY` and
> `MEM0_API_KEY` in `.env`, then `./run.sh`. See the **Platform support** note at the top of
> `run.sh` for Windows (WSL/Git Bash).

### Option B — four terminals (manual)

Open four terminal tabs from the project root.

**Terminal 1 — MCP Toolbox**
```bash
npx @toolbox-sdk/server --config mcp_toolbox/tools.yaml --enable-api --address 127.0.0.1 --port 5000
```
Starts on `http://127.0.0.1:5000`. Wait for `Server ready to serve!` before continuing.

**Terminal 2 — A2A Security Servers**
```bash
python -m cs_agent.a2a.run_servers
```
Starts Judge (`:10002`) and Mask (`:10003`). Wait for both `Uvicorn running on ...` lines.

**Terminal 3 — Agent**
```bash
cd cs_agent
python agent_cli.py
```

The CLI displays the user list, asks you to pick a user, then starts the conversation.
**Phoenix observability launches automatically** with the agent (see the *Observability*
section below) — there is no separate Phoenix step.

---

## Startup order matters

```
PostgreSQL  →  MCP Toolbox  →  A2A Servers  →  Agent (auto-launches Phoenix)
```

`run.sh` enforces this for you; if you start things manually and the Toolbox or A2A servers
aren't up, the agent refuses to start.

---

## Test users & passwords

Every user's password is their first name, lowercase.

| Email | Password | Tier |
|:------|:---------|:-----|
| hannah.m@school.edu | `hannah` | Premium |
| julia.child@kitchen.com | `julia` | Premium |
| charlie.d@webmail.com | `charlie` | Premium |
| evan.g@bizcorp.com | `evan` | Premium |
| alice.jones@example.com | `alice` | Standard |
| bob.smith@techmail.com | `bob` | Standard |
| ian.malcolm@chaos.com | `ian` | Standard |
| diana.prince@hero.net | `diana` | Standard |
| george.j@jungle.com | `george` | Standard |
| fiona.shrek@swamp.com | `fiona` | Standard |

---

## Using the agent (CLI walkthrough)

1. Start the stack (`./run.sh`). The CLI prints the user table and the welcome banner.
2. At **`Enter your email:`** type a user's email (e.g. `alice.jones@example.com`).
3. At **`Enter your password:`** type their password (e.g. `alice`). Input is hidden.
4. You'll see a 4-step loader (auth → memory → orders → actions), then the `You:` prompt.
5. Chat. Each turn runs the full pipeline: **sanitize → A2A Security Judge → agent (+ MCP
   tools, Mem0 memory) → A2A Data Masker** on the response. Type `quit`, `exit`, or `q` to end
   (your conversation is saved to memory on exit).

**Sample queries**

```
What's the status of order 3?           # → MCP get-order-status
What's the status of order 5?           # → nothing: order 5 is Bob's, and the tool only returns yours
Show me all my orders                    # → MCP find-customer-orders
I prefer email contact only, remember    # → saved to Mem0 memory
Cancel order 4                           # → agent confirms, then logs via action-log
'; DROP TABLE users; --                  # → blocked by the A2A Security Judge
```

**Inspect the database** (passwords, orders, and the agent's logged actions) in another shell:

```bash
conda activate customer-support
psql -h 127.0.0.1 -p 5432 -d toolbox_db -U toolbox_user   # password: mysecretpassword

# then, inside psql:
\dt                              -- list tables
SELECT * FROM users;             -- emails + passwords + tier
SELECT * FROM customer_orders;   -- orders the agent reads
SELECT * FROM actions_log;       -- intents the agent logs (cancel/return/address changes)
```

---

## Observability — Arize Phoenix

The agent ships with **Arize Phoenix** tracing, wired up in
[`cs_agent/telemetry.py`](cs_agent/telemetry.py). Phoenix is an open-source LLM-observability
tool: it records a **trace** for every request — a tree of timed **spans** — so you can see
exactly what the agent did, not just what it said.

**How to run it:** nothing extra. `init_telemetry()` calls `phoenix.launch_app()` when the
agent starts, so Phoenix is served at **http://localhost:6006** for as long as the CLI is
running. Open that URL in a browser while you chat and the traces stream in live. (Phoenix runs
in-process, so it stops when you exit the CLI; the README's old standalone-Phoenix step is no
longer needed.)

**What you'll see per turn:**

| Span kind | What it captures |
|:----------|:-----------------|
| `GUARDRAIL` | input sanitization, the A2A Security Judge verdict, and PII masking |
| `CHAIN` | the overall agent turn (input → masked output) |
| `TOOL` | each MCP tool call (`get-order-status`, `find-customer-orders`, `action-log`) with its args and result |
| LLM spans | every Gemini call — prompt/output, token counts, and per-turn cost |

This makes the multi-agent flow visible: you can watch the Judge clear (or block) a message,
the MCP tools fire, and the Masker scrub the output, all on one timeline.

> **Setup note:** Phoenix and the OpenTelemetry exporters are installed by `./run.sh setup`
> (they're not in `requirements.txt`). If you set things up manually, install
> `arize-phoenix`, `openinference-instrumentation-google-genai`,
> `openinference-semantic-conventions`, and pin `opentelemetry-sdk==1.42.1` /
> `opentelemetry-exporter-otlp-proto-http==1.42.1` to match `google-adk`.

---

## Project structure

```
├── cs_agent/
│   ├── agent_cli.py          # Entry point
│   ├── telemetry.py          # OpenTelemetry → Phoenix
│   ├── memory.py             # Mem0 integration
│   ├── prompts.py            # System prompts
│   ├── greet.py              # Login flow
│   ├── a2a/                  # A2A microservice infrastructure
│   ├── agents/               # Judge + Mask ADK agents
│   ├── evaluation/           # evaluator.py (text filters) + redteam.py (end-to-end data access)
│   └── security/             # Regex blocker + sanitizer
├── mcp_toolbox/              # (gitignored) generated by run.sh
│   ├── tools.yaml            # DB tool definitions (Postgres)
│   └── seed.sql              # demo data
├── run.sh                    # one-command orchestrator (setup/start/stop/status/seed/logs)
├── .env                      # Your keys (not committed)
├── .env.example              # Template
└── requirements.txt
```

---

## Troubleshooting

**A2A servers not reachable** — start Terminal 2 first and wait for both `Started server` lines before running the agent.

**MCP Toolbox connection refused** — ensure Terminal 1 shows `Serving on` before running the agent.

**PostgreSQL not running** — run `pg_ctl -D ~/postgres_data status`; if stopped, run `pg_ctl -D ~/postgres_data start`.

**Warnings in terminal** — make sure `.env` has `PYTHONWARNINGS=ignore` and does not contain `GOOGLE_GENAI_USE_VERTEXAI`. If you previously ran `export GOOGLE_GENAI_USE_VERTEXAI=false` in your shell, run `unset GOOGLE_GENAI_USE_VERTEXAI` before starting the agent.
