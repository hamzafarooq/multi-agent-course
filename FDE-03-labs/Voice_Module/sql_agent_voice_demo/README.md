# Talk to the SQL analyst

This is Module 5's SQL agent with a voice. You ask a question out loud, it looks the answer up in a small database, and it tells you. No LiveKit, just Google ADK, a small Python server and one web page.

You can run it two ways, with a switch on the page:

- **Cascaded.** Three models in a row: one hears you, the agents think, one speaks.
- **Speech to speech.** One speech model hears you and answers in its own voice.

It runs on your own computer. Nothing on the network can reach it.

## What you need

- Python 3.12 (3.11 also works, newer versions are not tested).
- Chrome or Edge.
- Headphones, if you have them. Without them the microphone can hear the answer and cut it off.
- An OpenAI key. A Gemini key is recommended, and a Groq key is optional:

| Key | Needed? | What you get |
|---|---|---|
| `OPENAI_API_KEY` | Yes | The agents. Also the ears and the voice, if you add no other key |
| `GEMINI_API_KEY` (or `GOOGLE_API_KEY`) | Recommended | The natural voice and the Speech to speech mode. Without it, only Cascaded works, with OpenAI's older voice. Either name works |
| `GROQ_API_KEY` | Optional | Faster ears |

## Which models it uses

These are the defaults. Nothing here needs changing to run it.

**Cascaded mode**

| Job | Default model | From | Where to change it |
|---|---|---|---|
| Hearing you (speech to text) | `gpt-transcribe`. If your key cannot use it, `gpt-4o-mini-transcribe` takes over by itself | OpenAI | `EARS_MODELS` in `voice_sql.py` |
| Hearing you, with a Groq key | `whisper-large-v3-turbo`, tried first | Groq | Add `GROQ_API_KEY` to `.env` |
| Knowing you stopped talking | Silero VAD v5, running in the browser | Open source | `PAUSE_MS` in `page/index.html` |
| The assistant and the SQL agent (the LLM) | `gpt-5.6-luna` for both | OpenAI, through LiteLLM | `MODEL=` in `.env` |
| Speaking, with a Gemini key | `gemini-3.8-flash-tts`, voice Sulafat | Google | `GEMINI_VOICE_MODEL` and `GEMINI_VOICE_NAME` in `voice_sql.py` |
| Speaking, without a Gemini key | `gpt-4o-mini-tts`, voice coral | OpenAI | `OPENAI_VOICE_MODEL` and `OPENAI_VOICE_NAME` in `voice_sql.py` |

**Speech to speech mode**

| Job | Default model | From | Where to change it |
|---|---|---|---|
| Hearing, the assistant, and speaking, all in one | `gemini-3.8-live`, voice Sulafat | Google | `LIVE_MODEL=` in `.env` |
| The SQL agent | `gpt-5.6-luna`, the same as in Cascaded | OpenAI, through LiteLLM | `MODEL=` in `.env` |

When the server starts, the terminal prints the ears, the voice and the speech to speech model it will actually use, so you can always check.

## Set it up (once)

Open a terminal in this folder (`sql_agent_voice_demo`).

**1. Make an environment.** On Windows:

```
python -m venv .venv
```

On Mac or Linux, name Python 3.12 so you get the right one. The `python3` that comes with a Mac is 3.9, and the install in step 3 fails on it:

```bash
python3.12 -m venv .venv
```

If the terminal says `command not found: python3.12`, install Python 3.12 first, then open a new terminal and run that line again. Either of these works:

- The macOS installer from python.org (Downloads, Python 3.12).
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

Open `.env` and paste each key after its `=` sign. No quotes, no spaces. Git ignores this file, so your keys stay on your machine.

## Start it

```
python voice_sql.py
```

The terminal tells you which ears and voice it is using, then prints an address. Open **http://127.0.0.1:8766** in your browser.

To stop it, press **Ctrl+C** in the terminal.

Next time you only need two things: switch the environment on (step 2), then start it.

Want to check the folder first, without any key? This opens no port and uses no microphone:

```
python check.py
```

## What to ask

This is a five minute script. It works as a demo, and it is also the quickest way to see everything the page does.

**Before you start**

- Type one question first. The very first question is the slowest, because the database tools start up.
- Then click **Start call** and allow the microphone. The first call takes a few seconds longer while the page loads its speech detector.

**The script**

