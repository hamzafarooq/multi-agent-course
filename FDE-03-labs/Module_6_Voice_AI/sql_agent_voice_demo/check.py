"""Offline check for the voice SQL agent demo (streaming, turns that can be cut off).

    python check.py

Made-up key. Opens no port, uses no microphone, never calls OpenAI and never opens .env.
It does start the MCP server (sql_server.py) as a child process, the way the agent does.
Needs httpx on top of requirements.txt (FastAPI's test client uses it):  pip install httpx
"""

import asyncio
import json
import logging
import os
import struct
import subprocess
import sys
from contextlib import asynccontextmanager
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)

import dotenv

dotenv.load_dotenv = lambda *args, **kwargs: False   # the check never opens .env
os.environ["OPENAI_API_KEY"] = "sk-made-up-for-the-check"
os.environ.pop("GEMINI_API_KEY", None)   # start on the OpenAI voice; the Gemini voice is tested with a stand-in below
os.environ.pop("GOOGLE_API_KEY", None)   # the same key under Google's own name
os.environ.pop("GROQ_API_KEY", None)     # start on OpenAI's ears; Groq's are tested with a stand-in below

subprocess.run([sys.executable, "load_tables.py"], check=True, capture_output=True)
assert os.path.exists(os.path.join("data", "app.db")), "load_tables.py did not write data/app.db"
print("ok  load_tables.py built data/app.db")

from fastapi.testclient import TestClient
from google.adk import Agent
from google.adk.models.base_llm import BaseLlm
from google.adk.models.base_llm_connection import BaseLlmConnection
from google.adk.models.llm_response import LlmResponse
from google.adk.runners import InMemoryRunner
from google.adk.tools.agent_tool import AgentTool
from google.genai import types

import voice_sql
from sql_research.agent import root_agent, sql_tools

# The stand-in LLM reports no token counts, and ADK warns about that on every call: noise in this check
logging.getLogger("google_adk.google.adk.telemetry._metrics").setLevel(logging.ERROR)

assert "read aloud" in root_agent.instruction, "the assistant's instruction lost its line for speech"
assert "square brackets" in root_agent.instruction, "expressive mode was not added to the assistant's instruction"
assert "meetings: meeting_id" in voice_sql.sql_analyst_v2.instruction and "list_tables and describe_table" not in voice_sql.sql_analyst_v2.instruction, \
    "v2's SQL agent must get the table map instead of looking the tables up"
assert voice_sql.runner_for(2).session_service is voice_sql.runner.session_service, "v1 and v2 must share one session store"
print("ok  v2: the SQL agent has the table map, and v1 and v2 share the conversation")


def reply(text, partial=None):
    return LlmResponse(content=types.Content(role="model", parts=[types.Part(text=text)]), partial=partial)


seen_unfinished = []   # tool calls the stand-in sent while still unfinished


class Scripted(BaseLlm):
    """Stands in for the LLM.

    sql     call run_query once, then answer with what came back
    pieces  send the answer in these pieces, then once more whole, as a streaming model does
    stall   after the tool has answered, never reply (a turn that gets cut off)
    """

    model: str = "scripted"
    sql: str = ""
    tool: str = "run_query"
    pieces: list[str] = []
    stall: bool = False

    async def generate_content_async(self, llm_request, stream=False):
        last = llm_request.contents[-1]
        back = [p.function_response for p in last.parts if p.function_response]
        if back and self.stall:
            await asyncio.sleep(60)
        if back:
            yield reply("Here is what the database says. " + str(back[0].response))
        elif self.sql:
            args = {"sql": self.sql} if self.tool == "run_query" else {"request": self.sql}
            if stream:   # as a streaming model does: the call first arrives unfinished, with no arguments yet
                seen_unfinished.append(self.tool)
                unfinished = types.FunctionCall(name=self.tool, will_continue=True)
                yield LlmResponse(content=types.Content(role="model", parts=[types.Part(function_call=unfinished)]), partial=True)
            call = types.FunctionCall(name=self.tool, args=args)
            yield LlmResponse(content=types.Content(role="model", parts=[types.Part(function_call=call)]))
        elif self.pieces:
            for piece in self.pieces:
                yield reply(piece, partial=True)
            yield reply("".join(self.pieces))
        else:
            yield reply("A plain answer.")


