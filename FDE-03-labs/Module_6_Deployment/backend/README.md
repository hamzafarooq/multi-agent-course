# Backend: two programs, one container

Everything behind the page, in one Docker image and one Fly app:

| Program | Language | Listens on | Its job |
|---|---|---|---|
| [`gateway/`](gateway/) | Node + Express | port 8080, the only port the container opens | Sign-in, limits, the daily budget, passing questions on. The middleware |
| [`agent/`](agent/) | Python + FastAPI | `127.0.0.1:8081`, inside the container only | The Module 5 Workflow, its MCP server, both A2A security agents, and the shop's SQLite database |

The browser only ever talks to the gateway. The gateway calls the agent over `127.0.0.1`, which nothing outside the container can reach.

## Why two programs in one container

Two programs keep two jobs apart: the gateway decides *who is asking and whether they may*, the agent *answers*. Each is in the language that suits it (the agent framework is Python). One container means one image to build, one app to deploy, one machine to pay for.

The catch: Docker expects one program per container. It watches that program, and stops the container when it ends. With two programs, something has to be that one program. Here it's [`start.sh`](start.sh), about 30 lines of bash:

1. If `INTERNAL_API_KEY` and `SESSION_SECRET` aren't set, it makes fresh random ones. Nothing outside the container needs them.
2. It starts the agent (`uvicorn` on `127.0.0.1:8081`) and the gateway (`node` on port 8080), both in the background.
3. When Docker or Fly asks the container to stop, it passes that on to both.
4. **If either program stops, it stops the other and exits.** Without this, a crashed agent would leave the gateway running and answering "the support desk isn't answering" forever, while the container looked fine. Exiting lets Docker (`restart: on-failure` in compose) or Fly restart the whole thing.

What you give up, compared with two containers:

- **A bigger image:** about 955 MB, with both Python and Node.
- **They restart together.** A change to the gateway restarts the agent too, which takes up to a minute to start.
- **One log, both programs.** Each line says which one wrote it: `"service": "gateway"` or `"service": "agent"`.
- **They can't scale apart.** Fine at this size: the agent is where all the work is.

## The health check

The gateway's `GET /health` asks the agent's `/health` too. It answers 200 only when both are up, and 503 `{"status": "starting", "agent": "down"}` while the agent starts. So the one health check (Docker's `HEALTHCHECK`, Fly's `[[http_service.checks]]`) covers both programs.

## Build and run

From the folder above, `docker compose up --build` does it all. On its own:

```bash
docker build -t support-backend backend
docker run --env-file backend/.env -p 4000:8080 support-backend
curl http://localhost:4000/health      # {"status":"ok","agent":"ok"} after about 30 s
```

Settings live in one file, `backend/.env`, for both programs (copy [`.env.example`](.env.example)). Only two are secrets: `OPENAI_API_KEY` and `DEMO_PASSWORD`.

## Run the two programs yourself, without Docker

Handy while changing code. Set `INTERNAL_API_KEY` and `SESSION_SECRET` in `backend/.env` first (both programs need the same `INTERNAL_API_KEY`). Then, in two terminals:

```bash
cd backend/agent && uvicorn app.main:app --port 8081       # with its .venv active
cd backend/gateway && npm run dev                          # http://localhost:4000 needs PORT=4000 in .env
```

## On Fly

[`fly.toml`](fly.toml): the app `fde-m6-support-api`, one `shared-cpu-1x` machine with 2 GB (after 30 conversations at once: agent 660 MB, its MCP server 75 MB, gateway 95 MB), a health check with 60 s to start. Secrets:

```bash
fly secrets set OPENAI_API_KEY=<your key> DEMO_PASSWORD=<the class password> --app fde-m6-support-api
```
