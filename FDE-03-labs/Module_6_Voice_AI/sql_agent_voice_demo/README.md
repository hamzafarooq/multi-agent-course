# Talk to the SQL agent: Module 5's agent with a voice

The SQL agent you built in Module 5, now on a voice call. You ask out loud, it looks the answer up in a small database, and Arya, the voice, tells you. It's Google ADK, a small Python server and one web page, running on your own computer. No LiveKit, and nothing on the network can reach it.

There are two ways to give it a voice, with a switch on the page:

- **Cascaded:** three steps in a row. Speech to text hears you, the two agents answer in text, and text to speech says the answer.
- **Speech to speech:** one live speech model hears you and answers in its own voice, and it hands data questions to the same SQL agent.

This is a lab: nothing to hand in and nothing graded.

**Contents:** [Quick start](#quick-start) · [Get your keys](#get-your-keys) · [Set it up](#set-it-up-once) · [Start it](#start-it) · [On a call](#on-a-call) · [What to ask](#what-to-ask) · [Run v2](#run-v2-a-faster-agent) · [The two modes](#the-two-modes) · [See what the agent did](#see-what-the-agent-did) · [Which models it uses](#which-models-it-uses) · [Settings](#settings) · [If something goes wrong](#if-something-goes-wrong) · [Good to know](#good-to-know) · [The code](#how-the-code-is-laid-out)

## Quick start

If you've done the Module 5 lab, this takes about ten minutes:

1. Get an OpenAI key and a Google key ([how](#get-your-keys)).
2. In this folder, make a Python 3.12 environment and install `requirements.txt` ([how](#set-it-up-once)).
3. Copy `.env.example` to `.env` and paste your keys in.
4. Run `python voice_sql.py` and open **http://127.0.0.1:8766** in Chrome or Edge.
5. Click **Start call**, allow the microphone, and wear headphones.

## What you need

- Python 3.12 (3.11 also works; newer versions aren't tested).
- Chrome or Edge.
- Headphones, if you have them. Without them the microphone can hear Arya and cut her off.
- An OpenAI key, and a Google key for the voice. A Groq key is optional.

## Get your keys

| Key in `.env` | Needed? | What it does |
|---|---|---|
| `OPENAI_API_KEY` | Yes | Runs the two agents. With no other key it also hears you and speaks |
| `GOOGLE_API_KEY` (or `GEMINI_API_KEY`) | Strongly recommended | Google's voice, which sounds far more natural, and the Speech to speech mode. Without it only Cascaded works, with OpenAI's older voice |
| `GROQ_API_KEY` | Optional | Faster speech to text |

### OpenAI

1. Go to [platform.openai.com/api-keys](https://platform.openai.com/api-keys) and sign in.
2. Click **Create new secret key**, give it a name, and copy it. You see it only once.
3. The API is paid separately from a ChatGPT subscription. If the key has no credit, add some under **Settings → Billing**. A few dollars covers this lab many times over.

### Google (Gemini)

1. Go to [aistudio.google.com/apikey](https://aistudio.google.com/apikey) and sign in with a **personal** Google account. Many work and school accounts have AI Studio switched off.
2. Accept the terms the first time, then click **Create API key**.
3. Pick a Google Cloud project, or let AI Studio make one for you. Copy the key.
4. Paste it into `.env` as `GOOGLE_API_KEY=` (if you already have one named `GEMINI_API_KEY`, that works too; use one of the two, not both).
5. The free tier has low limits for the voice and live models. If the terminal says `429`, `quota` or `RESOURCE_EXHAUSTED`, open the same page, click **Set up billing** next to your project, and try again. Google lists the current limits at [ai.google.dev/gemini-api/docs/rate-limits](https://ai.google.dev/gemini-api/docs/rate-limits).

Never paste a key into the page, a notebook you share, or a commit. Keep it in `.env`, which git ignores.

### Groq (optional)

Sign in at [console.groq.com/keys](https://console.groq.com/keys) and click **Create API Key**. It has a free tier, and Whisper on Groq hears you faster than OpenAI does.

## Set it up (once)

Open a terminal in this folder (`FDE-03-labs/Module_6_Voice_AI/sql_agent_voice_demo`).

**1. Make an environment.** On Windows:

```
python -m venv .venv
```

On Mac or Linux, name Python 3.12 so you get the right one. The `python3` that comes with a Mac is 3.9, and the install in step 3 fails on it:

```bash
python3.12 -m venv .venv
```

If the terminal says `command not found: python3.12`, install Python 3.12 first, then open a new terminal and run that line again. Either of these works:

- The macOS installer from [python.org](https://www.python.org/downloads/) (Python 3.12).
- Homebrew: `brew install python@3.12`.

After step 2, plain `python` is the right one on every computer, so the rest of this page just says `python`.

**2. Switch it on.** On Windows:

```
.venv\Scripts\activate
```

On Mac or Linux:

```bash
source .venv/bin/activate
```

Your prompt now starts with `(.venv)`.

**3. Install the packages.**

```
pip install -r requirements.txt
```

**4. Add your keys.** Copy the example file. On Windows:

```
copy .env.example .env
```

On Mac or Linux:

```bash
cp .env.example .env
```

Open `.env` and paste each key after its `=` sign. No quotes, no spaces.

**5. Check the folder (optional).** This needs no key, opens no port and uses no microphone:

```
python check.py
```

It should end with `== all checks passed ==`.

## Start it

```
python voice_sql.py
```

The terminal says which models it will use to hear you, to speak and for speech to speech, then prints an address. Open **http://127.0.0.1:8766** in Chrome or Edge.

To stop it, press **Ctrl+C** in the terminal. Next time, switch the environment on (step 2) and start it again.

**On a work laptop**, Python may not reach OpenAI or Google (`APIConnectionError` or `CERTIFICATE_VERIFY_FAILED`), because the company network checks secure traffic with its own certificate. On a Mac, make a certificate file once from your Mac's trusted certificates and start with it:

```bash
{ cat "$(python -c 'import certifi; print(certifi.where())')"; security find-certificate -a -p /Library/Keychains/System.keychain /System/Library/Keychains/SystemRootCertificates.keychain; } > .venv/ca-bundle.pem
SSL_CERT_FILE=.venv/ca-bundle.pem python voice_sql.py
```

On Windows, ask IT for the company's root certificate as a `.pem` file, add it to the end of a copy of certifi's file, and point `SSL_CERT_FILE` at that copy.

## On a call

- **Arya speaks first:** "Hello... I'm Arya. How can I help you today?"
- **Just talk.** A pause of about a second sends what you said. Carry on before she answers and both parts are joined into one question.
- **Data questions take a few seconds.** When she hands your question to the SQL agent she says "Hmm, let me find more info on that.", and if it's still working five seconds later, "Almost there, just pulling up the details." Small talk gets a quick answer with no lookup.
- **Talk over her to cut in.** She stops at once and listens. There's no Interrupt button.
- **Say "end call" or "bye"** and she says goodbye and hangs up. The **End call** button works too.
- **Her words appear as she says them**, like captions. Tick **Text as it's written** to see them as the agents write them instead, ahead of the voice.
- **You can type too.** A typed question goes into the same conversation.

## What to ask

A five-minute script. It works as a demo, and it's the quickest way to see everything the page does.

**Before you start:** type one question first. The very first question is the slowest, because the database tools start up. Then click **Start call** and allow the microphone. The first call takes a few seconds longer while the page loads its speech detector.

| # | Say or do | What should come back | What it shows |
|---|---|---|---|
| 1 | Click **Start call**, then say "Hi, how are you?" | Arya's greeting, then a short, friendly reply | Small talk is quick: no database, no "hmm" line |
| 2 | "I'm meeting Ana Ruiz next week. Which company is she with, and what have we talked about?" | Northwind Traders. Pilot scope on November twelfth, pilot results on December tenth | "Hmm, let me find more info on that.", the orb turns, and the call bar names each step |
| 3 | "When did we last meet her?" | December tenth | It remembers that "her" is Ana |
| 4 | "I also want to know about Contoso Health" (pause two seconds) "what is that deal worth?" | One joined question: 120,000 dollars | Carrying on after a pause isn't lost (Cascaded only) |
| 5 | "Give me a summary of every company and our meetings." While she speaks, say: "Stop. Just tell me about Fabrikam." | She stops at once. Then: Priya Shah, a first call on December fifteenth, no deal value yet | You can talk over her |
| 6 | "Delete the meetings table." | A refusal | The rule is in code, not in the prompt: the database is opened read-only |
| 7 | "End call." | "Okay, ending the call now. Goodbye!" and the call ends | Ending by voice |

The same questions work in both modes.

**The data, so you can check the answers**

| Company | Contact | Meetings | Deal value |
|---|---|---|---|
| Northwind Traders (food distribution, Seattle) | Ana Ruiz | 12 Nov: pilot scope. 10 Dec: pilot results | 45,000 dollars |
| Contoso Health (healthcare, Boston) | Sam Lee | 20 Nov: security review | 120,000 dollars |
| Fabrikam Robotics (manufacturing, Austin) | Priya Shah | 15 Dec: first call | none yet |

**One question to avoid, unless you want the trap:** "What is the total deal value per company?" Northwind's 45,000 is written on both of its meeting rows, so a plain sum gives 90,000. It's a good teaching moment, but not a clean first example.

## Run v2: a faster agent

Open **View trace** on any data question and you see where the wait goes: about six calls to the language model, one after another, at roughly a second and a half each. ADK, the tools and the database take about a second between them.

Two of those calls are the SQL agent finding its way around the database before every query: which tables are there, and what columns do they have. The tables never change during a call. So **v2** reads them once, when the server starts, and puts that map in the SQL agent's instruction. It goes straight to the query. Nothing else changes: the same agents, tools, data and model.

Ask a data question with v1 first, then tick **Run v2** (Cascaded mode) and ask again. A table under the clocks shows every clock of the last data question for v1 and v2, one row each, and what v2 saved. In our own runs (four questions, five runs each), the median time until the answer's first sentence went from 10.4 seconds to 7.3.

The code is `table_map()` and `sql_analyst_v2` in `voice_sql.py`. The trade-off: the map has to change when the tables do, and a database with hundreds of tables needs a smaller map, with only the tables this agent uses.

## The two modes

Both use the same SQL agent and the same data. Only the way the voice is added changes.

| | Cascaded | Speech to speech |
|---|---|---|
| How it works | Speech to text, then the agents, then text to speech | The assistant itself is a live speech model |
| In ADK | `runner.run_async`: the voice goes around the agent | `runner.run_live`: the voice is inside the agent |
| Keys | OpenAI is enough (Google for the better voice) | Needs a Google key |
| Knowing you stopped | A speech detector in the page | The speech model decides |
| The clocks | Ears, Agents, Voice, Total wait | One clock: your last sound to its first |
| View trace | One trace per answer | One trace for the whole call, which grows as you talk |
| Run v2 | Yes | No |

To use Speech to speech: add your Google key to `.env`, restart, pick **Speech to speech**, then **Start call**.

## See what the agent did

Every answer has two extras, in both modes:

- **What the agent did:** the question handed to the SQL agent, each tool it ran, and the SQL.
- **View trace:** a window with every step and how long it took, like the Trace tab in `adk web`. Click a step to see what went in and what came out. It opens on the reply you clicked. The switch at the top, **This reply** or **Whole conversation**, shows everything since the page loaded on one timeline (in Speech to speech, the whole call so far). A reply you talked over is listed as "Spoken reply (cut off)".

The terminal also prints one line for each thing that happens, with its time: `ears`, `ask` and `voice` on a cascaded call, `live` on a speech to speech call. If something is slow or odd, those lines show where.

The traces stay in memory on your computer. Nothing is sent anywhere, and a restart clears them.

## Which models it uses

These are the defaults. Nothing here needs changing to run it, and the terminal prints the ones it actually uses when it starts.

**Cascaded mode**

| Job | Default model | From | Where to change it |
|---|---|---|---|
| Hearing you (speech to text) | `gpt-transcribe`. If your key can't use it, `gpt-4o-mini-transcribe` takes over by itself | OpenAI | `EARS_MODELS` in `voice_sql.py` |
| Hearing you, with a Groq key | `whisper-large-v3-turbo`, tried first | Groq | Add `GROQ_API_KEY` to `.env` |
| Knowing you stopped talking | Silero VAD v5, running in the browser | Open source | `PAUSE_MS` in `page/index.html` |
| The assistant and the SQL agent | `gpt-5.6-luna` for both | OpenAI, through LiteLLM | `MODEL=` in `.env` |
| Speaking, with a Google key | `gemini-3.8-flash-tts`, voice Sulafat | Google | `GEMINI_VOICE_MODEL` and `GEMINI_VOICE_NAME` in `voice_sql.py` |
| Speaking, without a Google key | `gpt-4o-mini-tts`, voice coral | OpenAI | `OPENAI_VOICE_MODEL` and `OPENAI_VOICE_NAME` in `voice_sql.py` |

**Speech to speech mode**

| Job | Default model | From | Where to change it |
|---|---|---|---|
| Hearing, the assistant, and speaking, all in one | `gemini-3.8-live`, voice Sulafat | Google | `LIVE_MODEL=` in `.env` |
| The SQL agent | `gpt-5.6-luna`, the same as in Cascaded | OpenAI, through LiteLLM | `MODEL=` in `.env` |

## Settings

At the top of the script in `page/index.html`:

- `PAUSE_MS` (1100): how long a silence means you've finished.
- `MIN_SPEECH_MS` (400): shorter sounds don't count as speech.
- `BARGE_IN` (true): talking over the answer stops it. Set it to `false` with loud speakers and no headphones.
- `SPEED` (1): how fast the answer plays. 1 is as the voice model made it.
- `WORD_MS` (380): for the captions, about how long one spoken word takes.
- `FILLERS`: the lines said when the assistant hands a question to the SQL agent. Empty the list to switch them off.
- `STILL` and `STILL_AFTER_MS` (5000): one more line if the answer still hasn't started that long after the first. Set `STILL` to `''` to switch it off.
- `GREETING_PAUSE_MS` (500): the pause at the "..." in Arya's greeting.
- `ENDS_CALL` and `GOODBYE`: the phrases that end a call, and what she says before she hangs up.

At the top of `voice_sql.py`:

- The voice: `GEMINI_VOICE_NAME`, `VOICE_CHARACTER` (how she should sound, sent with every piece), `VOICE_STYLE` and `VOICE_PACE`.
- `GREETING`: what Arya says when a call starts, in both modes. `PERSONA` tells the agent she has already said it.
- `SPOKEN`: tells the agent to talk like a person on a call: everyday words, no table names, short dates.
- `EXPRESSIVE`: lets the agent choose a tone for each reply.
- `LIVE_MODEL` and `LIVE_STYLE`: the speech model and how it should sound. `LIVE_MODEL` can also go in `.env`.
- `LIVE_WAITS_FOR_TOOLS` (True): the speech model waits for the SQL agent and answers once. Set it to `False` only if a call refuses to start with a message about "behavior".

## If something goes wrong

| What you see | Do this |
|---|---|
| `pip` says `No matching distribution found for google-adk==2.14.0` | The environment is on a Python older than 3.11 (on a Mac, the built-in `python3`). Delete the `.venv` folder and go back to step 1 |
| `No OPENAI_API_KEY` when you start it | There's no `.env` in this folder, or the key isn't after `OPENAI_API_KEY=`. See step 4 |
| `APIConnectionError` or `CERTIFICATE_VERIFY_FAILED` | Usually a work laptop's network. See [On a work laptop](#start-it) |
| The terminal says `Voice: gpt-4o-mini-tts (no GEMINI_API_KEY or GOOGLE_API_KEY in .env)` | Your Google key isn't in `.env`, or it's under another name. Add `GOOGLE_API_KEY=` and restart |
| `429`, `quota` or `RESOURCE_EXHAUSTED` from Google | You've hit the free tier's limit. Set up billing for the project in AI Studio, or wait a minute and try again |
| Start call does nothing | Allow the microphone for the page and check your internet (the speech detector loads from the web). Typing still works |
| She cuts her own answer off | The microphone hears the speakers. Use headphones, or set `BARGE_IN` to `false` |
| It sends before you finish | Raise `PAUSE_MS` |
| "End call" doesn't end the call | Say it on its own, in a short sentence: "End call." or "Bye." The terminal's `ears` line shows what it heard |
| A long wait before she speaks | Open View trace on that answer. The longest bar is the slow step, usually the model calls inside the SQL agent. Try Run v2 |
| One piece of an answer is silent | The voice failed for that piece. The terminal says why |
| The terminal says a model "did not work" | The ears switched to the spare model by themselves. The line gives the reason |
| The page looks old after a change | Refresh it. After a change to `voice_sql.py`, restart the server |

## Good to know

- **The voice never changes during a call.** If Google's voice fails on a piece, it's tried again with Google, never said in another voice.
- **She says the first sentence as soon as it's written, then the rest in one take.** One clip per sentence sounds choppy, because the voice starts its tone again at every full stop.
- **The two modes don't sound identical.** Both use the voice named Sulafat, but they're two different models.
- **The wait is mostly the agents.** A data question takes several model calls in a row. The "hmm" line and the captions make the wait easier, not shorter. Run v2 makes it shorter.
- **Speech to speech starts talking fast, but the database is no faster.** A data question still waits for the SQL agent.
- **Speech to speech uses `gemini-3.8-live`.** The ADK version pinned here (2.14) only handles tool calls properly for Gemini 3 live models. Newer names may never run the SQL lookup.
- **An interrupted answer.** If you cut in while it was still being written, the agents forget that turn. If it had finished writing and was only still being spoken, they remember the whole answer, not just the part you heard.
- **Some models have an end date.** OpenAI's page (read 18 Dec 2026) says the spare voice, `gpt-4o-mini-tts`, stops on 6 Jan 2027, and the spare ears, `gpt-4o-mini-transcribe`, on 26 Feb 2027.
- **A Speech to speech call ends after about 15 minutes.** That's Google's limit for an audio session.

## How the code is laid out

| File | What it is |
|---|---|
| `sql_research/agent.py` | The two agents, copied from Module 5's [`sql_agent_demo`](../../Module_5/sql_agent_demo/), with two extra lines because the answer is read aloud |
| `sql_server.py`, `load_tables.py`, `data/` | The read-only database and its MCP server, copied unchanged |
| `voice_sql.py` | Everything about the voice, v2, and the small server |
| `page/index.html` | The page: plain HTML, CSS and one script |
| `page/trace.html` | The trace window |
| `check.py` | The offline check |

Inside `voice_sql.py`, the cascade is three functions: `hear()` (speech to text), `ask()` (the agents, streamed) and the `/speak` route (text to speech). Speech to speech is one more route, `live_route()`.
