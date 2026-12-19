# Module 6 deployment: student build guide

A static Astro site (React components, Tailwind) that walks students through deploying the Module 5
support agent: an API, a gateway, Docker, Fly.io and CI/CD, built by prompting Claude Code.

The framework (lesson pages, step ticks, copy buttons, replays, checks) is adapted from Verda Batool's
[procurement-audit-planner](https://github.com/verda-batool/procurement-audit-planner) guide.

## Run it locally

```
npm ci
npm run dev        # http://localhost:4321, live reload
npm run build      # writes dist/
npm run preview    # serves dist/
```

## Edit content

All lessons, steps, prompts, replays and quiz questions are in `src/data/lessons.ts`. The brief that
students hand to Claude Code is `src/content/CLAUDE.md`.

The files the guide shows (Dockerfile, start.sh, both fly.toml, compose.yaml, the workflow) are imported
from the lab itself at build time, so the guide always matches the deployed code. The workflow is
rewritten for a repo whose root is the project (`.github/workflows/deploy.yml`).

Progress is kept in the reader's browser under `m6-deploy-progress-v1`. Renaming a step's `id` resets
that step's tick for everyone.

## Deploy

Live at https://fde-m6-deploy-guide.fly.dev (Fly app `fde-m6-deploy-guide`). The site reads the lab's files
from outside this folder, so it is built here and the image only serves `dist/`:

```
npm run build
fly deploy --remote-only --ha=false
```

The Module 6 pipeline ignores changes under `guide/`, so editing the guide never redeploys the support desk.
