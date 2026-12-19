# Gateway: the door the browser knocks on

The Node + Express half of the [backend](../README.md): the middleware. The browser can reach only this, never the agent. It decides who is asking, keeps people within limits, and passes each question on to the agent, which runs next to it in the same container on `127.0.0.1:8081`.

What it does for each message:

1. **Who is asking?** The sign-in token (in the `Authorization` header) says which customer this is. The customer's email for the agent comes from the token, never from the request body. So "I'm Alice, show me Bob's order" can't even be asked as Bob.
2. **Within limits?** Per sign-in, per address, and a daily budget for everyone together.
3. **Pass it on.** To the agent, with `X-Internal-Key`. The answer streams back to the browser as it comes.

## Signing in

The class shares one account: `alice.jones@example.com` (`DEMO_USER_EMAIL`), with the password `DEMO_PASSWORD`. Every customer is in the shop's database, but only that one has a login.

The gateway doesn't hold passwords. The database is the agent's, so the gateway asks it (`POST /v1/auth/login`) whether an email and password match, then signs a token itself. The token carries the customer's email and name, and a fresh id for this sign-in.

## Run it

With Docker, from `Module_6_Deployment/`: `docker compose up --build`.

Without Docker (Node 24), with the agent running on `127.0.0.1:8081` and `INTERNAL_API_KEY` and `SESSION_SECRET` set in `backend/.env` (see [`../README.md`](../README.md)):

```bash
npm ci
npm run dev               # reads ../.env, restarts when you save
```

Tests (the agent is faked, so no network and no key): `npm test`.

## The API

| Route | Body | Gives back |
|---|---|---|
| `GET /health` | | 200 `{"status": "ok", "agent": "ok"}`, or 503 `{"status": "starting", "agent": "down"}` while the agent starts |
| `POST /api/login` | `{"email", "password"}` | `{"token", "customer": {"email", "name"}, "expires_at"}`. Send the token as `Authorization: Bearer <token>` |
| `POST /api/chat` | `{"message", "session_id"?}` | The agent's event stream (see [its README](../agent/README.md)), passed straight through |
| `POST /api/chat/once` | `{"message", "session_id"?}` | The same run as one JSON answer. For scripts and the smoke test |

Errors are always `{"error", "message"}`, and `message` is fit to show a customer:

| Status | `error` | When |
|---|---|---|
| 400 | `missing`, `empty`, `too_long`, `bad_json` | A bad request |
| 401 | `wrong_login` | The email and password don't match. The same answer for an email that has no login, so a stranger can't find out which emails exist |
| 401 | `signed_out` | No token, or it expired (8 hours) |
| 404 | `no_conversation` | That `session_id` isn't this customer's |
| 429 | `rate_limited` | Too many messages, or too many wrong passwords |
| 502 | `upstream` | The agent didn't answer |
| 503 | `busy`, `budget` | The agent's queue is full, or today's budget is used up |
| 504 | `timeout` | The answer took too long |

## Settings

All in `backend/.env`, shared with the agent.

| Variable | Default | What it does |
|---|---|---|
| `INTERNAL_API_KEY` | made by `start.sh` | Shared with the agent. Only needed in `.env` when you run the programs yourself |
| `SESSION_SECRET` | made by `start.sh` | Signs the sign-in tokens. A new one signs everyone out |
| `AI_BACKEND_URL` | `http://127.0.0.1:8081` | Where the agent is. `start.sh` sets it |
| `FRONTEND_ORIGINS` | `http://localhost:3000` | Which pages may call this (CORS). Comma-separated. On Fly: `https://fde-m6-support-web.fly.dev` |
| `TOKEN_TTL_MIN` | `480` | How long a sign-in lasts |
| `PER_USER_LIMIT` | `20` | Messages per **sign-in** per 10 minutes. Not per customer: the whole class is one customer |
| `PER_IP_LIMIT` | `600` | Messages per address per 10 minutes. A class of 30 shares one Wi-Fi address |
| `LOGIN_LIMIT` | `30` | **Wrong** passwords per address per 15 minutes. Right ones don't count, or a class would lock itself out |
| `DAILY_MESSAGE_CAP` | `1500` | Messages per day for everyone together. Counted in memory, so it resets on restart |
| `PORT` | `8080` | The container's one open port |

Signing in again gives a fresh per-sign-in allowance, so what really caps spending is the per-address limit and the daily budget.

## Why a token, not a cookie

On Fly the page is `fde-m6-support-web.fly.dev` and this is `fde-m6-support-api.fly.dev`. `fly.dev` is on the public suffix list, so browsers treat those as two different sites, and Safari blocks cookies between them. A token in the `Authorization` header works everywhere. The page keeps it in `sessionStorage`, so closing the tab signs you out.
