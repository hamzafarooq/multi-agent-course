# FDE Cohort 3 (2026-04): assignments

Graded assignments for cohort 3 of the Forward Deployed Engineering Bootcamp. Each one is a
scaffold: you build the part the assignment teaches, then prove it with an evaluation from a real
run. 2A provides the data, the contract, the guardrails, a grader and a viewer; Assignment 3 a
README and a starter.

New to how these are structured? Read [`START_HERE.md`](../START_HERE.md) once. How to hand
in: [`SUBMISSION.md`](../SUBMISSION.md). You always hand in a video of what works and its eval
outcome, never code. Assignment 2A does it with **one Vercel URL** (the product at `/`, the eval
and an embedded demo video at `/evals`); Assignment 3 with **a Loom video and a link to the eval
report in your repo**; 2B with a demo video and its six spec docs.

| # | Assignment | Modules | You build | Core skills |
|---|---|---|---|---|
| 1 | **Leading without authority** | 1 | A short write-up, announced in class (no folder here) | Communication, influence |
| 2A | [**Procurement audit planner**](Assignment_1_Ledger/) | 1–2 | The harness: three skills, three sub-agents, a three-member agent team, one QA check, and your decisions at two human gates | Skills, sub-agents, human-in-the-loop gates, agent teams, least-privilege tools, deterministic guardrails, evals |
| 2B | [**A sub-agent product team**](Assignment_1_Sprint_Zero/) (the Sprint Zero kit) | 1–2 | A working app from a reference product of your choice: your scope, your review of the six generated specs, and a core loop that passes QA | Scoping, spec-driven builds, sub-agent orchestration, API contracts, browser QA |
| 3 | [**An agent that can find things**](Assignment_3_Agentic_RAG/) | 4–5 | One ADK 2.0 agent over your documents, your videos and the web (Tavily or SerpApi), Part A in Module 4; your SQL database through an MCP server, Part B in Module 5. Part 1 of the final project | Agentic RAG, video RAG, MCP, read-only tools, source-checked status, Phoenix traces |

**2B is open ended:** you pick the product, and there is no rubric, grader or eval skill. You
submit a demo video and the six spec docs. The two sections below describe 2A and the
assignments that follow it.

Assignment 3 is Part 1 of the final project, with its own Part A (Module 4) and Part B
(Module 5). The rest of the final project (Module 6, demoed on Demo Day) lands here as the course
reaches it.

Assignment 3 is graded as its README says: your eval report against the targets (45%), your
graded questions (15%), the video (40%), and safety as a must-pass.

## How Assignment 2A is graded


- **A measurable rubric** (`eval/rubric.json`): about eighty points scored by arithmetic over
  your run, twenty by a person (your design and the interview on it, the trajectories you read,
  the video).
- **A live test on something you did not build for**: rules the answer key does not cover,
  checked by you against the source.
- **Bars declared before you run** (`benchmark/sla.json`, `expectations.json`). They never move.
- **The URL proves itself.** The grader re-derives your numbers from your deployment. A number
  it cannot reproduce is fabricated, and that is an automatic fail.
- **Feedback cites rule IDs, then evidence.** See the quality bar in the course
  [README](../README.md#the-quality-bar-how-work-is-judged-and-how-to-give-feedback).

## How to work through 2A

1. Read the assignment's `README.md`, then its `PRD.md`.
2. Copy `DESIGN.template.md` to `DESIGN.md` and answer it before you build.
3. Build one TODO at a time; prove each with the tool its stub names.
4. Run the evaluation constantly, not at the end.
5. Deploy, run the assignment's eval skill, and submit the URL.