def use(agent):
    voice_sql.runner = InMemoryRunner(agent=agent, app_name=voice_sql.APP)
    voice_sql.unfinished.clear()


async def events_of(session_id):
    session = await voice_sql.runner.session_service.get_session(
        app_name=voice_sql.APP, user_id=voice_sql.USER, session_id=session_id)
    return session.events


async def agent_and_database():
    names = sorted(tool.name for tool in await sql_tools.get_tools())
    assert names == ["describe_table", "list_tables", "run_query"], names
    print("ok  the MCP server offers its three tools through ADK:", ", ".join(names))

    # A turn with a tool call, read to the end
    use(Agent(name="counter", model=Scripted(sql="SELECT COUNT(*) FROM meetings"), tools=[sql_tools]))
    items = [item async for item in voice_sql.ask("How many meetings are there?", "call-1")]
    steps = [item["step"] for item in items if "step" in item]
    assert [s["kind"] for s in steps] == ["asked", "got back"] and "(4,)" in steps[1]["text"], steps
    assert seen_unfinished and "SELECT" in steps[0]["text"], "an unfinished tool call must not show as a step with empty brackets"
    assert "(4,)" in items[-1]["answer"], items[-1]
    assert any("say" in item for item in items), items
    assert "call-1" not in voice_sql.unfinished
    print("ok  ask() ran a real ADK turn: the tool was called, the database answered 4 meetings")

    spans = voice_sql.traces[items[0]["trace"]]
    names = [s.name for s in spans]
    assert "turn" in names and "execute_tool run_query" in names and any(n.startswith("generate_content") for n in names), names
    tool = next(s for s in spans if s.name == "execute_tool run_query")
    assert "SELECT COUNT(*) FROM meetings" in tool.attributes["gen_ai.tool.call.arguments"], dict(tool.attributes)
    print(f"ok  the turn was traced: {len(spans)} steps, and the tool step holds the SQL that ran")

    second = voice_sql.ask("And again?", "call-1")
    await second.__anext__()   # read one thing, then stop reading
    await second.aclose()
    asked = [e for e in await events_of("call-1") if e.author == "user"]
    assert len(asked) == 2, len(asked)
    await voice_sql.forget_unfinished("call-1")
    asked = [e for e in await events_of("call-1") if e.author == "user"]
    assert len(asked) == 1, len(asked)
    print("ok  a second question joins the same ADK session; left unread, it is dropped again")

    # Two agents, as in the real lab: what the inner agent's tools do reaches the page while the turn runs
    inner = Agent(name="sql_analyst", description="runs SQL", model=Scripted(sql="SELECT COUNT(*) FROM companies"), tools=[sql_tools])
    use(Agent(name="assistant", model=Scripted(sql="how many companies", tool="sql_analyst"), tools=[AgentTool(inner)]))
    steps = [item["step"] async for item in voice_sql.ask("How many companies?", "call-5") if "step" in item]
    assert [(s["kind"], s["who"]) for s in steps] == [
        ("asked", "sql_analyst"), ("ran", "run_query"), ("got back", "sql_analyst")], steps
    assert "SELECT COUNT(*) FROM companies" in steps[1]["text"], steps[1]
    print("ok  the SQL agent's own tool call (with its SQL) reaches the page between asking it and its answer")

    # Expressive mode: a tone tag that opens the reply is taken out of the words and sent with each sentence
    use(Agent(name="talker", model=Scripted(pieces=["[warm and", " upbeat] Sam Lee is ", "your contact. Good news."])))
    items = [item async for item in voice_sql.ask("Who is my contact?", "call-6")]
    assert {"tone": "warm and upbeat"} in items, items
    assert "".join(i["text"] for i in items if "text" in i) == "Sam Lee is your contact. Good news.", items
    assert [(i["say"], i["tone"]) for i in items if "say" in i] == [
        ("Sam Lee is your contact.", "warm and upbeat"), ("Good news.", "warm and upbeat")], items
    assert items[-1] == {"answer": "Sam Lee is your contact. Good news."}, items[-1]
    use(Agent(name="talker", model=Scripted(pieces=["[not a tone, the bracket never closes"])))
    items = [item async for item in voice_sql.ask("Odd", "call-7")]
    assert items[-1] == {"answer": "[not a tone, the bracket never closes"}, items
    print("ok  the LLM's [tone] is removed from the words, shown as the tone, and sent with every sentence")

    # A streamed answer: pieces go out as they come, sentences as soon as each is whole, nothing twice
    use(Agent(name="talker", model=Scripted(pieces=["Sam Lee is ", "your contact. You last ", "spoke in November."])))
    items = [item async for item in voice_sql.ask("Who is my contact?", "call-2")]
    assert [i["text"] for i in items if "text" in i] == ["Sam Lee is ", "your contact. You last ", "spoke in November."], items
    assert [i["say"] for i in items if "say" in i] == ["Sam Lee is your contact.", "You last spoke in November."], items
    assert all(i["tone"] == "" for i in items if "say" in i), items
    assert items[-1] == {"answer": "Sam Lee is your contact. You last spoke in November."}, items[-1]
    first_say = next(n for n, i in enumerate(items) if "say" in i)
    assert first_say < len(items) - 2, "the first sentence must go out before the answer is complete"
    print("ok  a streamed answer: 3 pieces of text, 2 sentences for the voice, the first before the answer ends")

    # A turn that is cut off after its tool call leaves no trace, and the next turn works
    stalling = Scripted(sql="SELECT COUNT(*) FROM meetings", stall=True)
    use(Agent(name="slow", model=stalling, tools=[sql_tools]))
    turn =voice_sql.ask("I'm meeting Ana Ruiz", "call-3")
    async for item in turn:
        if item.get("step", {}).get("kind") == "got back":
            break                                   # the page stops reading here: you carried on talking
    await turn.aclose()
    assert "call-3" in voice_sql.unfinished
    left = await events_of("call-3")
    assert any(p.function_call for e in left for p in (e.content.parts if e.content else [])), "expected a half-finished turn"
    stalling.stall = False
    items = [item async for item in voice_sql.ask("I'm meeting Ana Ruiz next week, what is the deal worth?", "call-3")]
    assert "(4,)" in items[-1]["answer"], items[-1]
    asked = [e.content.parts[0].text for e in await events_of("call-3") if e.author == "user"]
    assert asked == ["I'm meeting Ana Ruiz next week, what is the deal worth?"], asked
    print("ok  a cut-off turn is stopped and removed from the session; the joined question then runs cleanly")

    await voice_sql.runner.close()   # stops the MCP child process


