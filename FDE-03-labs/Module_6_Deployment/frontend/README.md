# Frontend: the support desk page

The page the class opens on their phones. You sign in with the class account, ask about an order, and watch the Module 5 Workflow run on a real server: Sanitize, Security Judge, Guardrail, the support agent with its MCP tools, Data Masker, Finish.

It is a Next.js app (App Router, TypeScript, Tailwind). It holds no secrets and has no API of its own: the browser talks straight to the backend's gateway.

## Run it

You need Node 24.

```
npm install
npm run dev
```

Open http://localhost:3000. You should see the sign-in page, with the class account's email already filled in.

The page needs the backend running at `http://localhost:4000` (from `docker compose up` in the folder above). No backend yet? Use the mock (next section).

## Work without the backend: the mock

`mock-api.mjs` is a fake backend with scripted answers. It needs no packages and no OpenAI key.

```
node mock-api.mjs
```

It listens on port 4000. Sign in as `alice.jones@example.com` with the password `test`. "DROP TABLE" is stopped by the Security Judge and "poem" by the Guardrail, so you can see the blocked look. To see the error messages, send `/401`, `/429`, `/budget`, `/busy`, `/timeout` or `/404`.

The mock is for working on the page only. It is not in the Docker image.

## The one setting: `NEXT_PUBLIC_API_URL`

Where the backend is. Copy `.env.example` to `.env.local` to change it. Default: `http://localhost:4000`.

**It is baked in at build time.** `npm run build` writes the value into the browser's JavaScript, so the server can't change it when it starts. That is why it is a Docker build argument:

```
docker build --build-arg NEXT_PUBLIC_API_URL=http://localhost:4000 -t support-web .
docker run --rm -p 3000:3000 support-web
```

`compose.yaml` sets it for local runs, and `fly.toml` sets it (`[build.args]`) for Fly. Changing it means building the image again.

## Check it

```
npm run lint
npm run build
npm run start
```

`npm run build` should finish with no errors. `npm run start` serves the built page on port 3000.

## What's where

| Path | What |
|---|---|
| `app/page.tsx` | `/`: sign in |
| `app/chat/page.tsx` | `/chat`: the chat |
| `components/` | `SignIn`, `Chat` (one column and a composer, like a chat app), `Message`, `Steps` (the live status line, and the steps toggle under each answer), `SuggestedQuestions` (only on an empty chat) |
| `lib/api.ts` | every call to the backend, and the small stream reader |
| `lib/session.ts` | keeps the sign-in token in `sessionStorage` (gone when the tab closes) |
| `lib/pipeline.ts` | turns stream events into the steps' state |
| `Dockerfile` | three stages: install, build, run `server.js` as the `node` user |
| `fly.toml` | the Fly app `fde-m6-support-web` |

## How an answer arrives

The page sends `POST /api/chat` with the token in the `Authorization` header. The answer comes back as a stream of events (`session`, `step`, `tool`, `answer`, `done`, or `error`). The browser's `EventSource` can't send a POST or a header, so `lib/api.ts` reads the stream with `fetch` and parses the `event:` and `data:` lines itself.
