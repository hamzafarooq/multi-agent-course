"""A voice for the SQL analyst agent: it streams its answer, and you can talk over it.

    you speak  ->  hear()  ->  ask()  ->  speak()  ->  you listen
                   ears        the ADK agents      voice
                   (OpenAI)                        (Gemini 3.8 Flash TTS, or OpenAI)

A cascade: ears before the agent, a voice after it. How a turn runs:

    ask()    sends the answer as it is written, and each finished sentence as soon as it is one
    speak()  sends the audio as it is made, so the page starts playing before the clip is complete
    a turn that is cut off (you carried on talking, or talked over it) leaves no trace in the session
    every turn is traced: each agent, LLM call, tool call and MCP message, with its time (View trace on the page)
    expressive mode: the LLM opens each reply with a tone, and the voice follows it without reading it aloud

And a second way, behind a switch on the page: speech to speech. With a Gemini key the assistant itself becomes
a speech model (ADK's run_live), so your audio goes in and its audio comes out. See live_route() at the end.

Run:   python voice_sql.py      then open the address it prints.
"""

import asyncio
import json
import os
import re
import sqlite3
import struct
import subprocess
import sys
import time
import warnings
from contextlib import asynccontextmanager

# LiteLLM prints this harmless warning on every model call with the newest OpenAI models. Keep the terminal readable.
warnings.filterwarnings("ignore", message="Pydantic serializer warnings")

# ADK records every step of a turn as OpenTelemetry spans. These two lines make it also record
# what went in and out (the prompts, the SQL, the results), so the trace window can show them.
os.environ.setdefault("OTEL_SEMCONV_STABILITY_OPT_IN", "gen_ai_latest_experimental")
os.environ.setdefault("OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT", "SPAN_ONLY")

import uvicorn
from fastapi import FastAPI, Request, WebSocket
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from google import genai
from google.adk import Agent
from google.adk.agents.live_request_queue import LiveRequestQueue
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.runners import InMemoryRunner, Runner
from google.adk.tools.agent_tool import AgentTool
from google.genai import types
from openai import AsyncOpenAI
from opentelemetry import context, trace
from opentelemetry.sdk.trace import SpanProcessor, TracerProvider

from sql_research.agent import root_agent, sql_analyst  # also loads .env


def gemini_key():
    """The Gemini key, under either name: GEMINI_API_KEY, or GOOGLE_API_KEY as Google's own libraries call it."""
    return os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- Settings. The LLM is set in sql_research/agent.py (MODEL in .env changes it). ----
# Speech to text, tried in this order. gpt-transcribe is OpenAI's current one (their page, 18 Dec 2026).
# gpt-4o-mini-transcribe is the one before it, kept as a spare until OpenAI switches it off on 26 Feb 2027.
EARS_MODELS = ["gpt-transcribe", "gpt-4o-mini-transcribe"]
# With GROQ_API_KEY in .env, Whisper on Groq is tried first: it is fast.
if os.getenv("GROQ_API_KEY"):
    EARS_MODELS.insert(0, "groq/whisper-large-v3-turbo")
# The voice. Gemini's takes a direction well and sounds the most natural. It needs GEMINI_API_KEY (or GOOGLE_API_KEY) in .env.
# Without that key, OpenAI's voice is used. The voice never changes inside a call.
VOICE = "gemini" if gemini_key() else "openai"
GEMINI_VOICE_MODEL, GEMINI_VOICE_NAME = "gemini-3.8-flash-tts", "Sulafat"   # Google calls it warm
OPENAI_VOICE_MODEL, OPENAI_VOICE_NAME = "gpt-4o-mini-tts", "coral"
VOICE_STYLE = "warm and relaxed"                   # the tone, when the LLM did not choose one
VOICE_PACE = "A relaxed, unhurried pace."     # added to every direction
# Who is speaking, sent with every piece. Ask for a person talking, not reading: telling it to keep "a steady pitch"
# made it flat and robotic (Hamza, 18 Dec, after comparing samples).
VOICE_CHARACTER = ("Sound like a friendly colleague on a phone call, not someone reading: natural intonation that rises "
                   "and falls, relaxed, with a little warmth and a smile in the voice.")