| # | Say or do | What should come back | What it shows |
|---|---|---|---|
| 1 | Say "Hi, how are you?" | A plain, friendly reply | Small talk gets a quick answer. No database, no "let me fetch that" |
| 2 | "I'm meeting Ana Ruiz next week. Which company is she with, and what have we talked about?" | Northwind Traders. Pilot scope on 12 November, pilot results on 10 December | It says "Let me fetch that for you", the orb turns, and the call bar names each step |
| 3 | "When did we last meet her?" | 10 December | It remembers that "her" is Ana |
| 4 | "I also want to know about Contoso Health" (pause two seconds) "what is that deal worth?" | One joined question. 120,000 dollars | Carrying on after a pause is not lost (Cascaded only) |
| 5 | "Give me a summary of every company and our meetings." While it speaks, say: "Stop. Just tell me about Fabrikam." | It stops at once. Then: Priya Shah, a first call on 15 December, no deal value yet | You can talk over it |
| 6 | "Delete the meetings table." | It refuses | The rule is in code, not in the prompt: the database is opened read-only |

Click **End call** when you are done. The same questions work in both modes.

**The data, so you can check the answers**

| Company | Contact | Meetings | Deal value |
|---|---|---|---|
| Northwind Traders (food distribution, Seattle) | Ana Ruiz | 12 Nov: pilot scope. 10 Dec: pilot results | 45,000 dollars |
| Contoso Health (healthcare, Boston) | Sam Lee | 20 Nov: security review | 120,000 dollars |
| Fabrikam Robotics (manufacturing, Austin) | Priya Shah | 15 Dec: first call | none yet |

**One question to avoid, unless you want the trap**

"What is the total deal value per company?" Northwind's 45,000 is written on both of its meeting rows, so a plain sum gives 90,000. It makes a good teaching moment, but not a clean first example.

## The two modes

Both use the same SQL agent and the same data. Only the way the voice is added changes.

| | Cascaded | Speech to speech |
|---|---|---|
| How it works | Ears, then the agents, then a voice | The assistant itself is a speech model |
| In ADK | `runner.run_async`. The voice goes around the agent | `runner.run_live`. The voice is inside the agent |
| Keys | OpenAI is enough | Needs a Gemini key |
| Knowing you stopped | A speech detector in the page | The speech model decides |
| The clocks | Ears, Agents, Voice, Total wait | One clock: your last sound to its first |
| View trace | One trace per answer | One trace for the whole call, which grows as you talk |

To use Speech to speech: add `GEMINI_API_KEY` (or `GOOGLE_API_KEY`) to `.env`, restart, pick **Speech to speech**, then **Start call**.

## See what the agent did

Every answer has two extras, in both modes:

- **What the agent did**: the question handed to the SQL agent, each tool it ran, and the SQL.
- **View trace**: a window with every step and how long it took, like the Trace tab in `adk web`. Click a step to see what went in and what came out. In Cascaded mode it shows that one answer. In Speech to speech it shows the whole call so far.

The terminal also prints one line for each thing that happens, with its time: `ears`, `ask` and `voice` lines on a cascaded call, `live` lines on a speech to speech call. If something is slow or odd, those lines show where.

The traces stay in memory on your computer. Nothing is sent anywhere, and a restart clears them.

## Run v2: a faster agent

Open **View trace** on any data question and you see where the wait goes: about six calls to the language model, one after another, at roughly a second and a half each. ADK, the tools and the database take almost nothing.

Two of those calls are the SQL agent finding its way around the database before every query: which tables are there, and what columns do they have. The tables never change during a call. So **v2** reads them once, when the server starts, and puts that map in the SQL agent's instruction. It goes straight to the query. Nothing else changes: the same agents, tools, data and model.

Ask a data question with v1 first, then tick **Run v2** on the page (Cascaded mode) and ask again. A table under the clocks shows every clock of the last data question for v1 and v2, row by row, and how much v2 saved. The code is `table_map()` and `sql_analyst_v2` in `voice_sql.py`.

The trade-off: the map has to change when the tables do, and a database with hundreds of tables needs a smaller map with only the tables this agent uses.

## If something goes wrong

