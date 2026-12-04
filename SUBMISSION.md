# Submission Guidelines

One rule for every assignment in this course: **you submit a video of what works and its eval
outcome, never code.**

New to how these assignments are structured? Start with
[`START_HERE.md`](START_HERE.md).

## What you submit

| Assignment | You submit |
|---|---|
| **Assignment 3** | **A Loom video** showing what works, and **a link to your eval report**, a file in your repo. Its README says what the video must show |
| **Final project** | Demoed live on Demo Day; its hand-in comes with its brief |
| **Assignment 2A** (procurement audit planner) | **A Vercel link** whose `/evals` page carries the eval and the video, as below |
| **Assignment 2B** (the sub-agent product team) | A demo video and the six spec docs, as its README says |

Nobody reads your source to grade you. **No zip, no code.**

### Assignment 2A: one Vercel link

The app must have two things a grader can open without asking you anything:

| Route | What it is |
|---|---|
| `/` | The working product. The grader uses it exactly the way a user would. |
| `/evals` | A sub page rendering your **Product Evaluation**: the scored rubric with evidence, the benchmark numbers against the declared SLA, the quality-gate results, your design decisions, the two trajectories you read, and your 60 to 90 second demo video (embedded). |

Behind the page, `GET /evals/report.json` returns the same thing machine-readable, so the grader's
tooling can pull it. Its shape:

```jsonc
{
  "assignment": "2A",
  "student": "Priya Nair",
  "video": "https://youtu.be/…",
  "design": { /* the five questions: components, responsibilities, communication, state, trade-offs */ },
  "deployedAt": "2026-09-19T18:02:11Z",
  "rubric":  { /* eval/report.json: per-criterion points, status, evidence */ },
  "bench":   { /* benchmark output: percentiles, grounding, recall, cache, cost, pass: true */ },
  "quality": { /* reports/quality.json from quality/check.mjs: rule results, errors, warnings */ },
  "trajectories": {
    "successful": { "requestId": "req_…", "steps": [ /* every tool call, in order */ ], "notes": "what it taught me" },
    "failing":    { "requestId": "req_…", "steps": [ /* … */ ], "notes": "what it taught me" }
  }
}
```

The `/evals` page is **not** something you hand-write. Your project's eval skill
(for example `/fde-ledger-eval`) runs the gates against the deployed app and writes
`report.json`; the provided UI renders it. Numbers on that page come from a real run.
**Fabricated numbers are an automatic fail.**

## Where and when

Post your links where your instructor tells you (the Maven assignment, or the cohort channel).

| Assignment | Modules | Due |
|---|---|---|
| 1: leading without authority | 1 | announced in class |
| 2A or 2B | 1–2 | announced in class |
| 3, Part A: documents, video and the web | 4 | before Module 5 |
| 3, Part B: your database through MCP | 5 | announced in Module 5 |
| Final project (a problem of your choosing) | 6 | demoed live on Demo Day |
| Voice agent (workshop project) | Workshop | announced in class |

**Assignment 2A:** your app must be **up when it is graded**. Graders run the eval against your URL during the
grading window, so a sleeping or broken deploy scores what it shows.

**Where each piece lives (Assignment 2A).** Only the first row is fixed:

| Piece | Host | Fixed? |
|---|---|---|
| The UI | **Vercel** — this URL is the submission | Yes |
| Your public API / gateway | Vercel functions, Fly.io, Render, anywhere reachable | Your choice |
| Anything holding provider keys | Anywhere **not** publicly reachable | Your choice, but it must not be public |
| Your database | Wherever your assignment specifies | Per assignment |

Deployment choice does not affect your grade, with one exception: a service that holds keys
or enforces a spend cap must not be reachable from the internet, because a cap that can be
bypassed by calling the service directly is not a cap. That is a red line, not a preference.

## Before you post a Vercel link (Assignment 2A)

- [ ] `/` works for a stranger with no setup: fresh browser, no local services.
- [ ] `/evals` renders, `/evals/report.json` returns valid JSON, and every number on it came from a run against **this** deployment.
- [ ] The video is embedded and shows the product doing the assignment's required flow in 60 to 90 seconds.
- [ ] The **design section** answers the five questions in your words: components, responsibilities, communication, state, trade-offs. Write it before you build; paste it into your eval config so it lands on the page.
- [ ] Both **trajectories are readable on the page**, every step of one successful and one failing run, with what each taught you. This is the human gate; a page without them cannot score those points.
- [ ] No secrets are reachable from the deployed app. Keys live in the host's environment, never in client-side JavaScript, never echoed by an endpoint.

## How you get feedback

Reviews cite **rule IDs, then evidence**, per the [quality bar](README.md#the-quality-bar-how-work-is-judged-and-how-to-give-feedback):
"`A1`: the fetch on step 3 failed and returned an empty string the model read as a normal result."
Expect that shape, and use it when you review a classmate. Feedback lands as comments on your
submission within the following week. For 2A, the rubric rows marked Fail or Partial tell you what
to fix first; for Assignment 3, the targets in its README you missed.

## Resubmission and lateness

- Before the deadline, change your work as often as you like. For 2A the grader takes what the
  URL shows at grading time; for Assignment 3, the video and report you last posted.
- One resubmission is allowed after feedback, within one week. 2A: redeploy, re-run the eval,
  repost the same URL. Assignment 3: post a new Loom link and a new report link.
- Late without notice: graded on the eval alone (2A: the rubric's automated rows; Assignment 3:
  the report). Talk to the
  instructor before the deadline if you need more time; life happens, silence doesn't.

## Per-assignment specifics

Each assignment's README says what the video must show and how the eval runs:
[Assignment 2A](FDE-03-assignments/Assignment_1_Ledger/README.md#how-you-submit) (eval skill
`/fde-ledger-eval`), [Assignment 3](FDE-03-assignments/Assignment_3_Agentic_RAG/README.md#hand-in)
(a Loom video and your `run_questions.py` report), and the
[voice agent](fde-past-assignments/Assignment_2_voice_agent/README.md). The final project's
brief lands as the course reaches it. Where an older README asks you to push a repo for grading,
read it as: submit the video and the eval, and the code stays yours.

## Why no code

Three reasons, and none of them is that the code doesn't matter.

1. **Working is a harder claim than code.** Source can look immaculate and not work. A video of it working, with an eval that ran against it, cannot.
2. **It's the forward-deployed reality.** Customers judge the thing that's up, not the branch.
3. **It keeps the evidence honest.** Every number in your eval came from a real run of your agent. That is the [quality bar](README.md#the-quality-bar-how-work-is-judged-and-how-to-give-feedback)'s first law: a thing that ran is not a thing that worked.

Your eval report sits in your repo, so share that repo with the course staff (or make it public). Bring the code to office hours when you want a pair of eyes on the code itself; that's a conversation, not a submission.