# The voice gets the first sentence on its own, so it starts at once, then the rest of the answer as one take.
# One clip per sentence restarts the voice's tone at every full stop, which sounds choppy.
PORT = 8766

# Arya greets first, the moment a call starts: the page plays this line (cascaded), the speech model says it (speech to speech).
GREETING = "Hello... I'm Arya. How can I help you today?"   # the page pauses at the "...": see GREETING_PAUSE_MS there
PERSONA = f"""
Your name is Arya. Every call opens with you saying: "{GREETING}" You have already said it, so never say your
name or "how can I help" again unless they ask who you are. If they greet you, answer briefly and warmly in a few words,
for example "I'm doing well, thanks for asking. What would you like to know?", and otherwise go straight to what they asked."""
# How a reply should sound on a call: said, not written. Added here, so the agent file stays close to Module 5's.
SPOKEN = """
You are talking on the phone, so write the way people talk: everyday words, contractions, and a natural start such as
"So," or "Sure," when it fits. Don't name tables or say where the data came from unless they ask; that overrides
the line above about saying which table. Say dates the short way, "November twelfth", and leave out the year
when it is this year."""

# Expressive mode: the LLM chooses how each reply should sound. Added here, so the agent file stays close to Module 5's.
EXPRESSIVE = """
Start every reply with the tone to say it in, in square brackets, in two or three plain words.
Examples: [warm and upbeat] [calm and clear] [gently apologetic] [quietly pleased].
Choose the tone from what the person just asked and from the news you are giving them.
Keep it small: the same person in a slightly different mood, never a different character.
The voice follows the square brackets and does not read them aloud."""

# Speech to speech, the other way to give an ADK agent a voice: the assistant itself becomes a speech model.
# Your audio goes in, its audio comes out, with no separate ears or voice. ADK's live mode needs a Gemini
# Live model, so this needs GEMINI_API_KEY. gemini-3.8-live is the newest one ADK 2.14 knows how to drive
# (newer names such as gemini-4-live are not recognised by it, and their tool calls may hang).
LIVE_MODEL = os.getenv("LIVE_MODEL", "gemini-3.8-live")
LIVE_STYLE = """
You are on a live voice call. Sound warm and relaxed, like a friendly colleague.
Speak a little slower than normal conversation, never rushed, with a soft breath before a longer sentence.
Keep one steady voice for the whole call: the same pitch, pace and accent in every reply, also after you fetch something.
Let your mood follow the news a little, never your voice.
Before you ask sql_analyst, say one short line such as "Hmm, let me find more info on that", so the wait is never silent.
Ask sql_analyst once per question, with the whole question in plain words. Never write SQL yourself:
you do not know the tables' column names, sql_analyst does. Then give the answer once.
Answer in one or two short sentences unless the person asks for more.
If the caller says "end call", "hang up" or goodbye, say one short goodbye and nothing else: the call then ends."""
# A live model, left alone, carries on talking while a tool runs and answers again when the result lands.
# True makes it wait for the SQL agent's answer and speak once. If a call refuses to start with a message
# about "behavior", set this to False.
LIVE_WAITS_FOR_TOOLS = True


class WaitingTool(AgentTool):
    def _get_declaration(self):
        declaration = super()._get_declaration()
        if LIVE_WAITS_FOR_TOOLS:
            declaration.behavior = types.Behavior.BLOCKING
        return declaration


live_agent = Agent(name="assistant", model=LIVE_MODEL, instruction=root_agent.instruction + PERSONA + SPOKEN + LIVE_STYLE,
                   tools=[WaitingTool(sql_analyst)])   # the same SQL agent, still on its own LLM
LIVE = RunConfig(
    response_modalities=["AUDIO"],
    speech_config=types.SpeechConfig(voice_config=types.VoiceConfig(
        prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=GEMINI_VOICE_NAME))),   # the cascade's voice
    input_audio_transcription=types.AudioTranscriptionConfig(),    # what you said, as text for the page
    output_audio_transcription=types.AudioTranscriptionConfig(),   # what it said
)

root_agent.instruction += PERSONA + SPOKEN + EXPRESSIVE   # EXPRESSIVE: the cascade only, a speech model chooses its own tone