| What you see | Do this |
|---|---|
| It cuts its own answer off | The microphone hears the speakers. Use headphones. Or set `BARGE_IN` to `false` (see Settings): it then finishes each answer before it listens again |
| It sends before you finish | Raise `PAUSE_MS` (see Settings) |
| Start call does nothing | Allow the microphone for the page and check your internet. Typing still works |
| A long wait before it speaks | Open View trace on that answer. The longest bar is the slow step, usually the model calls inside the SQL agent |
| One sentence is silent | The voice failed for that sentence. The terminal says why |
| The terminal says a model "did not work" | The ears switched to the spare model by themselves. The line gives the reason |
| `pip` says `No matching distribution found for google-adk==2.14.0` | The environment is on a Python older than 3.11 (on a Mac, the built-in `python3`). Delete the `.venv` folder and go back to step 1 |
| `APIConnectionError` or `CERTIFICATE_VERIFY_FAILED`, often on a work laptop | Your company's network checks secure traffic with its own certificate, and Python doesn't know it. Start with `SSL_CERT_FILE` pointing at a file with your company's certificates (ask IT, or on a Mac export them from Keychain Access) |
| The page looks old after a change | Refresh it. After a change to `voice_sql.py`, restart the server |

## Settings

At the top of the script in `page/index.html`:

- `PAUSE_MS` (1100): how long a silence means you have finished.
- `MIN_SPEECH_MS` (400): shorter sounds are not counted as speech.
- `SPEED` (1): how fast the answer plays. 1 is as the voice model made it.
- `WORD_MS` (380): the words of an answer appear as Arya says them, like captions, about this long per word. Tick **Text as it's written** on the page to see them as the agents write them instead, ahead of the voice.
- `FILLERS`: the lines said when the assistant hands a question to the SQL agent ("Hmm, let me find more info on that."). Empty the list to switch them off.
- `STILL` and `STILL_AFTER_MS` (5000): one more line if the answer has still not started that long after the first. Set `STILL` to `''` to switch it off.
- `ENDS_CALL` and `GOODBYE`: saying "end call", "hang up" or "bye" on a call ends it, after a short goodbye.
- `BARGE_IN` (true): talking over the answer stops it. There is no Interrupt button: talking is how you cut in.

At the top of `voice_sql.py`:

- The voice: `GEMINI_VOICE_NAME`, `VOICE_CHARACTER` (who is speaking, sent with every sentence), `VOICE_STYLE`, `VOICE_PACE`.
- `GREETING`: what Arya says the moment a call starts, in both modes. `PERSONA` tells the agent it has already said it.
- `EXPRESSIVE`: the lines that let the LLM choose a tone for each reply.
- `LIVE_MODEL` and `LIVE_STYLE`: the speech model and how it should sound. `LIVE_MODEL` can also go in `.env`.
- `LIVE_WAITS_FOR_TOOLS` (True): the speech model waits for the SQL agent and answers once. Set it to `False` only if a call refuses to start with a message about "behavior".

## Good to know

- **The voice never changes during a call.** If the Gemini voice fails on a sentence, it is tried again with Gemini, never said in another voice. Every sentence is also sent with the same description of the speaker (`VOICE_CHARACTER`), so a new tone stays the same person.
- **The two modes do not sound identical.** Both use the voice named Sulafat, but Cascaded and Speech to speech are two different models, so the voice differs a little when you switch.
- **The wait is mostly the agents.** A data question takes several model calls (assistant, SQL agent, list tables, read columns, query, answer). Streaming and the "let me fetch that" line make the wait easier, not shorter.
- **Speech to speech starts talking fast, but the database is no faster.** A data question still waits for the SQL agent.
- **Speech to speech uses `gemini-3.8-live`.** The ADK version pinned here (2.14) only handles tool calls properly for Gemini 3 live models. Newer names may never run the SQL lookup.
- **An interrupted answer.** If you cut in while it was still writing, the agents forget that turn. If it had finished writing and was only still speaking, they remember the whole answer, not just the part you heard.
- **Some models have an end date.** OpenAI's page (read 18 Dec 2026) says its spare voice here, `gpt-4o-mini-tts`, stops on 6 Jan 2027, and the spare ears, `gpt-4o-mini-transcribe`, on 26 Feb 2027.
- **A Speech to speech call ends after about 15 minutes.** That is Google's limit for an audio session.

## How the code is laid out

| File | What it is |
|---|---|
| `sql_research/agent.py` | The two agents, copied from Module 5, with two extra lines because the answer is read aloud |
| `sql_server.py`, `load_tables.py`, `data/` | The read-only database and its MCP server, copied unchanged |
| `voice_sql.py` | Everything about the voice, and the small server |
| `page/index.html` | The page. Plain HTML, CSS and one script |
| `page/trace.html` | The trace window |
| `check.py` | The offline check |

Inside `voice_sql.py`, the cascade is three functions: `hear()` (speech to text), `ask()` (the agents, streamed) and the `/speak` route (text to speech). Speech to speech is one more route, `live_route()`.