asyncio.run(agent_and_database())


# ---- The four addresses, in process (no port), with stand-ins for the two OpenAI audio calls ----

seen = {}


class FakeSpeech:
    def __init__(self, **kwargs):
        seen["voice"] = kwargs

    async def __aenter__(self):
        return self

    async def __aexit__(self, *error):
        return False

    async def iter_bytes(self):
        yield b"pretend "
        yield b"mp3"


class FakeOpenAI:
    class audio:
        class transcriptions:
            @staticmethod
            async def create(model, file):
                seen["ears"] = (model, file[0], file[1])
                return SimpleNamespace(text="  Who is my contact at Contoso Health?  ")

        class speech:
            class with_streaming_response:
                create = FakeSpeech


class FakeGemini:
    class aio:
        class models:
            @staticmethod
            async def generate_content_stream(model, contents, config):
                seen["gemini"] = (model, contents, config)
                seen["gemini tries"] = seen.get("gemini tries", 0) + 1
                if seen.get("gemini fails"):
                    raise RuntimeError("quota")

                async def chunks():
                    for _ in range(2):
                        part = SimpleNamespace(inline_data=SimpleNamespace(data=b"\x01\x00" * 1200))
                        yield SimpleNamespace(candidates=[SimpleNamespace(content=SimpleNamespace(parts=[part]))])

                return chunks()