# ---- v2: the same two agents, but the SQL agent is handed the table map up front ----
# v1 is Module 5's SQL agent: on every question it spends two model calls finding its way
# (list_tables, then describe_table) before it writes the query. The tables do not change during a call,
# so v2 reads them once, at start-up, and puts that map in the SQL agent's instruction. Same tools, same data.

def table_map() -> str:
    """What list_tables and describe_table would tell the SQL agent: every table, its columns, two example rows."""
    db = os.path.join(HERE, "data", "app.db")
    if not os.path.exists(db):
        subprocess.run([sys.executable, os.path.join(HERE, "load_tables.py")], check=True, capture_output=True)
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        lines = []
        for (table,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
            columns = conn.execute(f'PRAGMA table_info("{table}")').fetchall()
            rows = conn.execute(f'SELECT * FROM "{table}" LIMIT 2').fetchall()
            lines.append(f"{table}: " + ", ".join(f"{c[1]} {c[2]}" for c in columns)
                         + "\n  for example: " + "; ".join(map(str, rows)))
        return "\n".join(lines)
    finally:
        conn.close()


sql_analyst_v2 = Agent(
    name="sql_analyst", model=sql_analyst.model, description=sql_analyst.description, tools=sql_analyst.tools,
    instruction=f"""You answer data questions by querying the database. You already know its tables:
{table_map()}
So go straight to run_query. Call list_tables or describe_table only if a query fails.
Never estimate a number: run SQL. Reply with the answer, then the SQL you ran.""",
)
root_agent_v2 = Agent(name="assistant", model=root_agent.model, instruction=root_agent.instruction,
                      tools=[AgentTool(sql_analyst_v2)])

APP, USER = "voice_sql", "student"
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY") or "missing")
# Groq speaks OpenAI's API, so the same library reaches it at another address
groq = AsyncOpenAI(api_key=os.getenv("GROQ_API_KEY") or "missing", base_url="https://api.groq.com/openai/v1")
# v1beta: the version of Google's API that serves the TTS models
gemini = genai.Client(api_key=gemini_key(),
                      http_options=types.HttpOptions(api_version="v1beta")) if VOICE == "gemini" else None
runner = InMemoryRunner(agent=root_agent, app_name=APP)
live_runner = InMemoryRunner(agent=live_agent, app_name=APP)

SENTENCE_END = re.compile(r"(?<=[.!?])\s+")

# ---- Traces: kept in this process's memory, for the last 50 turns. Nothing is sent anywhere. ----
traces = {}     # trace id of a turn -> the spans of that turn that have finished
watching = {}   # trace id of a turn in flight -> the queue its page is reading
# For the trace window's "This reply" / "Whole conversation" switch:
asked_in, asked_by = {}, {}   # cascaded: conversation -> the traces of its answers, and trace -> its conversation
replies = {}                  # speech to speech: trace of a call -> [(reply id, its step)], in the order they were said


class KeepSpans(SpanProcessor):
    def on_end(self, span):
        trace_id = format(span.context.trace_id, "032x")
        turn = traces.get(trace_id)
        if turn is None or len(turn) >= 3000:   # only our turns (the web server records spans of its own), and not without end
            return
        turn.append(span)
        # A tool the SQL agent just finished (list_tables, run_query ...): tell the page now, so the wait shows progress.
        # The assistant's own tool calls already reach the page as events.
        details = span.attributes
        if details.get("gen_ai.tool.name") == "(merged tools)":   # ADK's wrapper around tools run side by side: not a step
            return
        if trace_id in watching and span.name.startswith("execute_tool ") and details.get("gen_ai.agent.name") != runner.agent.name:
            watching[trace_id].put_nowait({"step": {
                "kind": "ran", "who": details.get("gen_ai.tool.name", ""), "text": str(details.get("gen_ai.tool.call.arguments", ""))}})


provider = TracerProvider()
provider.add_span_processor(KeepSpans())
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("voice_sql")
unfinished = {}   # call id -> (the task running its turn, how many events the session held before that turn)


# ---- The three steps of one turn ----

async def hear(audio: bytes) -> str:
    """Ears: a recording in, the words out."""
    while True:
        name = EARS_MODELS[0]
        who, model = (groq, name[5:]) if name.startswith("groq/") else (client, name)
        try:
            reply = await who.audio.transcriptions.create(model=model, file=("question.wav", audio))
            return reply.text.strip()
        except Exception as error:
            if len(EARS_MODELS) == 1:
                raise
            print(f"{name} did not work ({type(error).__name__}: {error}). Using {EARS_MODELS[1]} from now on.")
            del EARS_MODELS[0]


def runner_for(version: int):
    """v1 or v2 for this turn. Both share one session store, so a call can switch mid-conversation."""
    if version == 2:
        return Runner(app_name=APP, agent=root_agent_v2, session_service=runner.session_service)
    return runner


async def agent_events(text: str, session_id: str, version: int = 1):
    """One turn of the agent, as it happens: its steps, its tone, its words, and each sentence once it is whole."""
    said, unsaid, in_pieces, first_said = "", "", False, False
    opening, tone = "", ""   # opening: the start of a message, held until we know whether it begins with a [tone]
    message = types.Content(role="user", parts=[types.Part(text=text)])
    streaming = RunConfig(streaming_mode=StreamingMode.SSE)   # the answer arrives in pieces
    async for event in runner_for(version).run_async(user_id=USER, session_id=session_id, new_message=message, run_config=streaming):
        for part in (event.content and event.content.parts) or []:
            if part.function_call:
                if event.partial:
                    continue   # the call while it is still being written, piece by piece: wait for the whole one
                call = part.function_call
                yield {"step": {"kind": "asked", "who": call.name, "text": str(dict(call.args or {}))}}
            elif part.function_response:
                result = part.function_response.response or {}
                result = result.get("result") or result
                yield {"step": {"kind": "got back", "who": part.function_response.name, "text": str(result)[:1500]}}
            elif part.text and not part.thought:
                piece = part.text
                if event.partial:
                    in_pieces = True
                elif in_pieces:        # the whole message once more, after its pieces: already sent...
                    in_pieces = False
                    piece, opening = opening or "", None     # ...except an opening "[" that never closed: plain text after all
                if opening is not None:                      # still at the start of this message
                    opening += piece
                    start = opening.lstrip()
                    if start.startswith("[") and "]" not in start:
                        continue                             # a tone tag that has not closed yet
                    if start.startswith("["):
                        tone, piece = start[1:].split("]", 1)
                        tone, piece = tone.strip(), piece.lstrip()
                        yield {"tone": tone}
                    elif start:
                        piece = opening
                    else:
                        continue                             # only spaces so far
                    opening = None
                if not event.partial:
                    opening = ""                             # a whole message at once: the next one starts fresh
                said += piece
                unsaid += piece
                if piece:
                    yield {"text": piece}
                if not first_said:   # the first sentence goes to the voice as soon as it is whole; the rest waits
                    first, *rest = SENTENCE_END.split(unsaid, maxsplit=1)
                    if rest and first.strip():
                        yield {"say": first.strip(), "tone": tone}
                        first_said, unsaid = True, rest[0]
    if opening:   # a "[" that never closed: it was ordinary text after all
        said, unsaid = said + opening, unsaid + opening
        yield {"text": opening}
    if unsaid.strip():
        yield {"say": unsaid.strip(), "tone": tone}
    yield {"answer": said.strip()}


async def forget_unfinished(session_id: str):
    """A turn that was cut off leaves no trace: stop it, and drop what it wrote into the session."""
    task, mark = unfinished.pop(session_id, (None, 0))
    if task is None:
        return
    task.cancel()
    await asyncio.gather(task, return_exceptions=True)
    # shortcut: reaches into InMemorySessionService's own storage, safe while google-adk is pinned.
    # With a database session service, use runner.rewind_async instead.
    del runner.session_service.sessions[APP][USER][session_id].events[mark:]


async def ask(text: str, session_id: str, version: int = 1):
    """The agent, as in Module 5, streamed. One ADK session per call id, so follow-up questions work.

    The turn runs in its own task. If the page stops reading (you spoke again), the task is
    stopped and the next question starts from a session that never saw the cut-off turn.
    """
    await forget_unfinished(session_id)
    sessions = runner.session_service
    if not await sessions.get_session(app_name=APP, user_id=USER, session_id=session_id):
        await sessions.create_session(app_name=APP, user_id=USER, session_id=session_id)
    mark = len(sessions.sessions[APP][USER][session_id].events)
    queue = asyncio.Queue()

    async def run():
        # A trace of its own (an empty context), so it does not hang under the web request that started it.
        with tracer.start_as_current_span("turn", context=context.Context()) as span:
            trace_id = format(span.get_span_context().trace_id, "032x")
            traces[trace_id] = []   # everything ADK does in this turn is collected under this id
            while len(traces) > 50:
                del traces[next(iter(traces))]
            asked_in.setdefault(session_id, []).append(trace_id)
            asked_by[trace_id] = session_id
            watching[trace_id] = queue
            await queue.put({"trace": trace_id})
            try:
                async for item in agent_events(text, session_id, version):
                    await queue.put(item)
                await queue.put(None)
            except Exception as error:
                await queue.put(error)
            finally:
                del watching[trace_id]

    task = asyncio.create_task(run())
    unfinished[session_id] = (task, mark)
    try:
        while (item := await queue.get()) is not None:
            if isinstance(item, Exception):
                raise item
            yield item
        del unfinished[session_id]   # read to the end: this turn stays in the session
    finally:
        task.cancel()                # does nothing if the turn already finished


def direction(tone: str) -> str:
    """How to say it: who is speaking (always the same), the LLM's tone if it chose one, then the pace. Never read aloud."""
    return f"{VOICE_CHARACTER} Tone, kept subtle: {tone or VOICE_STYLE}. {VOICE_PACE}"


# A browser will not play bare samples, so the audio starts with a WAV header. Its two length fields
# hold the largest number, which players read as "length not known yet", so pieces can follow as they are made.
WAV_START = struct.pack("<4sI4s4sIHHIIHH4sI", b"RIFF", 0xFFFFFFFF, b"WAVE",
                        b"fmt ", 16, 1, 1, 24000, 48000, 2, 16, b"data", 0xFFFFFFFF)


async def speak_gemini(text: str, tone: str = ""):
    """Voice, Gemini 3.8 Flash TTS: a sentence and its tone in, its samples out, piece by piece as Google makes them."""
    part = {"text": f'"{text}"', "speech_metadata": {"style": direction(tone)}}
    # Google's library has no named setting for the direction yet, so it rides in extra_body,
    # which is added to the request as it is. AUDIO_L16 = plain samples: 24,000 a second, 16 bits, one channel.
    config = types.GenerateContentConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=GEMINI_VOICE_NAME))),
        http_options=types.HttpOptions(extra_body={
            "contents": [{"parts": [part]}],
            "generationConfig": {"response_format": {"audio": {"mime_type": "AUDIO_L16"}}},
        }),
    )
    async for chunk in await gemini.aio.models.generate_content_stream(model=GEMINI_VOICE_MODEL, contents=text, config=config):
        content = chunk.candidates[0].content if chunk.candidates else None
        for piece in (content.parts if content and content.parts else []):
            if piece.inline_data and piece.inline_data.data:
                yield piece.inline_data.data


