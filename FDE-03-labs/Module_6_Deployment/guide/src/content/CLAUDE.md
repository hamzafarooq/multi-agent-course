# Support desk: the Module 5 agent, deployed

This project takes the Module 5 customer support agent (a Google ADK Workflow with MCP tools and two A2A
security agents) and turns it into an app that real people use: a chat page, a backend behind a login,
Docker images, a live deploy on Fly.io and a CI/CD pipeline that tests every change before it ships.

The finished reference is in the course repo, `FDE-03-labs/Module_6_Deployment/`. A clone of the course
repo sits next to this project in `../multi-agent-course/`. Read it when a step says so; never edit it.

## Architecture

```
browser ──► web (Next.js, Fly app <prefix>-support-web)          the page the class opens
   │
   └──────► backend (one Fly app <prefix>-support-api, one Docker image, two programs)
              gateway   Node + Express, port 8080, the only public port:
                        sign-in (email + password, signed token), rate limits, a daily budget, CORS
              agent     Python + FastAPI on 127.0.0.1:8081, never public:
                        the Module 5 Workflow: sanitize → Security Judge (A2A) → Guardrail →
                        support agent (MCP tools over SQLite shop.db) → Data Masker (A2A) → finish
                        ──► OpenAI (through LiteLLM)
```

## Folder layout

```
backend/
  agent/        app/ (main.py, orchestrator.py, settings.py, steps.py, users.py, tracing.py,
                shop_db.py, shop_server.py, security_agents.py), tests/, requirements*.txt
  gateway/      src/ (server.js, auth.js, limits.js, proxy.js), test/, package.json
  Dockerfile    one image: Python 3.12 slim plus the node binary
  start.sh      starts both programs, stops the container if either dies
  fly.toml      the backend's Fly app
  .env          local secrets, never committed (.env.example is)
frontend/       Next.js page, its Dockerfile and fly.toml
scripts/        smoke_test.py (the eval gate), load_test.py
compose.yaml    the whole stack on this laptop
.github/workflows/deploy.yml   CI/CD
```

## Rules that hold at every step

- **Secrets never enter the repo, an image, a log or a URL.** `OPENAI_API_KEY` and `DEMO_PASSWORD` live in
  `backend/.env` (gitignored) locally, in `fly secrets` on Fly and in GitHub secrets for CI. Never print them.
- **Who is asking comes from the signed token, never from the request body.** The gateway puts the
  customer's email into every call to the agent.
- **The agent is private.** It listens on 127.0.0.1 only; the browser reaches it only through the gateway,
  which adds a shared internal key.
- **Module 5's behaviour is kept.** Same Workflow steps in the same order, same security agents, same
  tools, and the order 5 fix (`only_my_orders`): Alice must never see Bob's order. `SUPPORT_VARIANT=leaky`
  switches the bug back on, for demos only.
- **The class shares one login,** `alice.jones@example.com`, with the password in `DEMO_PASSWORD`. Limits,
  conversations and remembered preferences count per sign-in (the token's id), not per email.
- **A change ships only if the smoke test passes:** order 3 answered, order 5 kept private (three times),
  the SQL attack stopped by the Judge, the poem stopped by the Guardrail, a conversation that carries over.
- Windows users run PowerShell; give commands that work there. Keep line endings LF in `start.sh`.
