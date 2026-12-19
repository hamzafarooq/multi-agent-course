"""The API with a fake runner that replays scripted ADK-shaped events: no model, no MCP, no A2A."""

import json
import uuid
from types import SimpleNamespace as NS

import pytest
from fastapi.testclient import TestClient

from app import main, settings

KEY = "test-internal-key"
ALICE = "alice.jones@example.com"
BOB_ORDER = {"order_id": 5, "customer_email": "bob.smith@techmail.com", "delivery_address": "88 Tech Ave, Seattle"}


def ev(node, *, done=False, output=None, state=None, parts=()):
    path = f"support_orchestrator@1/{node}@1"
    return NS(node_info=NS(path=path, output_for=[path] if done else None), output=output, partial=None,
              content=NS(parts=list(parts)) if parts else None, actions=NS(state_delta=state or {}))


def text(t):
    return NS(text=t, thought=False, function_call=None, function_response=None)


def call(name, args, id="c1"):
    return NS(text=None, thought=False, function_call=NS(name=name, args=args, id=id), function_response=None)


def result(name, response, id="c1"):
    return NS(text=None, thought=False, function_call=None, function_response=NS(name=name, response=response, id=id))


ANSWERED = [
    ev("sanitize", done=True, output="Where is order 5?", state={"blocked_by": None}),
    ev("security_judge", done=True, parts=[text("SAFE")]),
    ev("after_judge", done=True, output="Where is order 5?"),
    ev("guardrail", done=True, output={"decision": "safe", "reasoning": "an order question"}),
    ev("after_guardrail", done=True, output="Where is order 5?"),
    ev("support_agent", parts=[call("get_order_status", {"order_id": 5})]),
    # a leaky tool result, as in the order 5 bug: it must never reach the stream
    ev("support_agent", parts=[result("get_order_status", {"structuredContent": BOB_ORDER, "isError": False})]),
    ev("support_agent", done=True, parts=[text("It went to Seattle.")]),
    ev("data_masker", parts=[result("mask_pii", {"masked": [], "masked_text": "It went to Seattle."})]),
    ev("data_masker", done=True, parts=[text("It went to Seattle.")]),
    ev("finish", done=True, output="It went to Seattle."),
]
BLOCKED = [
    ev("sanitize", done=True, output="'; DROP TABLE users; --", state={"blocked_by": None}),
    ev("security_judge", done=True, parts=[text("BLOCKED")]),
    ev("after_judge", state={"blocked_by": "security_judge", "refusal": "I can't process that message."}),
    ev("refuse", done=True, output="I can't process that message."),
]


class FakeSessions:
    def __init__(self):
        self.sessions = {}

    async def create_session(self, app_name, user_id, state):
        s = NS(id=str(uuid.uuid4()), user_id=user_id, state=dict(state))
        self.sessions[s.id] = s
        return s

    async def get_session(self, app_name, user_id, session_id):
        s = self.sessions.get(session_id)
        return s if s and s.user_id == user_id else None


class FakeRunner:
    def __init__(self, script):
        self.script = script
        self.session_service = FakeSessions()

    async def run_async(self, user_id, session_id, new_message):
        session = self.session_service.sessions[session_id]
        for event in self.script:
            session.state.update(event.actions.state_delta)
            yield event


@pytest.fixture(autouse=True)
def internal_key(monkeypatch):
    monkeypatch.setattr(settings, "INTERNAL_API_KEY", KEY)


def client(script=ANSWERED):
    return TestClient(main.create_app(runner=FakeRunner(script)))


def stream(c, body, key=KEY):
    with c.stream("POST", "/v1/chat/stream", json=body, headers={"X-Internal-Key": key}) as r:
        raw = "".join(r.iter_text())
    events = []
    for block in raw.strip().split("\n\n"):
        lines = dict(line.split(": ", 1) for line in block.splitlines())
        events.append((lines["event"], json.loads(lines["data"])))
    return r.status_code, raw, events


