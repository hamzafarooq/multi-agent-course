# FDE Cohort 3 (2026-04): labs

Hands-on practice from class, one folder per module. Run them on Colab, or clone the repo and run the same code in VS Code.

## [Module 3](Module_3/): ReAct vs Router

Two notebooks for Module 3, used in class. Labs are practice: nothing to hand in and nothing graded. Assignments are bigger, graded projects, in [`FDE-03-assignments/`](../FDE-03-assignments/).

**On Colab:** add `OPENAI_API_KEY` and `SERP_API_KEY` in Colab's **Secrets** panel (the key icon) and switch on notebook access for each.
**In VS Code:** use [`ReAct_vs_Router_py/`](Module_3/ReAct_vs_Router_py/): the same code as `.py` files, with a README on setup (a `.env` file for the keys, one virtual environment per part).

| Notebook | VS Code | What you do |
|---|---|---|
| [ReAct vs Router 1: from scratch in Python](Module_3/ReAct_vs_Router_1_Python.ipynb) · [Open in Colab](https://colab.research.google.com/github/hamzafarooq/multi-agent-course/blob/main/FDE-03-labs/Module_3/ReAct_vs_Router_1_Python.ipynb) | [`1_python/router_vs_react.py`](Module_3/ReAct_vs_Router_py/1_python/router_vs_react.py) | Build three tools, a router and a ReAct loop by hand, run both on the same question, trace them in Phoenix, add a tool of your own, and score both on the same 12 questions |
| [ReAct vs Router 2: with ADK 2.0](Module_3/ReAct_vs_Router_2_ADK.ipynb) · [Open in Colab](https://colab.research.google.com/github/hamzafarooq/multi-agent-course/blob/main/FDE-03-labs/Module_3/ReAct_vs_Router_2_ADK.ipynb) | [`2_adk/router_vs_react_adk.py`](Module_3/ReAct_vs_Router_py/2_adk/router_vs_react_adk.py) | The same two designs in Google ADK (an `Agent` and a `Workflow`), traced in Phoenix, your tool added, and the same eval, compared with your notebook 1 scores |

## [Module 4](Module_4/): the GPU session

**Start with the [Module 4 README](Module_4/README.md):** the two notebooks Ali runs in class, then four take-home notebooks: how an LLM runs, how it fits on a GPU, the speed metrics, serving with vLLM, and quantization. Nothing to hand in and nothing graded. They need a GPU runtime (Colab's free T4 works for most).

## [Module 5](Module_5/): Customer support with ADK 2.0, MCP and A2A

**Start with the [Module 5 README](Module_5/README.md):** how to update your clone, one setup, the exercise, and the optional orchestrator.

Class practice for Module 5, Multi-agent Systems with MCP, A2A and Orchestration. Nothing to hand in and nothing graded. Assignment 3 Part B is in [`FDE-03-assignments/Assignment_3_Agentic_RAG/`](../FDE-03-assignments/Assignment_3_Agentic_RAG/).

| Lab | What you do |
|---|---|
| [Customer support with ADK 2.0, MCP and A2A](Module_5/customer_support_adk/) | Run a customer support orchestrator built from several agents: an MCP server over the shop's database, two security agents served over A2A, and an ADK 2.0 `Workflow` wiring them together, with memory. Find the bug where one customer can read another's order, fix it in code, and score the orchestrator on attacks blocked and real customers served |
| [Your database through MCP, with a second agent](Module_5/sql_agent_demo/) | The shape of Assignment 3 Part B: an assistant hands data questions to a SQL agent, which reaches SQLite only through the starter's read-only MCP server. A notebook shows every step; `adk web` shows the same run as a trace in the browser |

## [Module 6](Module_6_Voice_AI/): Voice AI

**Start with the [Module 6 README](Module_6_Voice_AI/README.md).** Class practice for the voice session. Nothing to hand in and nothing graded.

| Lab | What you do |
|---|---|
| [Talk to the SQL agent](Module_6_Voice_AI/sql_agent_voice_demo/) | Module 5's SQL agent on a voice call, in a cascaded pipeline or with one live speech model. Talk to it, cut in, watch each step in a trace, and compare v1 with v2, which hands the SQL agent the table map and answers about three seconds sooner. Needs an OpenAI key and a Google key from AI Studio |

## [Module 6](Module_6_Deployment/): Deployment

**Start with the [deployment README](Module_6_Deployment/README.md).** Module 5's customer support orchestrator as a real product: a Next.js page, and a backend that runs a Node gateway and the Python agent in one Docker image, deployed to Fly. Class practice. Nothing to hand in and nothing graded.

| Lab | What you do |
|---|---|
| [Deploy the support desk](Module_6_Deployment/) | Wrap the agent in an API, put a gateway in front of it that decides who is asking, run both in one container, add the chat page, run it all with `docker compose`, then ship it to Fly. A smoke test asks the six questions that must pass, including the Module 5 bug, so a bad change can't go live. Needs Docker Desktop and an OpenAI key |