class FakeLine(BaseLlmConnection):
    """Stands in for the open line to a Gemini Live model: it waits for your sound, then answers once."""

    def __init__(self, tool, cut=False):
        self.tool = tool   # ask this tool once before answering, as on a data question
        self.cut = cut     # you talk over the answer after its first word
        self.heard, self.typed = [], []
        self.spoke, self.hung_up, self.tool_answered = asyncio.Event(), asyncio.Event(), asyncio.Event()
        self.answered = False

    async def send_history(self, history):
        pass

    async def send_content(self, content):
        if any(part.function_response for part in content.parts):
            self.tool_answered.set()
        else:
            self.typed.append(content.parts[0].text)

    async def send_realtime(self, blob):
        self.heard.append(blob)
        self.spoke.set()

    async def receive(self):
        if not self.answered:
            self.answered = True
            await self.spoke.wait()
            said = lambda text, done: types.Transcription(text=text, finished=done)
            sound = types.Blob(data=b"\x02\x00" * 240, mime_type="audio/pcm;rate=24000")
            yield LlmResponse(input_transcription=said("Who is my ", False), partial=True)
            yield LlmResponse(input_transcription=said("Who is my contact?", True), partial=False)
            if self.tool:
                call = types.FunctionCall(id="call-1", name=self.tool, args={"request": "how many companies"})
                yield LlmResponse(content=types.Content(role="model", parts=[types.Part(function_call=call)]))
                await self.tool_answered.wait()
            yield LlmResponse(content=types.Content(role="model", parts=[types.Part(inline_data=sound)]))
            yield LlmResponse(output_transcription=said("Sam ", False), partial=True)
            if self.cut:
                yield LlmResponse(interrupted=True)
            else:
                yield LlmResponse(output_transcription=said("Sam Lee.", True), partial=False)
                yield LlmResponse(turn_complete=True)
        await self.hung_up.wait()

    async def close(self):
        self.hung_up.set()


class FakeLive(BaseLlm):
    model: str = "fake-live"
    tool: str = ""
    cut: bool = False

    async def generate_content_async(self, llm_request, stream=False):
        yield reply("not used on a live call")

    @asynccontextmanager
    async def connect(self, llm_request):
        seen["live request"] = llm_request
        seen["line"] = FakeLine(self.tool, self.cut)
        yield seen["line"]


def said_as(tone):   # every sentence goes to the voice with the same speaker named first, then its tone, then the pace
    return f"{voice_sql.VOICE_CHARACTER} Tone, kept subtle: {tone}. {voice_sql.VOICE_PACE}"


voice_sql.client = FakeOpenAI
use(Agent(name="talker", model=Scripted(pieces=["Sam Lee. ", "From the meetings table."])))