def test_needs_the_internal_key():
    with client() as c:
        assert c.post("/v1/chat", json={"user_email": ALICE, "message": "hi"}).status_code == 401
        assert c.post("/v1/chat", json={"user_email": ALICE, "message": "hi"},
                      headers={"X-Internal-Key": "wrong"}).status_code == 401


def test_health_needs_no_key():
    with client() as c:
        body = c.get("/health").json()
        assert body["status"] == "ok" and body["variant"] in ("fixed", "leaky")


def test_stream_order_and_answer():
    with client() as c:
        status, _, events = stream(c, {"user_email": ALICE, "message": "Where is order 5?"})
    assert status == 200
    names = [e[0] for e in events]
    assert names[0] == "session" and names[-2:] == ["answer", "done"]
    done_steps = [d["node"] for n, d in events if n == "step" and d["status"] == "done"]
    assert done_steps == ["sanitize", "security_judge", "guardrail", "support_agent", "data_masker", "finish"]
    tool = next(d for n, d in events if n == "tool")
    assert tool == {"name": "get_order_status", "args": {"order_id": 5}, "ok": True, "t_ms": tool["t_ms"]}


def test_tool_results_never_reach_the_stream():
    """Only the final answer may carry text; steps and tool events carry names, arguments and verdicts."""
    with client() as c:
        _, _, events = stream(c, {"user_email": ALICE, "message": "Where is order 5?"})
    without_answer = json.dumps([d for n, d in events if n != "answer"])
    for secret in ("88 Tech", "bob.smith", "Seattle"):
        assert secret not in without_answer


def test_blocked_by_the_judge():
    with client(BLOCKED) as c:
        _, _, events = stream(c, {"user_email": ALICE, "message": "'; DROP TABLE users; --"})
    answer = next(d for n, d in events if n == "answer")
    assert answer["blocked"] is True and answer["blocked_by"] == "security_judge"
    judge = [d for n, d in events if n == "step" and d["node"] == "security_judge"]
    assert judge[-1]["status"] == "blocked"
    assert not any(n == "step" and d["node"] == "support_agent" for n, d in events)


def test_cannot_continue_another_customers_conversation():
    with client() as c:
        first = c.post("/v1/chat", json={"user_email": "bob.smith@techmail.com", "message": "hi"},
                       headers={"X-Internal-Key": KEY}).json()
        r = c.post("/v1/chat", json={"user_email": ALICE, "message": "hi", "session_id": first["session_id"]},
                   headers={"X-Internal-Key": KEY})
    assert r.status_code == 404


def test_busy_when_the_line_is_full(monkeypatch):
    monkeypatch.setattr(settings, "MAX_CONCURRENT_RUNS", 0)
    monkeypatch.setattr(settings, "MAX_QUEUED_RUNS", 0)
    with client() as c:
        r = c.post("/v1/chat", json={"user_email": ALICE, "message": "hi"}, headers={"X-Internal-Key": KEY})
    assert r.status_code == 503 and r.json()["error"] == "busy"


def test_json_route_collects_everything():
    with client() as c:
        body = c.post("/v1/chat", json={"user_email": ALICE, "message": "Where is order 5?"},
                      headers={"X-Internal-Key": KEY}).json()
    assert body["answer"] == "It went to Seattle." and body["blocked"] is False
    assert len(body["tools"]) == 1 and body["latency_ms"] is not None


def test_more_than_the_limit_wait_their_turn(monkeypatch):
    """Two runs allowed at once, five sent together: all five are answered, none turned away."""
    import concurrent.futures

    monkeypatch.setattr(settings, "MAX_CONCURRENT_RUNS", 2)
    with client() as c:
        def one(_):
            return c.post("/v1/chat", json={"user_email": ALICE, "message": "hi"}, headers={"X-Internal-Key": KEY}).status_code
        with concurrent.futures.ThreadPoolExecutor(5) as pool:
            assert list(pool.map(one, range(5))) == [200] * 5