async def speak_openai(text: str, tone: str = ""):
    """Voice, OpenAI: a sentence and its tone in, MP3 audio out, piece by piece as it is made."""
    request = client.audio.speech.with_streaming_response.create(
        model=OPENAI_VOICE_MODEL, voice=OPENAI_VOICE_NAME, input=text, instructions=direction(tone), response_format="mp3")
    async with request as reply:
        async for piece in reply.iter_bytes():
            yield piece


# ---- A small local server so a web page can use those three steps ----

@asynccontextmanager
async def lifespan(app):
    yield
    for task, _ in unfinished.values():
        task.cancel()
    await runner.close()   # stops the MCP server the SQL agent started


app = FastAPI(lifespan=lifespan)


@app.exception_handler(Exception)
async def say_what_failed(request, error):
    return JSONResponse({"error": f"{type(error).__name__}: {error}"}, status_code=500)


@app.get("/")
async def page():
    # no-store: the browser always asks again, so an edit to the page shows on a plain refresh
    return FileResponse(os.path.join(HERE, "page", "index.html"), headers={"Cache-Control": "no-store"})


@app.get("/greeting")
async def greeting():
    return {"text": GREETING}   # the page says it when a cascaded call starts


@app.get("/trace")
async def trace_page():
    return FileResponse(os.path.join(HERE, "page", "trace.html"), headers={"Cache-Control": "no-store"})