with TestClient(voice_sql.app, raise_server_exceptions=False) as web:
    page = web.get("/")
    assert page.status_code == 200 and "Start call" in page.text and "End call" in page.text
    assert page.headers["cache-control"] == "no-store"
    print("ok  GET /       serves the page, never cached")

    heard = web.post("/hear", content=b"RIFFsound", headers={"Content-Type": "audio/wav"})
    assert heard.json() == {"text": "Who is my contact at Contoso Health?"}, heard.text
    assert seen["ears"] == ("gpt-transcribe", "question.wav", b"RIFFsound"), seen["ears"]
    print("ok  POST /hear  sends the clip to the ears model and returns the words")

    # With a Groq key the clip goes to Whisper on Groq, under Groq's own model name, and OpenAI's ears are not asked
    async def groq_ears(model, file):
        seen["groq ears"] = model
        return SimpleNamespace(text="Heard by Groq.")

    voice_sql.groq = SimpleNamespace(audio=SimpleNamespace(transcriptions=SimpleNamespace(create=groq_ears)))
    voice_sql.EARS_MODELS.insert(0, "groq/whisper-large-v3-turbo")
    seen.pop("ears")
    heard = web.post("/hear", content=b"RIFFsound", headers={"Content-Type": "audio/wav"})
    assert heard.json() == {"text": "Heard by Groq."} and seen["groq ears"] == "whisper-large-v3-turbo" and "ears" not in seen
    del voice_sql.EARS_MODELS[0]
    print("ok  POST /hear  with a Groq key sends the clip to Whisper on Groq instead")

    real_ears = FakeOpenAI.audio.transcriptions.create

    async def not_for_this_key(model, file):
        if model == "gpt-transcribe":
            raise RuntimeError("model not found")
        return await real_ears(model, file)

    FakeOpenAI.audio.transcriptions.create = staticmethod(not_for_this_key)
    print("    (the check now makes the ears fail on purpose. The next line is expected.)")
    heard =web.post("/hear", content=b"RIFFsound", headers={"Content-Type": "audio/wav"})
    assert heard.json() == {"text": "Who is my contact at Contoso Health?"}, heard.text
    assert seen["ears"][0] == "gpt-4o-mini-transcribe" and voice_sql.EARS_MODELS == ["gpt-4o-mini-transcribe"]
    print("ok  if the newer ears model is refused, the one before it takes over and the question still gets through")

    asked = web.post("/ask", json={"text": "Hello", "session": "call-4"})
    lines = [json.loads(line) for line in asked.text.splitlines()]
    assert asked.headers["content-type"].startswith("application/x-ndjson")
    assert [i["say"] for i in lines if "say" in i] == ["Sam Lee.", "From the meetings table."], lines
    assert lines[-1] == {"answer": "Sam Lee. From the meetings table."}, lines[-1]
    print("ok  POST /ask   streams the answer as lines: text, sentences for the voice, then the whole answer")

    window = web.get("/trace")
    assert window.status_code == 200 and "Trace of one turn" in window.text
    traced = web.get("/trace/" + lines[0]["trace"]).json()
    kinds = [row["name"].split(" ")[0] for row in traced["spans"]]
    assert traced["done"] and kinds[0] == "turn" and "invoke_agent" in kinds and "generate_content" in kinds, kinds
    assert "invoke_workflow" not in kinds, kinds
    by_id = {row["id"]: row for row in traced["spans"]}
    assert all(row["parent"] in by_id for row in traced["spans"][1:]), "a step lost its parent"
    assert web.get("/trace/unknown").json() == {"done": False, "spans": []}
    print("ok  GET /trace  serves the trace window and the steps of a turn, each under its parent")

    # You talked over that answer's voice: the page says so, and the trace gets the same row a live call gets
    assert web.post("/trace/unknown/cut", content="Sam").status_code == 200 and not voice_sql.cut_off
    assert web.post("/trace/" + lines[0]["trace"] + "/cut", content="Sam Lee. From the").status_code == 200
    rows = web.get("/trace/" + lines[0]["trace"]).json()["spans"]
    cut = [row for row in rows if row["name"] == "reply cut off"]
    assert len(cut) == 1 and cut[0]["details"] == {"gen_ai.output.messages": "Sam Lee. From the"}, cut
    assert cut[0]["parent"] == next(row["id"] for row in rows if row["name"] == "turn") and cut[0]["start"] > 0, cut
    print("ok  POST /trace/<id>/cut  adds a cut-off reply, with the words said so far, to a cascaded answer's trace")

    # The trace window's switch, in Cascaded: "Whole conversation" is every answer asked under the same session id
    assert web.post("/ask", json={"text": "And again", "session": "call-4"}).status_code == 200   # a second answer, same conversation
    mine = voice_sql.asked_in[voice_sql.asked_by[lines[0]["trace"]]]
    together = web.get("/trace/" + lines[0]["trace"], params={"whole": 1}).json()
    turns = [row for row in together["spans"] if row["name"] == "turn"]
    assert len(mine) > 1 and len(turns) == len(mine) and not together["done"], (mine, turns)
    assert [row["start"] for row in together["spans"]] == sorted(row["start"] for row in together["spans"])
    assert len(together["spans"]) > len(rows) and len({row["id"] for row in together["spans"]}) == len(together["spans"])
    print("ok  GET /trace/<id>?whole=1  puts every answer of one conversation on one timeline")

    assert voice_sql.VOICE == "openai"
    spoken = web.get("/speak", params={"text": "Sam Lee.", "tone": "warm and upbeat"})
    assert spoken.content == b"pretend mp3" and spoken.headers["content-type"] == "audio/mpeg"
    assert seen["voice"] == dict(model=voice_sql.OPENAI_VOICE_MODEL, voice=voice_sql.OPENAI_VOICE_NAME, input="Sam Lee.",
                                 instructions=said_as("warm and upbeat"), response_format="mp3"), seen["voice"]
    web.get("/speak", params={"text": "Sam Lee."})
    assert seen["voice"]["instructions"] == said_as(voice_sql.VOICE_STYLE)
    print("ok  GET /speak  (OpenAI voice) sends one sentence with its tone and pace, and streams the audio back")

    voice_sql.VOICE, voice_sql.gemini = "gemini", FakeGemini
    spoken = web.get("/speak", params={"text": "Sam Lee.", "tone": "warm and upbeat"})
    assert spoken.headers["content-type"] == "audio/wav", spoken.headers
    riff, _, wave_, fmt, _, kind, channels, rate, _, _, bits, data, length = struct.unpack("<4sI4s4sIHHIIHH4sI", spoken.content[:44])
    assert (riff, wave_, fmt, data) == (b"RIFF", b"WAVE", b"fmt ", b"data") and (kind, channels, rate, bits) == (1, 1, 24000, 16)
    assert length == 0xFFFFFFFF, "the header must say the length is not known yet, so the pieces can follow"
    assert spoken.content[44:] == b"\x01\x00" * 2400, "every piece Gemini sent must follow the header, in order"
    model, words, config = seen["gemini"]
    body = config.http_options.extra_body
    assert model == voice_sql.GEMINI_VOICE_MODEL and words == "Sam Lee."
    assert body["contents"][0]["parts"][0] == {
        "text": '"Sam Lee."', "speech_metadata": {"style": said_as("warm and upbeat")}}, body
    assert config.speech_config.voice_config.prebuilt_voice_config.voice_name == voice_sql.GEMINI_VOICE_NAME
    print("ok  GET /speak  (Gemini voice) sends the sentence and its tone, and passes the audio on piece by piece")

    seen["gemini fails"], seen["gemini tries"], openai_before = True, 0, dict(seen["voice"])
    print("    (the check now makes the Gemini voice fail on purpose. The next three lines are expected.)")
    spoken = web.get("/speak", params={"text": "Sam Lee."})
    assert spoken.status_code == 500 and "quota" in spoken.json()["error"], spoken.text
    assert seen["gemini tries"] == 3 and seen["voice"] == openai_before, "Gemini is tried three times, OpenAI's voice never"
    print("ok  if Gemini's voice fails it is tried again, then reported: the call never switches to another voice")

    # Speech to speech: the page's sound goes down one open line to a (stand-in) live model, its sound comes back
    assert "square brackets" not in voice_sql.live_agent.instruction and "live voice call" in voice_sql.live_agent.instruction
    assert voice_sql.live_agent.tools[0].agent is voice_sql.sql_analyst, "the live assistant must use the same SQL agent"
    waits = voice_sql.live_agent.tools[0]._get_declaration()
    assert waits.behavior == types.Behavior.BLOCKING and waits.name == "sql_analyst", waits
    assert root_agent.tools[0]._get_declaration().behavior is None, "the cascade's tool must stay as it was"
    with web.websocket_connect("/live") as line:
        assert "GEMINI_API_KEY" in line.receive_json()["error"]
    print("ok  WS /live    without a Gemini key says so instead of starting a call")

    os.environ["GEMINI_API_KEY"] = "made-up-for-the-check"
    voice_sql.live_runner = InMemoryRunner(agent=Agent(name="assistant", model=FakeLive()), app_name=voice_sql.APP)
    with web.websocket_connect("/live") as line:
        line.send_bytes(b"\x01\x00" * 640)          # 40 ms of your voice
        got = []
        while {"done": True} not in got:
            message = line.receive()
            got.append(message["bytes"] if message.get("bytes") else json.loads(message["text"]))
        # The call is still open: what it said is in the trace already, so View trace is not empty until End call
        spoken = [row["details"] for row in web.get("/trace/" + got[0]["trace"]).json()["spans"] if row["name"] == "reply"]
        assert spoken == [{"gen_ai.input.messages": "Who is my contact?", "gen_ai.output.messages": "Sam Lee."}], spoken
        line.send_text("And how big is that deal?")   # a typed question goes down the same line
    assert [set(i) for i in got if isinstance(i, dict) and "reply" in i] == [{"reply"}], got   # which reply the bubble holds
    got = [i for i in got if not (isinstance(i, dict) and "reply" in i)]
    assert set(got[0]) == {"trace"}, got[0]
    assert got[1:] == [
        {"you": "Who is my ", "whole": False}, {"you": "Who is my contact?", "whole": True},
        b"\x02\x00" * 240,
        {"assistant": "Sam ", "whole": False}, {"assistant": "Sam Lee.", "whole": True},
        {"done": True}], got
    heard = seen["line"].heard[0]
    assert heard.data == b"\x01\x00" * 640 and heard.mime_type == "audio/pcm;rate=16000", heard.mime_type
    asked_for = seen["live request"].live_connect_config
    assert [str(m.value) for m in asked_for.response_modalities] == ["AUDIO"], asked_for.response_modalities
    assert asked_for.speech_config.voice_config.prebuilt_voice_config.voice_name == voice_sql.GEMINI_VOICE_NAME
    assert asked_for.input_audio_transcription is not None and asked_for.output_audio_transcription is not None
    print("ok  WS /live    carries your sound to the live model and its sound, words and end-of-turn back")

    # You talk over the answer: the trace marks that reply as cut off and keeps the words said so far
    voice_sql.live_runner = InMemoryRunner(agent=Agent(name="assistant", model=FakeLive(cut=True)), app_name=voice_sql.APP)
    with web.websocket_connect("/live") as line:
        line.send_bytes(b"\x01\x00" * 640)
        got = []
        while {"interrupted": True} not in got:
            message = line.receive()
            got.append(message["bytes"] if message.get("bytes") else json.loads(message["text"]))
        cut = [row["details"]["gen_ai.output.messages"] for row in web.get("/trace/" + got[0]["trace"]).json()["spans"] if row["name"] == "reply cut off"]
        assert cut == ["Sam"], cut
    print("ok  WS /live    a reply you talk over is marked as cut off in the trace, with the words said so far")

    # A data question on a live call: the SQL agent's own steps reach the page, and the whole call is traced
    inner = Agent(name="sql_analyst", description="runs SQL", model=Scripted(sql="SELECT COUNT(*) FROM companies"), tools=[sql_tools])
    use(Agent(name="assistant", model=Scripted()))   # KeepSpans compares with this name to find the inner agent's steps
    voice_sql.live_runner = InMemoryRunner(
        agent=Agent(name="assistant", model=FakeLive(tool="sql_analyst"), tools=[voice_sql.WaitingTool(inner)]), app_name=voice_sql.APP)
    with web.websocket_connect("/live") as line:
        line.send_bytes(b"\x01\x00" * 640)
        got = []
        while {"done": True} not in got:
            message = line.receive()
            got.append(message["bytes"] if message.get("bytes") else json.loads(message["text"]))
    steps = [(i["step"]["kind"], i["step"]["who"]) for i in got if isinstance(i, dict) and "step" in i]
    assert steps == [("asked", "sql_analyst"), ("ran", "run_query"), ("got back", "sql_analyst")], steps
    traced = web.get("/trace/" + got[0]["trace"]).json()
    names = [row["name"] for row in traced["spans"]]
    assert traced["done"] and "call" in names and "execute_tool run_query" in names, names
    # The trace window's switch, on a live call: "This reply" leaves out the steps that hold the whole call
    said = next(i["reply"] for i in got if isinstance(i, dict) and "reply" in i)
    one = web.get("/trace/" + got[0]["trace"], params={"reply": said}).json()
    names = [row["name"] for row in one["spans"]]
    assert one["done"] and "reply" in names and "execute_tool run_query" in names and "call" not in names, names
    assert "invoke_agent assistant" not in names and "invoke_agent sql_analyst" in names, names
    assert len(web.get("/trace/" + got[0]["trace"], params={"reply": said, "whole": 1}).json()["spans"]) == len(traced["spans"])
    os.environ.pop("GEMINI_API_KEY")
    use(Agent(name="talker", model=Scripted(pieces=["Sam Lee. ", "From the meetings table."])))
    print("ok  WS /live    a data question shows the SQL agent's steps as they happen, and the call has a trace")

    async def refuse(model, file):
        raise RuntimeError("the ears model said no")

    FakeOpenAI.audio.transcriptions.create = staticmethod(refuse)
    failed = web.post("/hear", content=b"x", headers={"Content-Type": "audio/wav"})
    assert failed.status_code == 500 and "the ears model said no" in failed.json()["error"], failed.text
    print("ok  a failure comes back as a plain message the page can show")

