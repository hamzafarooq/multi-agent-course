<div align="center">

# Forward Deployed Engineering Bootcamp
### Build production AI agents, from your first agent loop to a deployed final project

**Six weeks to become a forward deployed engineer: learn how harnesses work, build a search and RAG agent, grow it into a multi-agent system with evals throughout, then ship a final project on a real problem of your choosing.**

[![FDE Bootcamp](https://img.shields.io/badge/Maven-Forward%20Deployed%20Engineering%20Bootcamp%20★%204.9-FF6F61?style=for-the-badge)](https://maven.com/boring-bot/ai-system-design)
&nbsp;
![Shape](https://img.shields.io/badge/6%20Weeks-7%20live%20sessions-2EA043?style=for-the-badge)
&nbsp;
![Assignments](https://img.shields.io/badge/3%20assignments%20%2B%20final%20project-%2B%20a%20voice%20agent-6E40C9?style=for-the-badge)
&nbsp;
[![FDE Companion](https://img.shields.io/badge/FDE-Companion-0F766E?style=for-the-badge)](https://companion.traversaal.ai)
&nbsp;
[![Built with Claude](https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?style=for-the-badge&logo=anthropic&logoColor=white)](https://claude.com/claude-code)

[**FDE Bootcamp on Maven**](https://maven.com/boring-bot/ai-system-design) · [**Companion**](https://companion.traversaal.ai) · [**Curriculum**](#course-curriculum) · [**The assignments**](#the-assignments) · [**What you'll build**](#what-youll-build) · [**Learn with Claude**](#learn-with-claude-ai-tutor) · [**FAQ**](#frequently-asked-questions)

<img width="1000" alt="Forward Deployed Engineering Bootcamp, cohort 2026-04 course outline: six modules (Module 6 is Voice AI, then Deployment and Scaling), Demo Day, three assignments, the final project and the voice agent" src="assets/course-outline-2026-04.png" />

**Cohort 2026-04 · started Nov 14, 2026 · 7 live sessions · 3 assignments + a final project + a voice agent · closing with Demo Day**

</div>

---

This is the official course repository for the **Forward Deployed Engineering (FDE) Bootcamp**, a six-week live course on [Maven](https://maven.com/boring-bot/ai-system-design) taught by [Hamza Farooq](https://www.linkedin.com/in/hamzafarooq/) of [Traversaal.ai](https://traversaal.ai) ([★ 4.9 from 87 ratings](https://maven.com/boring-bot/ai-system-design)). It holds the code, notebooks, labs and project briefs for building production AI agents: the agent loop and harness (with Claude Code), ReAct agents, MCP, Google ADK and A2A, agentic RAG over documents and video, multi-agent systems, real-time voice agents, and deployment and scaling, with evals and observability in every project. The repo is public, so anyone can clone it and work through the material; enrolled students also get the live sessions, feedback on their projects and the [FDE Companion](https://companion.traversaal.ai).

Six modules teach the concepts; the assignments and a final project make you ship them. **6.1 Voice AI**, a 4-hour live session in Module 6, adds a voice agent, **telemetry, observability, and evaluations** run underneath every assignment from the first one on, and the course closes with **Demo Day**, where you demo your final project live. The **[FDE Companion](https://companion.traversaal.ai)** goes alongside every module.

> **Branches are cohort archives.** `main` is always the course as it is being taught now
> (currently cohort 2026-04). Every past cohort is frozen on its own branch and never moves again:
> [`2026-03`](https://github.com/hamzafarooq/multi-agent-course/tree/2026-03),
> [`2026-02`](https://github.com/hamzafarooq/multi-agent-course/tree/2026-02), and `2026-01` before it.
> Clone `main` unless you are deliberately looking at history.

## Key facts

| | |
|---|---|
| **What it is** | A six-week live bootcamp on building and shipping production AI agents, for engineers who want to work as forward deployed engineers |
| **Format** | Seven live sessions on Maven: six modules, a 4-hour Voice AI session (topic 6.1), then Demo Day |
| **Who it's for** | Engineers who already write Python and have called an LLM API |
| **What you ship** | Three assignments, a voice agent, and a final project on a problem you choose, each graded on a demo video and an eval from a real run |
| **Main tools** | Claude Code, Google ADK, MCP, A2A, OpenAI and Gemini models, Arize Phoenix, LiveKit, vLLM on Kubernetes |
| **Instructor** | Hamza Farooq, founder and CEO of Traversaal.ai; formerly at Google and Walmart Labs; adjunct professor at UCLA and UMN |
| **Rating** | ★ 4.9 from 87 ratings on Maven |
| **Current cohort** | 2026-04, started Nov 14, 2026 |
| **This repo** | Public. Clone it and work through it on your own, or with a coding agent as your tutor (`/companion` in Claude Code, [`AGENTS.md`](AGENTS.md) for others) |

## What is a forward deployed engineer?

A **forward deployed engineer (FDE)** is a software engineer who works inside a client's business. They sit with the people who have the problem, find the workflow that costs the most, and build and ship the software that fixes it, usually on the client's own systems. The title comes from Palantir. AI companies, OpenAI and Anthropic among them, now hire FDEs to put models into their customers' production systems, so the job needs agents, retrieval, evals and deployment as much as it needs client skills.

### Why the role needs more than model skills

- **Roles are converging.** AI work now requires system design and production skills, not just prompts.
- **FDEs need AI depth.** Agents, RAG, voice, and orchestration are becoming the core of the job.
- **The model is only one piece.** Reliability, latency, cost, security, and scale decide whether it ships.
- **Industry needs end-to-end builders** who can sit with a client, understand the problem, design, build, and ship.

## By the end of this bootcamp you will be able to

- Work as an **FDE**: find the costly workflow, lead without authority, and communicate with clients.
- Master the **agent loop** and understand what a **harness** does, then build your own.
- Apply **system and product design** across frontend, backend, APIs, data, and deployment.
- Build **ReAct agents** and connect them to the world with **MCP** and **ADK**.
- Engineer **multimodal agentic RAG** across documents and video, measured against **golden datasets**, and size and serve your own model on a GPU.
- Design **multi-agent systems** with **A2A** and orchestration that stay reliable under real load.
- **Deploy and scale** agentic systems and keep them observable under real traffic.
- Build a **real-time voice agent** in 6.1 Voice AI.

## Who this course is for

- **AI / ML engineers** ready to move from prototypes to production.
- **Software / full-stack engineers** building AI-native products and agents.
- **Forward deployed / solutions engineers** solving customer problems with AI.
- **Engineering & product leaders** making better architecture and scaling decisions.
- **Builders** who want to understand the complete system around AI.

## Quick Links

> 🧭 **New here? Read [`START_HERE.md`](START_HERE.md) first.** Ten minutes, once — how an assignment is structured, which files are written for you and which for your
> coding agent, what's yours to decide, and how to drive a build with Claude Code.

**Course modules** (in teaching order):

1. [Module 1: Welcome to the World of FDEs](#module-1-welcome-to-the-world-of-fdes)
2. [Module 2: Agent Loop, Harness & System Design](#module-2-agent-loop-harness--system-design)
3. [Module 3: Building Your Own Harness, ReAct Agents, MCP & ADK](#module-3-building-your-own-harness-react-agents-mcp--adk)
4. [Module 4: RAG and LLM Deployment Deep Dive](#module-4-rag-and-llm-deployment-deep-dive)
5. [Module 5: Multi-agent Systems with MCP, A2A, and Orchestration](#module-5-multi-agent-systems-with-mcp-a2a-and-orchestration)
6. [Module 6: Deployment & Scaling](#module-6-deployment--scaling), with [6.1 Voice AI](#61-voice-ai)
7. [Demo Day: showcase your final project](#demo-day-showcase-your-final-project)

**Also on this page:** [The FDE Companion](#the-fde-companion-before-day-one-and-throughout) · [The assignments](#the-assignments) · [How to use this repo](#how-to-use-this-repo) · [What you'll build](#what-youll-build) · [Sprint Zero](#full-stack-projects) · [Starter Projects](#starter-projects) · [The quality bar](#the-quality-bar-how-work-is-judged-and-how-to-give-feedback) · [Topics and tools](#topics-and-tools-covered) · [FAQ](#frequently-asked-questions) · [Start here](START_HERE.md) · [How to submit](SUBMISSION.md)

### 🗺️ Course at a glance

| # | Module | The big idea | Assignment |
|---|--------|--------------|---------|
| 1️⃣ | **Welcome to the World of FDEs** | What FDEs do, leading without authority, communication, landing the role | 📝 **Assignment 1**: leading without authority; 📒 **Assignment 2** starts |
| 2️⃣ | **Agent Loop, Harness & System Design** | How agents reason and act, what a harness does, and evals and observability from day one | 📒 **Assignment 2A or 2B** |
| 3️⃣ | **Building Your Own Harness, ReAct Agents, MCP & ADK** | From Claude Code to your own harness, and the system design trade-offs | |
| 4️⃣ | **RAG and LLM Deployment Deep Dive** | Running your own model on a GPU, then multimodal agentic RAG across documents and video, measured against golden datasets | 🔎 **Assignment 3, Part A**: documents, video and the web |
| 5️⃣ | **Multi-agent Systems with MCP, A2A, and Orchestration** | Coordinate agents, tools, and outside systems so multi-step workflows stay reliable | 🔎 **Assignment 3, Part B**: your database through MCP |
| 6️⃣ | **Deployment & Scaling** | Take agentic systems to production, scale them, keep them observable | 🏆 **Final project** starts: a problem of your choosing |
| 🎙️ | **6.1 Voice AI** (Module 6, 3–4h live) | Build an open-source voice agent end to end | 🎙️ **A voice agent** |
| 🚀 | **Demo Day** | Show it, measure it, defend it | 🏆 **Final project**, demoed live |

---

## The FDE Companion: before day one and throughout

The **[FDE Companion](https://companion.traversaal.ai)** is the reading that goes with the bootcamp, used for the whole course: short videos, readings, and step-by-step checklists for every module.

- **Before day one,** do everything that's open (about two hours) and set up your work environment, so you arrive ready to build.
- **During the course,** come back to the module you're in. Every module is open now. Each module below links its companion page and topics, numbered as on the site.

### Type `/companion`

Open `multi-agent-course` in VS Code, open the Claude panel, and type `/companion`. It's the one command you need in this repo:

- **Gets you set up.** Checks Git and that you've opened the right folder, pulls the latest course files, and asks your name, your role and how you like to learn (Socratic, lecture with checkpoints, or hands-on build-along).
- **Shows you around.** A five-minute tour of the repo: where to start, this cohort's projects, how you submit, the module material, and the starter projects, with the first step picked for your role.
- **Answers anything about the course.** *"/companion where do I start on Assignment 3?"*, *"where's the material for module 3?"*, *"what's the difference between a skill and a subagent?"* It reads the repo before answering and links you to the exact files.
- **Teaches, quizzes and builds with you.** Ask it to teach a module, quiz you, or walk you through a hands-on exercise, in the style you picked.
- **Remembers where you are.** Your progress and weak spots live in `progress/learner-progress.md`; next time, `/companion` picks up where you left off.
- **Runs the companion's hands-on steps.** The topics on the site that have something to do here (Parcelly's orders, your tip splitter, a client brief) use the files in [`fde-companion-kit/`](fde-companion-kit/README.md).

You never type commands: it runs them, says what each one does, and asks before changing anything but your progress file. `/start` does the same thing.

**New to the words?** Harness, MCP, RAG, evals: every term is in the [glossary](fde-companion-kit/glossary.md) in plain words, with a line for anyone coming from data science. Type `/companion-explain harness` (any term) in VS Code, or use the Glossary on the companion site, where you can also hover any dotted word on a topic page or ask the chat *"what is MCP?"*.

---

## The Assignments

Concepts are taught in the modules; the assignments are where you ship. Each is graded on **a video of what works and its eval outcome, not your code** (see [`SUBMISSION.md`](SUBMISSION.md)). Each brief lands in [`FDE-03-assignments/`](FDE-03-assignments/) as the course reaches it.

| # | Modules | You build | Brief |
|---|---|---|---|
| 1 | 1 | A short write-up on leading without authority | announced in class |
| 2A | 1–2 | A procurement audit planner: an agent team of skills and sub-agents, with a human gate before anything consequential | [Assignment 2A](FDE-03-assignments/Assignment_1_Ledger/) |
| 2B | 1–2 | An app built by a sub-agent product team, from a reference product you pick | [Assignment 2B](FDE-03-assignments/Assignment_1_Sprint_Zero/) |
| 3 | 4–5 | An agent that can find things: documents, video and the web (Part A), then your database through MCP (Part B). Part 1 of the final project | [Assignment 3](FDE-03-assignments/Assignment_3_Agentic_RAG/) |
| 🏆 | 6 → Demo Day | Final project: your own problem, built, deployed, and demoed live on Demo Day | coming |
| 🎙️ | 6.1 | A voice agent: streaming STT → LLM → TTS that holds a real-time conversation | [Voice agent brief](fde-past-assignments/Assignment_2_voice_agent/) |

**Telemetry, observability, and evaluations run throughout every project.** Every assignment is judged on an eval from a real run, never on code: Assignment 2A ships an `eval/` folder with a `rubric.json` that scores your running deployment; Assignment 3's eval is the `run_questions.py` report you mark against your own graded questions. Each comes with a short demo video. [See a sample scorecard →](fde-past-assignments/Assignment_1_Live_Translate/README.md#sample-scorecard)

---

## How to Use This Repo

### Start here: understand the course in 15 minutes

1. **Read the outline above**, then the [course at a glance](#quick-links) table: six modules (with 6.1 Voice AI), three assignments, a final project and a voice agent.
2. **Open one module folder.** Module material lives at `modules/Module_N_Name/` and follows the same shape: a `README.md` that says what the module covers and what's inside, a `study-material/` folder with `lesson.md`, `key-concepts.md`, `exercises.md`, `quiz.md`, and `recap-and-preview.md`, and the notebooks, apps, and specs next to them. `Module_N_…` is Module N; some modules also use material from other folders, and the [curriculum](#course-curriculum) below lists every folder each module uses. A good first stop is [Alex](modules/Module_2_Agent_Foundations_Harness_System_Design/Alex_Perplexity_Clone/README.md), a finished reference app you can clone and take apart.
3. **Let an agent walk you through it.** Open the repo in Claude Code and type `/companion`, or point any other coding agent at [`AGENTS.md`](AGENTS.md). Either way you get a tutor that teaches one concept at a time and tracks you in `progress/learner-progress.md`. See [Learn with Claude](#learn-with-claude-ai-tutor).
4. **Read one project spec end to end** before touching code. The [previous cohort's search-engine PRD](modules/Module_2_Agent_Foundations_Harness_System_Design/Assignment_1_Lumina/PRD.md) shows the shape of a full project spec, the one Assignment 2A follows: a fixed API contract, a provided UI that is the acceptance test, an SLA you prove with a benchmark, and a rubric. Assignment 3 is lighter: a README and a starter. This is a *reading* course first.
5. **Know how work gets judged** and how to give feedback that helps: [The quality bar](#the-quality-bar-how-work-is-judged-and-how-to-give-feedback). And how you submit: a video of what works and its eval outcome, never code. See [`SUBMISSION.md`](SUBMISSION.md).

### Layout

- Content is organized **module by module** under `modules/`, aligned with the live sessions and project milestones. New project specs ship inside their module folders; the previous cohort's specs, still used for 6.1 Voice AI and as reference material, live under `fde-past-assignments/`. Ungraded practice apps live in `Starter_Projects/`, and the companion's hands-on steps in `fde-companion-kit/`.
- **Google Colab Pro** is the preferred environment for the notebooks. You can also **clone locally** and run them in Jupyter or your IDE.
- Most notebooks include their own dependencies via `!pip install`; where a module needs more, a `requirements.txt` sits alongside it.

### Learn with Claude (AI tutor)

This repo is also set up to be **read and used with [Claude](https://claude.com/claude-code)** as a personal tutor. Drop the folder into Claude Code (or upload it to Claude.ai) and Claude reads `CLAUDE.md` to act as a patient, interactive guide through the course, teaching one concept at a time, checking your understanding, and tracking your progress in `progress/learner-progress.md`.

**Get started:** open the folder in Claude Code and type `/companion`, or paste *"Read CLAUDE.md and `.claude/skills/companion/SKILL.md`, and follow the companion onboarding"* into Claude.ai. Claude checks your setup, asks how you like to learn, shows you around the repo, and answers any question about the course, a module or a project. Using Codex, Cursor, or another coding agent? [`AGENTS.md`](AGENTS.md) at the repo root carries the same tutor instructions.

**Slash commands**

- `/companion`: set up, get a tour of the repo, and ask anything about the course (see [Type `/companion`](#type-companion)). `/start` does the same.
- `/progress`: see where you are, what's next, and any flagged weak spots

**Skills Claude auto-invokes** (in `.claude/skills/`): just ask in plain language:

| Skill | What it does | Try saying |
|-------|--------------|------------|
| `teach-module` | Runs an interactive lesson for a module, one concept at a time | *"Teach me module 4"* |
| `quiz-me` | Quizzes you and tracks weak spots (never reveals answers first) | *"Quiz me on RAG"* |
| `explain-eli5` | Re-explains a concept as simply as possible, with analogies | *"Explain isolated context like I'm five"* |
| `build-along` | Guides you through a hands-on exercise step by step | *"Let's do the build-along for module 2"* |
| `warmup` | A ~15-min pre-class refresher: recaps the last module, previews the next | *"I have class soon, warm me up for module 3"* |

### Clone locally (optional)

```bash
git clone https://github.com/hamzafarooq/multi-agent-course.git
cd multi-agent-course
python3 -m venv .venv
source .venv/bin/activate
```

### Clone via Claude Code chat

You can clone this repo directly from the Claude Code chat interface without leaving your conversation:

1. Open [Claude Code](https://claude.ai/code) in your browser (or launch `claude` in your terminal)
2. In the chat, type:
   ```
   Clone https://github.com/hamzafarooq/multi-agent-course.git and open it
   ```
3. Claude will clone the repo into a directory of your choice, set up the project, and open it, ready for you to start learning.

From there, type `/companion` to begin the AI-guided onboarding.

### Recommended resource

To go deeper on building LLM applications, see the book
[**Build LLM Applications from Scratch**](https://www.manning.com/books/build-llm-applications-from-scratch).

---

## Course Curriculum

> Six modules across six weeks, with 6.1 Voice AI as its own 4-hour session: seven live sessions in all, closing with Demo Day. Every module ends with something you built yourself, and telemetry, observability, and evaluations run underneath every project.
>
> **Where the material lives.** Module folders carry this cohort's numbers: `modules/Module_N_…` is Module N (renumbered on 18 Dec 2026; the words after the number are the previous cohort's titles). Some modules also use material from other folders. Each module below lists the folders that hold its material.

### Module 1: Welcome to the World of FDEs

What forward deployed engineers do, leading without authority, communication, landing the role, and how this course gets you there. Set up your work environment so you arrive ready to build.

**Key topics:** the FDE role · leadership · landing a role

📖 **Companion:** [Module 1](https://companion.traversaal.ai/m0/): 1.1 [What an FDE does](https://companion.traversaal.ai/m0/what-an-fde-does/), 1.2 [A first look at system design](https://companion.traversaal.ai/m0/system-design/). Before it, the [Foundation](https://companion.traversaal.ai/foundation/): get set up, and [your FDE workbench](https://companion.traversaal.ai/m0/workbench/)

**Material in this repo:**
- The companion's hands-on steps for the Foundation and Module 1, in [`fde-companion-kit/`](fde-companion-kit/README.md)
- Optional reading on leading without authority: [Leading AI Systems Across Teams](modules/Module_1_Leading_AI_Systems_Across_Teams/README.md)

**🚀 Assignments:** 1, a short write-up on leading without authority, and 2 starts: 2A, a procurement audit planner built by an agent team, or 2B, an app built by a sub-agent product team. It runs across Modules 1–2. Briefs: [`FDE-03-assignments/`](FDE-03-assignments/README.md).

---

### Module 2: Agent Loop, Harness & System Design

How agents reason and act, what a harness does, AI system design, and evals and observability from day one. Build a ReAct agent from scratch, no framework.

**Key topics:** the agent loop · ReAct (Reasoning + Acting) · agent vs. workflow vs. chatbot · the harness (tools, context, permissions, memory) · components & responsibilities · scale up vs. scale out · evals and observability from day one

📖 **Companion:** [Module 2](https://companion.traversaal.ai/m1/): 2.1 [How LLMs work](https://companion.traversaal.ai/m0/how-llms-work/), 2.2 [What turns an LLM into an agent](https://companion.traversaal.ai/m1/llm-to-agent/), 2.3 [The harness and Claude Code](https://companion.traversaal.ai/m1/harness/), 2.4 [CLAUDE.md and Skills](https://companion.traversaal.ai/m1/claude-md-and-skills/), 2.5 [MCP and Subagents](https://companion.traversaal.ai/m1/mcp-and-subagents/)

**Material in this repo:** [`modules/Module_2_Agent_Foundations_Harness_System_Design/`](modules/Module_2_Agent_Foundations_Harness_System_Design/README.md) · [harness principles](modules/Module_2_Agent_Foundations_Harness_System_Design/reference/harness-principles.md)

**🔎 Reference app: Alex.** A finished Perplexity-style assistant you can clone and take apart. Four levels (LLM → chatbot → tool-using agent → RAG assistant), a debug panel that shows the exact API request behind every answer, and a keyword-vs-semantic Search Lab. Hosted at https://lumina-perplexity-clone.vercel.app (password shared in class).
[Open Alex →](modules/Module_2_Agent_Foundations_Harness_System_Design/Alex_Perplexity_Clone/README.md)

**📒 Assignment 2** (continues). Skills, sub-agents, a human gate, and an agent team.

---

### Module 3: Building Your Own Harness, ReAct Agents, MCP & ADK

From Claude Code to your own harness: ReAct agents, skills and sub-agents, MCP and ADK, and the system design trade-offs between them.

**Key topics:** design trade-offs · ReAct agents · skills & sub-agents · isolated context windows · the orchestrator pattern · defining subagents in `.claude/agents/` · MCP (tools) · ADK (Google's agent framework)

📖 **Companion:** [Module 3](https://companion.traversaal.ai/m2/): 3.1 [Full-stack AI architecture](https://companion.traversaal.ai/m2/full-stack-architecture/), 3.2 [ReAct: the loop inside every agent](https://companion.traversaal.ai/m2/react/), 3.3 [Google ADK 2.0](https://companion.traversaal.ai/m2/adk/), 3.4 [Hub and spoke](https://companion.traversaal.ai/m2/hub-and-spoke/)

**Material in this repo:**
- [`modules/Module_3_Skills_Subagents_Product_Architecture/`](modules/Module_3_Skills_Subagents_Product_Architecture/README.md): skills, subagents, and the orchestrator pattern
- [ReAct agent + agentic RAG](modules/Module_5_Multi_Agent_Systems_Orchestration/Rag_react/) · [how skills work under the hood](modules/Module_5_Multi_Agent_Systems_Orchestration/how_skills_work_under_the_hood.ipynb) · [agent + subagent orchestrator starter](modules/Module_5_Multi_Agent_Systems_Orchestration/agent_subagent_orchestrator_starter.ipynb)
- [`MCP/`](MCP/): basic and SQLite MCP agent implementations
- [`FDE-03-labs/Module_3/`](FDE-03-labs/Module_3/): the ReAct vs Router lab, in plain Python and in ADK (Colab notebooks, or `.py` files for VS Code)

**📦 Featured project: [Sprint Zero](#full-stack-projects).** A multi-agent system that turns a product URL and three answers into six spec docs and a working full-stack app: the orchestrator + subagents pattern, end to end.

---

### Module 4: RAG and LLM Deployment Deep Dive

First the GPU session: whether a model fits, how fast it answers, how many people one GPU serves. Then give agents retrieval that reasons across documents and video, measured against golden datasets. Treat retrieval as a tool the agent *decides* to use, add a semantic cache for real latency/cost wins, contrast vector RAG with Knowledge Graphs, and push retrieval down to the exact *moment* in a video.

**Key topics:** naive vs. agentic RAG · query routing & multi-hop retrieval · hybrid retrieval & RRF fusion · cross-encoder re-ranking · semantic caching · Knowledge Graphs · video RAG · golden datasets and the eval pyramid · guardrails (Llama Guard)

📖 **Companion:** [Module 4](https://companion.traversaal.ai/m3/): 4.1 [The GPU session](https://companion.traversaal.ai/m3/gpu-session/), 4.2 [Agentic RAG](https://companion.traversaal.ai/m3/rag/), 4.3 [Video RAG](https://companion.traversaal.ai/m3/video-rag/)

📝 **Assignment:** [Assignment 3, Part A](FDE-03-assignments/Assignment_3_Agentic_RAG/): one ADK agent over your documents, your videos and the web.

**Material in this repo:** [`modules/Module_4_Production_Agentic_RAG_AI_Systems/`](modules/Module_4_Production_Agentic_RAG_AI_Systems/README.md). [Module at a glance](modules/Module_4_Production_Agentic_RAG_AI_Systems/README.md#module-4-at-a-glance): a one-screen map of its five folders.

![Module mind map, Agentic RAG, Semantic Cache, Knowledge Graphs, and Moment RAG](modules/Module_4_Production_Agentic_RAG_AI_Systems/module-4-mindmap.png)

**🎬 Featured project: Moment RAG.** Agentic RAG on *video*. Ask a complex question and get a streamed, **cited** answer where every citation pops up the source YouTube episode at the **exact moment**, with a synced transcript. Pipeline: self-query → decompose → hybrid retrieve (dense + BM25 + HyDE questions, RRF) → cross-encoder re-rank → cited synthesis.
[Read the Moment RAG docs →](modules/Module_4_Production_Agentic_RAG_AI_Systems/Moment_RAG/README.md)

```bash
cd modules/Module_4_Production_Agentic_RAG_AI_Systems/Moment_RAG
pip install -r requirements.txt
cp .env.example .env      # add OPENAI_API_KEY
uvicorn app:app --reload  # open http://localhost:8000
```

**📊 Featured project: RAG vs. Knowledge Graph comparison framework.** A Streamlit app that objectively compares RAG and KG approaches with LLM-based evaluation and interactive graph visualizations.
[Read the RAG vs. Knowledge Graph docs →](modules/Module_4_Production_Agentic_RAG_AI_Systems/Knowledge_Graphs/README.md)

```bash
cd modules/Module_4_Production_Agentic_RAG_AI_Systems/Knowledge_Graphs
python setup.py      # one-time setup
streamlit run app.py
```

**📏 Featured notebook: AI Evaluation Metrics.** A plain-English tour of the metrics used across every layer of an AI system: LLM quality & reasoning, RAG retrieval & generation, and full agent/multi-agent evaluation. No API keys, no model downloads, just the standard library doing the arithmetic so you can watch the numbers move.
[Read the AI evaluation metrics docs →](modules/Module_4_Production_Agentic_RAG_AI_Systems/Evaluation_and_Guardrails/README.md) · [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hamzafarooq/multi-agent-course/blob/main/modules/Module_4_Production_Agentic_RAG_AI_Systems/Evaluation_and_Guardrails/AI_Eval_Metrics.ipynb)

**🔎 Assignment 3, Part A.** One ADK agent over your documents, your videos and the web, measured against your own graded questions.

---

### Module 5: Multi-agent Systems with MCP, A2A, and Orchestration

Coordinate agents, tools, and outside systems so multi-step workflows stay reliable under real load. When many agents beat one, and the more common case where they don't.

**Key topics:** one agent vs. many · topologies (orchestrator-worker, hierarchical, swarm, handoff) · **MCP** (tools), **A2A** (agent-to-agent), **ADK** (Google's framework) · shared state, memory & message passing · tracing and debugging multi-agent runs

📖 **Companion:** [Module 5](https://companion.traversaal.ai/m4/): the A2A video, the class slides and the lab

**Material in this repo:**
- **Start here: [`FDE-03-labs/Module_5/README.md`](FDE-03-labs/Module_5/README.md)**: update your clone, set up once, then the exercise below (the orchestrator is optional).
- [`FDE-03-labs/Module_5/sql_agent_demo/`](FDE-03-labs/Module_5/sql_agent_demo/): **the in-class build.** Your database behind MCP and two agents, the shape of Assignment 3 Part B; a notebook, then `adk web` in the browser.
- [`FDE-03-labs/Module_5/customer_support_adk/`](FDE-03-labs/Module_5/customer_support_adk/): **optional, the system from the talk.** A shop's customer support orchestrator on ADK 2.0: an MCP server over the shop's database, two security agents over A2A, the orchestrator as a `Workflow`, memory across conversations, and an eval. OpenAI key only.
- [`modules/Module_5_Multi_Agent_Systems_Orchestration/`](modules/Module_5_Multi_Agent_Systems_Orchestration/README.md): how MCP, A2A, and ADK compose into one running system.

```bash
cd FDE-03-labs/Module_5      # setup and the exercise: see its README
```

**🛎️ Reference project: Advanced Customer Support Agent.** The production-shaped version the class lab is rebuilt from. A CLI support agent that ties all three protocols together: **ADK** defines the agents (Gemini 2.5 Flash), **A2A** runs the Security Judge and PII Masker as independent microservices, and **MCP Toolbox** exposes a PostgreSQL backend as tools. Wrapped in a multi-layer security pipeline (input sanitization → A2A security judge → DLP-based PII masking).
[Read the customer support agent docs →](modules/Module_5_Multi_Agent_Systems_Orchestration/advance-customer-support-agent-feature-A2A-MCP-ADK/README.md)

```bash
cd modules/Module_5_Multi_Agent_Systems_Orchestration/advance-customer-support-agent-feature-A2A-MCP-ADK
pip install -r requirements.txt
cp .env.example .env      # add Google Cloud + Mem0 keys
python -m cs_agent.a2a.run_servers   # start the A2A servers, then run the CLI
```

**🔎 Assignment 3, Part B.** Your database, reached through an MCP server.

---

### Module 6: Deployment & Scaling

Take agentic systems to production: deploy them, scale them, and keep them observable under real traffic. Why demos break in production, and what it takes to make them hold.

**Key topics:** deployment · scaling · production · observability under real traffic

📖 **Companion:** [Module 6](https://companion.traversaal.ai/m5/): 6.1 [Voice AI](https://companion.traversaal.ai/m5/voice-agents/) (a 4-hour live session, [below](#61-voice-ai)), 6.2 [Deployment](https://companion.traversaal.ai/m5/deployment/), 6.3 [Why demos break in production](https://companion.traversaal.ai/m5/demo-to-production/)

**Material in this repo:**
- [`modules/Module_6_Voice_Agents_Conversational_Systems/`](modules/Module_6_Voice_Agents_Conversational_Systems/README.md) and the class lab [`FDE-03-labs/Module_6_Voice_AI/`](FDE-03-labs/Module_6_Voice_AI/README.md): topic 6.1, Voice AI
- [AI Infra on Kubernetes](fde-past-assignments/Bonus_AI_Infra_K8s/README.md): self-hosted model serving (vLLM on GKE) with manifests, a demo, and evals
- Companion topic 6.3 [Why demos break in production](https://companion.traversaal.ai/m5/demo-to-production/), with its client brief in [`fde-companion-kit/labs/m5-client-brief/`](fde-companion-kit/labs/m5-client-brief/)

**🚀 Final project starts.** A problem of your choosing: your own problem statement, built and deployed, then demoed live on [Demo Day](#demo-day-showcase-your-final-project).

---

### 6.1 Voice AI

A dedicated 3–4 hour live session in [Module 6](#module-6-deployment--scaling) where you build an open-source voice agent end to end, and survive real conversation.

**Key topics:** the voice stack (STT → LLM → TTS) · turn-taking & end-of-turn detection · latency budgeting, streaming & barge-in · tool calling inside a voice loop · cascade vs. speech-to-speech architectures · benchmarking voice agents on cost, latency, and capability

📖 **Companion:** [6.1 Voice AI](https://companion.traversaal.ai/m5/voice-agents/)

**Material in this repo:** [`modules/Module_6_Voice_Agents_Conversational_Systems/`](modules/Module_6_Voice_Agents_Conversational_Systems/README.md) · class lab: [`FDE-03-labs/Module_6_Voice_AI/`](FDE-03-labs/Module_6_Voice_AI/README.md)

**🎙️ 6.1 project: a voice agent.** Open-source: streaming STT → LLM → TTS with a knowledge router, evals, and telemetry, holding a real-time conversation.
[Voice Agent spec →](fde-past-assignments/Assignment_2_voice_agent/)

---

### Demo Day: showcase your final project

**Showcase · Evaluate · Feedback · Next steps.** The course closes with Demo Day. You demo your **final project** live: a real problem of your choosing, deployed and doing real work. It is graded on the rubric, not the pitch: scored by its eval, critiqued on its trajectory, and defended on the numbers you declared before you built it.

[Demo Day brief →](modules/Module_7_Demo_Day/README.md)

---

## What You'll Build

This course goes beyond theory. Across six weeks and Demo Day you'll ship real, portfolio-ready artifacts:

| 🛠️ Artifact | What it proves |
|------------|----------------|
| 🔁 **ReAct agent** built from scratch | You understand the loop, not just a framework |
| 🤝 **Sprint Zero**: multi-agent app builder | You can orchestrate specialized subagents to a shared spec |
| 📒 **Assignment 2A**: procurement audit planner | You can build an agent team from skills and sub-agents, with a human gate where it matters |
| 🔎 **Assignment 3**: search & RAG, with 🎬 **Moment RAG** as the video reference | Retrieval reasons across the web, documents, and video, and is measured against golden datasets |
| 🛎️ **Multi-agent support system** (MCP · A2A · ADK) | You can wire the protocol layer end to end and secure it |
| ✅ **Evaluation + telemetry, in every project** | You ship with measurable quality and observability |
| 🎙️ **Voice agent**: real-time | You can budget latency and survive barge-in |
| 🏆 **Final project**: your problem, deployed and demoed live on Demo Day | You can take a real problem from statement to production, and defend it on the numbers |

---

## Full Stack Projects

End-to-end, build-along projects that tie the course concepts together.

### 🚀 Sprint Zero: a multi-agent product team in your terminal

> **Point it at a product. Answer three questions. Get back a complete spec set and a working app.**

A Claude Code kit that runs a full sub-agent product team on your laptop: scoping, research, six spec docs, parallel engineering, and QA, all driven from one command. Featured in Module 3, and a working reference for the orchestrator + subagents pattern.

```
/sprint-zero https://twenty.com  →  📋 specs  →  🤝 parallel build  →  ✅ QA  →  🟢 running app
```

- ⚙️ **Configurable**: `web-app` / `api-service` / `cli-tool` · `node-react` / `nextjs` / `python-react`
- 🔌 **Zero-setup default**: SQLite + local auth, runs straight after clone (no account, no keys)
- ⏱️ **~10–20 min** end-to-end for an MVP

[![Open Sprint Zero](https://img.shields.io/badge/▶%20Open-Sprint%20Zero-6E40C9?style=for-the-badge)](Full_Stack_Projects/Sprint_Zero)

Want to see a finished run before you start one? [`examples/ghost-lite`](Full_Stack_Projects/Sprint_Zero/examples/ghost-lite/) is a real Sprint Zero run against Ghost, with an added "Ask me" box that answers questions from the seeded blog posts, committed exactly as the agents produced it.

Built by [Yousuf Alvi](https://github.com/yousuf-alvi) and [Hamza Farooq](https://www.linkedin.com/in/hamzafarooq/).

---

## Starter Projects

Nine small, complete apps you can clone, run, break, and rebuild. Imported from
[claude-code-starter](https://github.com/hamzafarooq/claude-code-starter) (MIT). Ungraded. They exist so you
have working code to read alongside the modules and something real to point Claude Code at. Each folder is
self-contained: read its README, copy `.env.example` to `.env`, run it. None ship secrets.

| Project | What it does | Pairs with |
|---------|-------------|------------|
| [skill-sub-multi-agent](Starter_Projects/skill-sub-multi-agent/) | Interactive 4-level visualization of how skills, sub-agents, and multi-agent pipelines work (Next.js) | Module 3 |
| [research-frontend](Starter_Projects/research-frontend/) | Chat UI that teaches LLM modes one switch at a time: tools, memory, RAG, long-term storage | Modules 2, 4 |
| [full-stack-demo](Starter_Projects/full-stack-demo/) | Visual explainer of how a frontend, a backend, and an AI backend talk to each other | Module 2 |
| [competitor-research-agent](Starter_Projects/competitor-research-agent/) | End-to-end competitor research using sub-agents (pricing-fetcher + review-miner) | Module 3 |
| [research-agent](Starter_Projects/research-agent/) | Claude Code agent for deep competitive-landscape research with MCP | Module 3 |
| [meetingmemo](Starter_Projects/meetingmemo/) | Turns raw meeting notes into a structured standup update (Next.js + Anthropic API) | Module 2 |
| [meeting-notes-summarizer](Starter_Projects/meeting-notes-summarizer/) | Summarizes meeting notes into action items (Node.js + Express) | Module 2 |
| [prd-generator](Starter_Projects/prd-generator/) | Single-page PRD generator | Module 3 |
| [royal-pop-website](Starter_Projects/royal-pop-website/) | Scroll-driven product landing page built from a 15-second video (GSAP, Lenis, canvas frame playback) | Module 3 / final project |

Also worth a look, hosted elsewhere: [word-humanizer](https://github.com/hamzafarooq/word-humanizer/) ·
[seo-writer](https://github.com/hamzafarooq/seo-writer) · [linkedin-growth](https://github.com/hamzafarooq/linkedin-growth).
The previous cohorts' graded FDE projects live in [`fde-past-assignments/`](fde-past-assignments/README.md).

---

## The Quality Bar: how work is judged, and how to give feedback

Everything in this repo, a module, a project submission, a pull request, is held to one standard, and it is the same standard your agents will be held to in production. If you review someone's work here, or file feedback on the repo itself, use it.

### The four laws

1. **A thing that ran is not a thing that worked.** A notebook that finished, an eval that passed, a demo that streamed an answer: each proves the process did not crash. Correctness is proven separately, against numbers.
2. **Assert from declared numbers, never from detection.** Every gating threshold is written down *before* the run (latency, cost, recall, grounding) and checked by arithmetic against a run log. Asking a model whether the output was good is detection. An LLM judge may *report* on tone or helpfulness; it may never *block*.
3. **Every rule cites the failure that created it.** A rule with no incident behind it is an opinion. Rules in this course carry IDs (`A1` tool errors surface, `A2` the loop finished rather than hit a cap, `R2` forbidden tools were not called, `E2` declared eval thresholds met, `B1`–`B3` token, latency, and cost budgets, `P1` a human read the trajectory) and each cites the real incident that made it a rule.
4. **Gates run in order, and each one blocks.** Static checks, then the declared contract, then a smoke run, then the trajectory, then the eval, then a human. Cheap and deterministic first; expensive and human last. Nothing downstream runs on upstream garbage.

The [previous cohort's search-engine spec, section 13](modules/Module_2_Agent_Foundations_Harness_System_Design/Assignment_1_Lumina/SPEC.md#13--quality-bar-how-done-is-proven) is the worked example: the declared `expectations.json`, the run-log shape, the six gates, and the rubric rows mapped to rule IDs.

### How to give feedback that helps

Whether you are reviewing a classmate's final project or opening an issue on this repo:

- **Read the trajectory, not the answer.** Before you say a project works, read one complete *successful* run and one complete *failing* run, every step. If you cannot produce a failing run, you do not understand the failure surface yet. Say which two runs you read.
- **Cite a rule ID, then the evidence.** "`A1`: the fetch on step 3 failed and returned an empty string the model read as a normal result" is a better review than a paragraph. It points at the precedent and tells the author exactly what to fix.
- **Bring the number, not the adjective.** "Slow" is a vibe. "p95 6.4 s against a declared 12 s budget, but 3 of 30 runs hit the 90 s cap" is feedback.
- **When you hit a failure the rules do not cover, write the rule.** One executable sentence, the real incident as its precedent (date, what broke, what it cost), and a self-check question a reviewer can answer out loud. That is the highest-value contribution you can make to this repo, because it is the actual job. Never invent a precedent to make a rule look grounded; a lessons file full of fiction is worse than an empty one.
- **For the repo itself:** file issues the same way. Which module, which file, what you expected, what happened, and which of the four laws it violates. A broken link or a stale path is a `T` (teaching quality) finding; say so.

### Before you claim anything is done

- [ ] Every gate passes, or each failure is waived in writing with a reason.
- [ ] You read one full successful trajectory and one full failing trajectory.
- [ ] Budget numbers were checked against what was declared, not eyeballed.
- [ ] Nothing that must not break is verified by a model's opinion.
- [ ] Any new failure found is now a rule, with its precedent.
- [ ] The precedents you wrote are true.

That last box is the whole system.

---

## Topics and tools covered

**Concepts:** forward deployed engineering · leading without authority · the agent loop · harness engineering (tools, context, permissions, memory) · ReAct agents · skills and sub-agents · the orchestrator pattern · AI system design · agentic RAG · hybrid retrieval (BM25 + dense, RRF fusion) · HyDE · cross-encoder re-ranking · semantic caching · knowledge graphs · video RAG · golden datasets and evals · guardrails · multi-agent topologies · agent memory · tracing and observability · GPU sizing and model serving · deployment and scaling · real-time voice agents (STT → LLM → TTS, turn-taking, barge-in)

**Tools and frameworks:** Claude Code · Google Agent Development Kit (ADK) 2.0 · Model Context Protocol (MCP) and MCP Toolbox · Agent2Agent protocol (A2A) · OpenAI and Gemini models · Arize Phoenix and OpenTelemetry · Mem0 · Qdrant, FAISS and Neo4j · Llama Guard · vLLM on Kubernetes (GKE) · LiveKit and Whisper · FastAPI, Streamlit and Next.js · PostgreSQL and SQLite · Google Colab

---

## Frequently asked questions

### What is the Forward Deployed Engineering Bootcamp?

A six-week live course on Maven, taught by Hamza Farooq of Traversaal.ai, that trains engineers to build and ship production AI agents the way forward deployed engineers do: start from a client's problem, build the agent, prove it works with evals, and deploy it. It runs as seven live sessions: six modules, a 4-hour Voice AI session, and Demo Day.

### Can I use this repo without enrolling?

Yes. The repo is public, and every module folder, notebook, lab and project brief is here to clone. Enrolled students also get the live sessions, office hours, feedback and grading on their projects, and the [FDE Companion](https://companion.traversaal.ai) site.

### What do I need to know before starting?

You should already write Python and have called an LLM API. The notebooks run in Google Colab, most apps run on a laptop with an OpenAI key, and a few labs also need a Google key (each lab's README says which).

### What will I build?

Three assignments (a write-up on leading without authority, an agent team built from skills and sub-agents, and a search and RAG agent over documents, video, the web and your own database), a real-time voice agent, and a final project on a problem you choose, deployed and demoed live on Demo Day. See [What you'll build](#what-youll-build).

### What is a harness, and why does the course start with Claude Code?

A harness is everything around the model that turns it into an agent: the loop that calls the model again and again, the tools it can use, the context it sees, its permissions and its memory. Claude Code is a harness. Module 2 takes it apart so you can see each piece, and Module 3 has you build your own.

### What is the difference between MCP, A2A and ADK?

MCP (Model Context Protocol) connects an agent to tools and data, such as a database. A2A (Agent2Agent) lets one agent call another agent that runs as its own service. ADK (Google's Agent Development Kit) is a framework for writing the agents themselves. Module 5 uses all three in one system: ADK agents, an MCP server in front of a database, and security agents reached over A2A.

### What is agentic RAG?

In ordinary RAG, every question triggers a search and the results go to the model. In agentic RAG, retrieval is a tool: the agent decides when to search, what to search for, and whether to search again. Module 4 builds it across documents and video, with hybrid search, re-ranking and a semantic cache, and measures it against a golden dataset.

### Do I need Claude Code?

No. Claude Code is the harness the course studies and the easiest way to use the built-in tutor (`/companion`), but [`AGENTS.md`](AGENTS.md) gives Codex, Cursor or any other coding agent the same tutor instructions, and the notebooks run in Google Colab.

### How is work graded?

On a short video of what works and the eval outcome from a real run, never on the code. Each assignment writes down its thresholds (latency, cost, accuracy) before the build and is checked against them. See [`SUBMISSION.md`](SUBMISSION.md) and [The quality bar](#the-quality-bar-how-work-is-judged-and-how-to-give-feedback).

### Where are earlier cohorts' materials?

Each past cohort is frozen on its own branch ([`2026-03`](https://github.com/hamzafarooq/multi-agent-course/tree/2026-03), [`2026-02`](https://github.com/hamzafarooq/multi-agent-course/tree/2026-02), `2026-01`), and `main` is always the cohort being taught now. Earlier cohorts' graded projects are in [`fde-past-assignments/`](fde-past-assignments/README.md).

---

## About the Course

**[Forward Deployed Engineering Bootcamp](https://maven.com/boring-bot/ai-system-design)** on Maven: ⭐ 4.9 from 87 ratings.

**Instructor:** [Hamza Farooq](https://www.linkedin.com/in/hamzafarooq/): CEO & Founder, [Traversaal.ai](https://traversaal.ai) · Ex-Google & Walmart Labs · Adjunct Professor, UCLA & UMN

A hands-on, build-every-week bootcamp for engineers who already write Python and have touched LLM APIs. Six modules, with 6.1 Voice AI as its own session, across seven live sessions, closing with Demo Day, with the [FDE Companion](https://companion.traversaal.ai) alongside; you leave with four shipped projects, a voice agent, and the **judgment** that separates engineers who ship agents from engineers who follow tutorials.

---

*Created by [boring-bot](https://maven.com/boring-bot). Building the future of AI, one agent at a time.*