cut_off = {}   # the trace of a cascaded answer you talked over -> (when, the words said by then)


@app.post("/trace/{trace_id}/cut")
async def trace_cut(trace_id: str, request: Request):
    """The page says you talked over this answer. The voice plays in the browser, so only the page knows."""
    if trace_id in traces:
        cut_off[trace_id] = (time.time_ns(), (await request.body()).decode("utf-8", "replace")[:2000])
    return {}


@app.get("/trace/{trace_id}")
async def trace_data(trace_id: str, whole: bool = False, reply: str = ""):
    """The steps for the trace window: who ran inside whom, when, for how long, with what.

    Cascaded: one answer, or with whole=1 every answer of the same conversation on one timeline.
    Speech to speech: the whole call, or with reply=<id> only the steps of that reply.
    """
    together = [t for t in asked_in.get(asked_by.get(trace_id), []) if t in traces] if whole else []
    ids = together or [trace_id]
    spans = sorted((s for t in ids for s in traces.get(t, [])), key=lambda s: s.start_time)
    done = not together and any(s.name in ("turn", "call") for s in spans)   # its outermost step has ended (a conversation can go on)
    said = replies.get(trace_id, [])
    at = next((i for i, (which, _) in enumerate(said) if which == reply), None)
    if at is not None and not whole:   # one reply of a live call: from the end of the reply before it to its own end
        own = said[at][1]
        begin, end = said[at - 1][1].end_time if at else 0, own.end_time or float("inf")
        # Not the steps that hold the whole call (they began earlier and end later); a lookup made before its first sound counts
        spans = [s for s in spans if begin <= s.start_time <= end and (s.end_time <= end or s.start_time >= own.start_time)]
        done = done or own.end_time is not None
    wrappers = {s.context.span_id: s.parent for s in spans if s.name.startswith("invoke_workflow")}   # repeat invoke_agent
    rows, turns = [], {}
    for s in spans:
        if s.context.span_id in wrappers:
            continue
        parent = s.parent
        while parent and parent.span_id in wrappers:
            parent = wrappers[parent.span_id]
        rows.append({
            "id": format(s.context.span_id, "016x"),
            "parent": format(parent.span_id, "016x") if parent else None,
            "name": s.name,
            "start": (s.start_time - spans[0].start_time) / 1e6,   # milliseconds after the first step began
            "ms": (s.end_time - s.start_time) / 1e6,
            "failed": not s.status.is_ok,
            "details": {key: str(value) for key, value in s.attributes.items()},
        })
        if s.name == "turn":
            turns[format(s.context.trace_id, "032x")] = rows[-1]["id"]
    for t in ids:
        if t in cut_off and spans:   # cascaded: the same row a live call gets when you talk over it
            when, words = cut_off[t]
            rows.append({
                "id": "cut-" + t, "parent": turns.get(t), "name": "reply cut off",
                "start": (when - spans[0].start_time) / 1e6, "ms": 0, "failed": False,
                "details": {"gen_ai.output.messages": words} if words else {}})
    rows.sort(key=lambda row: row["start"])   # the cut-off rows go where they happened
    return {"done": done, "spans": rows}