# ---- The page and the writing rules ----

html = open(os.path.join("page", "index.html"), encoding="utf-8").read()
assert "innerHTML" not in open(os.path.join("page", "trace.html"), encoding="utf-8").read()
for address in ("'/hear'", "'/ask'", "'/speak?'", "'/trace?id='", "'/cut'"):
    assert address in html, f"the page never calls {address}"
assert "innerHTML" not in html, "the page must build text with textContent, never innerHTML"
assert "onSpeechRealStart" in html and "onSpeechEnd" in html, "the page lost the speech detector"
assert "event.step.kind === 'asked'" in html and html.count("fetching()") == 1, "the fetching line must wait for the hand-over"
assert "event.tone && !event.say" in html, "the tone would be labelled once per sentence"
print("ok  the page calls the three addresses, uses the speech detector and never uses innerHTML")
print("ok  the page says its fetching line only at the hand-over to the SQL agent, and labels the tone once")
assert "'/live'" in html and 'id="mode-s2s"' in html and "audio/pcm" not in html, "the page lost its speech to speech switch"
assert "interrupt')" not in html and ">Interrupt<" not in html, "the Interrupt button was removed: nothing may still reach for it"
print("ok  the page has the Cascaded / Speech to speech switch and opens the live line")

DASH = chr(0x2014)
for folder, _, files in os.walk("."):
    if ".venv" in folder or "__pycache__" in folder:
        continue
    for name in files:
        if name.endswith((".py", ".html", ".md", ".txt", ".example", ".csv")):
            path = os.path.join(folder, name)
            assert DASH not in open(path, encoding="utf-8").read(), f"em dash in {path}"
print("ok  no em dashes in any file")

print("\n== all checks passed ==")