def note(step: str, began: float, what) -> None:
    """One line in the terminal per thing that happens on a cascaded call, with the seconds it took."""
    print(f"  {step:5} {time.monotonic() - began:5.1f} s | {str(what)[:110]}")


@app.post("/hear")
async def hear_route(request: Request):
    began = time.monotonic()
    text = await hear(await request.body())
    note("ears", began, f"{EARS_MODELS[0]} heard: {text}")
    return {"text": text}


@app.post("/ask")
async def ask_route(request: Request):
    body = await request.json()

    async def lines():   # one JSON object per line, sent as each thing happens
        began = time.monotonic()
        version = 2 if body.get("version") == 2 else 1
        note("ask", began, {"question": body["text"], "version": version})
        try:
            async for item in ask(body["text"], body["session"], version):
                if "text" not in item and "trace" not in item:   # the steps and sentences, not the word-by-word pieces
                    note("ask", began, item)
                yield json.dumps(item) + "\n"
        except Exception as error:
            note("ask", began, f"failed: {type(error).__name__}: {error}")
            yield json.dumps({"error": f"{type(error).__name__}: {error}"}) + "\n"

    return StreamingResponse(lines(), media_type="application/x-ndjson")


@app.get("/speak")
async def speak_route(text: str, tone: str = ""):
    began = time.monotonic()
    if VOICE != "gemini":
        async def spoken():
            first = True
            async for piece in speak_openai(text, tone):
                if first:
                    note("voice", began, f"first sound for: {text}")
                    first = False
                yield piece

        return StreamingResponse(spoken(), media_type="audio/mpeg")
    # One voice for the whole call. If Gemini fails we ask Gemini again, never another provider's voice.
    for wait in (0.5, 1.5, None):
        try:
            pieces = speak_gemini(text, tone)
            first = await anext(pieces, None)   # the request goes out here, so a failure shows before we answer
            if first is None:
                raise RuntimeError("Gemini sent no audio")
            break
        except Exception as error:
            print(f"Gemini's voice failed ({type(error).__name__}: {error}). "
                  + ("Trying again." if wait else "This sentence is not spoken."))
            if wait is None:
                raise   # the page shows that one sentence had no voice
            await asyncio.sleep(wait)
    note("voice", began, f"first sound for: {text}")

    async def sound():   # the header, the first piece, then the rest as it arrives
        yield WAV_START + first
        async for piece in pieces:
            yield piece

    return StreamingResponse(sound(), media_type="audio/wav")


def live_items(event):
    """What one event of a live call means for the page: sound as bytes, everything else as a small dict."""
    for part in (event.content and event.content.parts) or []:
        if part.inline_data and part.inline_data.data and (part.inline_data.mime_type or "").startswith("audio/"):
            yield part.inline_data.data   # the assistant's voice: 24,000 samples a second, 16 bits, one channel
        elif part.function_call and not event.partial:
            yield {"step": {"kind": "asked", "who": part.function_call.name, "text": str(dict(part.function_call.args or {}))}}
        elif part.function_response:
            result = part.function_response.response or {}
            yield {"step": {"kind": "got back", "who": part.function_response.name, "text": str(result.get("result") or result)[:1500]}}
    # The words of both sides arrive in pieces (whole: False), then once more complete (whole: True)
    for who, said in (("you", event.input_transcription), ("assistant", event.output_transcription)):
        if said and said.text:
            yield {who: said.text, "whole": not event.partial}
    if event.interrupted:
        yield {"interrupted": True}   # you talked over it: the page drops the sound it still holds
    if event.turn_complete:
        yield {"done": True}
    if event.error_message:
        yield {"error": event.error_message}


@app.websocket("/live")
async def live_route(socket: WebSocket):
    """Speech to speech. The page sends the microphone as it is heard and plays what comes back.

    in:   bytes = your voice (16,000 samples a second, 16 bits, one channel), text = a typed question
    out:  bytes = the assistant's voice, JSON = the words, the steps and the signals in live_items()
    """
    await socket.accept()
    if not gemini_key():
        await socket.send_json({"error": "Speech to speech needs GEMINI_API_KEY (or GOOGLE_API_KEY) in .env. Add it and start again."})
        return await socket.close()
    session = await live_runner.session_service.create_session(app_name=APP, user_id=USER)
    queue = LiveRequestQueue()
    inner_steps = asyncio.Queue()   # what the SQL agent's own tools do, as KeepSpans sees them finish

    async def from_page():
        while True:
            message = await socket.receive()
            if message["type"] == "websocket.disconnect":
                return
            if message.get("bytes"):
                queue.send_realtime(types.Blob(data=message["bytes"], mime_type="audio/pcm;rate=16000"))
            elif message.get("text"):
                queue.send_content(types.Content(role="user", parts=[types.Part(text=message["text"])]))

    began = time.monotonic()

    async def to_page():
        sounds = 0
        # A live model speaks over one open connection, so ADK records no step for what it says. We record one
        # per reply, from its first sound to its end, so the trace fills as you talk and not only at End call.
        reply, asked, said, part = None, "", "", ""   # the step, your last words, its finished words, the words arriving
        events = live_runner.run_live(user_id=USER, session_id=session.id, live_request_queue=queue, run_config=LIVE)
        try:
            async for event in events:
                for item in live_items(event):
                    if isinstance(item, bytes):
                        if reply is None:
                            reply, said, part = tracer.start_span("reply"), "", ""   # a step under the call's own
                            reply_id = format(reply.get_span_context().span_id, "016x")
                            replies[trace_id].append((reply_id, reply))
                            await socket.send_json({"reply": reply_id})   # so this answer's View trace can open on it
                        sounds += 1
                        await socket.send_bytes(item)
                        continue
                    if "you" in item and item["whole"]:
                        asked = item["you"]
                    elif "assistant" in item and not item["whole"]:
                        part += item["assistant"]
                    elif "assistant" in item and (part or not said.rstrip().endswith(item["assistant"].strip())):
                        said, part = said + item["assistant"].strip() + " ", ""   # ADK can send the whole text twice
                    if reply and ("done" in item or "interrupted" in item):   # before the page hears of it
                        words = {"gen_ai.input.messages": asked, "gen_ai.output.messages": (said + part).strip()}
                        reply.set_attributes({key: text for key, text in words.items() if text})   # the greeting has no question
                        if "interrupted" in item:
                            reply.update_name("reply cut off")   # you talked over it: the trace window says so
                        reply.end()
                        reply = None
                    if item.get("whole", True):   # the terminal shows the call as it happens, without the word-by-word pieces
                        print(f"  live {time.monotonic() - began:6.1f} s | {sounds:3} sound pieces | {str(item)[:110]}")
                        sounds = 0
                    await socket.send_json(item)
        finally:
            if reply:
                reply.end()   # the call ended while it was speaking

    async def steps_to_page():
        while True:
            step = await inner_steps.get()
            note("live", began, step)
            await socket.send_json(step)

    # One trace for the whole call (an empty context, so it does not hang under the web request).
    # Everything ADK does while the call runs is collected under it, for the View trace window.
    with tracer.start_as_current_span("call", context=context.Context()) as span:
        trace_id = format(span.get_span_context().trace_id, "032x")
        traces[trace_id] = []
        while len(traces) > 50:
            del traces[next(iter(traces))]
        replies[trace_id] = []
        watching[trace_id] = inner_steps
        await socket.send_json({"trace": trace_id})
        # A speech model only speaks when spoken to. This nudge, never shown on the page, makes Arya greet first.
        queue.send_content(types.Content(role="user", parts=[types.Part(text=f'(The caller just joined. Say: "{GREETING}")')]))
        tasks = [asyncio.create_task(job()) for job in (from_page, to_page, steps_to_page)]
        try:
            done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)   # the page left, or the model did
            for task in done:
                task.result()   # raises here if that side failed
        except Exception as error:
            print(f"The live call failed ({type(error).__name__}: {error}).")
            try:
                await socket.send_json({"error": f"{type(error).__name__}: {error}"})
            except Exception:
                pass   # the page is already gone
        finally:
            del watching[trace_id]
            queue.close()
            for task in tasks:
                task.cancel()
            try:
                await socket.close()
            except Exception:
                pass   # already closed


if __name__ == "__main__":
    if not os.getenv("OPENAI_API_KEY"):
        sys.exit("No OPENAI_API_KEY. Copy .env.example to .env in this folder and paste your key after the = sign.")
    subprocess.run([sys.executable, os.path.join(HERE, "load_tables.py")], check=True)   # CSVs -> data/app.db
    print(f"\nEars:  {EARS_MODELS[0]}" + ("" if os.getenv("GROQ_API_KEY") else " (no GROQ_API_KEY in .env)"))
    print(f"Voice: {GEMINI_VOICE_MODEL if VOICE == 'gemini' else OPENAI_VOICE_MODEL + ' (no GEMINI_API_KEY or GOOGLE_API_KEY in .env)'}")
    print(f"Speech to speech: {LIVE_MODEL if VOICE == 'gemini' else 'off (no GEMINI_API_KEY or GOOGLE_API_KEY in .env)'}")
    print(f"Open http://127.0.0.1:{PORT} in your browser. Press Ctrl+C here to stop.\n")
    # 127.0.0.1 = this computer only. Nothing on the network can reach it.
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")
