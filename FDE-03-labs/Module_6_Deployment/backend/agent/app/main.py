"""The agent service (the AI backend): the Module 5 support orchestrator behind an API.

    GET  /health            is everything up? (no key needed)
    POST /v1/auth/login     do this email and password match? (for the gateway's sign-in)
    POST /v1/chat           one message, one JSON answer
    POST /v1/chat/stream    one message, the answer as server-sent events, step by step

Only the gateway calls this, with the shared X-Internal-Key. It says who the customer is (user_email);
this service never takes that from the customer. In the container it listens on 127.0.0.1 only: nothing
outside the container can reach it.

Run it:  uvicorn app.main:app --port 8081      (from backend/agent/, with ../.env filled in)
"""

import asyncio
import contextlib
import json
import logging
import os
import secrets
import sys
import time
from collections.abc import AsyncIterator

import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse
from google.genai import types
from pydantic import BaseModel, Field

from app import settings
from app.steps import StepTracker

logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout)
log = logging.getLogger("agent")
logging.getLogger("httpx").setLevel(logging.WARNING)  # not one line per agent-card check
APP_NAME = "shop"


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=200)
    password: str = Field(min_length=1, max_length=200)


class ChatRequest(BaseModel):
    user_email: str = Field(min_length=3, max_length=200)
    message: str = Field(min_length=1, max_length=5000)  # over MAX_MESSAGE_CHARS is refused by sanitize, on purpose
    session_id: str | None = None
    # One sign-in (the gateway's token id). Conversations and remembered preferences belong to it, so a class
    # sharing one login doesn't share one memory. Left out (tests, curl): they belong to the email.
    signin: str | None = Field(None, max_length=100)

    @property
    def owner(self) -> str:
        return f"{self.user_email}#{self.signin}" if self.signin else self.user_email


def _log(**fields):
    log.info(json.dumps(fields, default=str))


async def _wait_for(urls, seconds=30) -> bool:
    async with httpx.AsyncClient(timeout=2) as client:
        for _ in range(seconds * 4):
            try:
                codes = [(await client.get(u)).status_code for u in urls]
                if all(c == 200 for c in codes):
                    return True
            except httpx.HTTPError:
                pass
            await asyncio.sleep(0.25)
    return False


@contextlib.asynccontextmanager
async def services(app: FastAPI):
    """Start everything the orchestrator needs, in order. If a step fails, startup fails loudly."""
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService

    from app import shop_db
    from app.orchestrator import build_workflow, make_shop_tools
    from app.tracing import start_tracing

    from app import users

    missing = [n for n, v in [("OPENAI_API_KEY", os.environ.get("OPENAI_API_KEY")), ("INTERNAL_API_KEY", settings.INTERNAL_API_KEY),
                              ("DEMO_PASSWORD", settings.DEMO_PASSWORD)] if not v]
    if missing:
        raise RuntimeError(f"Set {', '.join(missing)} (see backend/.env.example).")

    # 1. The shop's database (the image ships one; this covers a fresh local checkout), and the class's login
    if not os.path.exists(shop_db.DB):
        shop_db.build()
    users.set_password(settings.DEMO_USER_EMAIL, settings.DEMO_PASSWORD)

    # 2. The two security agents, on ports only this machine can reach
    a2a_servers, a2a_tasks = [], []
    if settings.START_A2A:
        from app.security_agents import build_servers

        a2a_servers = build_servers(host=settings.A2A_HOST, judge_port=settings.JUDGE_PORT, mask_port=settings.MASKER_PORT)
        a2a_tasks = [asyncio.create_task(s._serve()) for s in a2a_servers]  # _serve: leave Ctrl-C to the main server
    if not await _wait_for([settings.JUDGE_CARD_URL, settings.MASKER_CARD_URL]):
        raise RuntimeError("The security agents' agent cards didn't answer within 30 s.")

    # 3. Tracing, before the agents run
    tracing = start_tracing()

    # 4. The orchestrator, and the MCP server started once so the first customer doesn't wait for it
    shop_tools = make_shop_tools()
    tools = [t.name for t in await shop_tools.get_tools()]
    runner = Runner(node=build_workflow(settings.SUPPORT_VARIANT, shop_tools), app_name=APP_NAME,
                    session_service=InMemorySessionService())
    app.state.runner = runner
    app.state.mcp_tools = tools
    _log(event="started", service="agent", login=settings.DEMO_USER_EMAIL, variant=settings.SUPPORT_VARIANT,
         model=settings.MODEL, mcp_tools=tools, tracing=tracing)
    try:
        yield
    finally:
        await shop_tools.close()
        for s in a2a_servers:
            s.should_exit = True
        await asyncio.gather(*a2a_tasks, return_exceptions=True)


def create_app(runner=None) -> FastAPI:
    """runner=None starts the real services. Tests pass a fake runner and start nothing."""

    @contextlib.asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.locks = {}  # session id -> lock: one message at a time per conversation
        # The queue: MAX_CONCURRENT_RUNS messages run at once, up to MAX_QUEUED_RUNS more wait their turn.
        app.state.slots = asyncio.Semaphore(max(settings.MAX_CONCURRENT_RUNS, 1))
        app.state.inflight = 0
        if runner is not None:
            app.state.runner, app.state.mcp_tools = runner, ["(test)"]
            yield
        else:
            async with services(app):
                yield

    app = FastAPI(title="Support desk AI backend", lifespan=lifespan, docs_url=None, redoc_url=None)

    def check_key(key: str | None):
        if not key or not secrets.compare_digest(key, settings.INTERNAL_API_KEY):
            raise HTTPException(401, "missing or wrong X-Internal-Key")

    @app.get("/health")
    async def health():
        a2a = {"security_judge": True, "data_masker": True} if runner is not None else {
            "security_judge": await _wait_for([settings.JUDGE_CARD_URL], seconds=1),
            "data_masker": await _wait_for([settings.MASKER_CARD_URL], seconds=1),
        }
        body = {"status": "ok" if all(a2a.values()) else "degraded", "variant": settings.SUPPORT_VARIANT,
                "model": settings.MODEL, "a2a": a2a, "mcp_tools": app.state.mcp_tools}
        return JSONResponse(body, status_code=200 if body["status"] == "ok" else 503)

    @app.post("/v1/auth/login")
    async def auth_login(req: LoginRequest, x_internal_key: str | None = Header(None)):
        check_key(x_internal_key)
        from app import users

        customer = await asyncio.to_thread(users.check_password, req.email, req.password)  # scrypt is slow on purpose
        if customer is None:
            raise HTTPException(401, "wrong email or password")
        return customer

    async def run_message(req: ChatRequest) -> AsyncIterator[tuple[str, dict]]:
        """One customer message through the orchestrator, as (event, data) pairs. Raises HTTPException before
        anything runs (unknown session, busy); after that, problems come out as an "error" event."""
        r = app.state.runner
        if req.session_id:
            session = await r.session_service.get_session(app_name=APP_NAME, user_id=req.owner,
                                                          session_id=req.session_id)
            if session is None:  # doesn't exist, or belongs to another customer: same answer either way
                raise HTTPException(404, "no such conversation")
        else:
            session = await r.session_service.create_session(app_name=APP_NAME, user_id=req.owner,
                                                             state={"user_email": req.user_email})
        if app.state.inflight >= settings.MAX_CONCURRENT_RUNS + settings.MAX_QUEUED_RUNS:
            raise HTTPException(503, "busy")  # the line itself is full: better to say so now than time out later
        app.state.inflight += 1

        async def events():
            start = time.monotonic()

            def clock() -> int:
                return int((time.monotonic() - start) * 1000)

            tracker = StepTracker(clock)
            outcome = "ok"
            try:
                yield "session", {"session_id": session.id}
                yield "step", {"node": "sanitize", "status": "running", "summary": "", "t_ms": 0}
                lock = app.state.locks.setdefault(session.id, asyncio.Lock())
                # waiting for a slot counts towards the timeout: the customer is waiting either way
                async with asyncio.timeout(settings.RUN_TIMEOUT_S), lock, app.state.slots:
                    message = types.Content(role="user", parts=[types.Part(text=req.message)])
                    async for event in r.run_async(user_id=req.owner, session_id=session.id, new_message=message):
                        for item in tracker.feed(event):
                            yield item
                final = await r.session_service.get_session(app_name=APP_NAME, user_id=req.owner,
                                                            session_id=session.id)
                blocked_by = final.state.get("blocked_by") if final else None
                outcome = f"blocked:{blocked_by}" if blocked_by else "answered"
                yield "answer", {"text": tracker.answer or "Sorry, something went wrong. Please try again.",
                                 "blocked": bool(blocked_by), "blocked_by": blocked_by}
                yield "done", {"latency_ms": clock()}
            except TimeoutError:
                outcome = "timeout"
                yield "error", {"code": "timeout", "message": "That took too long. Please try again."}
            except Exception as e:  # a model or network error: tell the customer plainly, log the detail
                outcome = f"error:{type(e).__name__}"
                log.exception("run failed")
                yield "error", {"code": "failed", "message": "Something went wrong on our side. Please try again."}
            finally:
                app.state.inflight -= 1
                _log(event="chat", user=req.user_email, session=session.id, outcome=outcome, latency_ms=clock(),
                     tools=tracker.tool_count)

        return events()

    @app.post("/v1/chat")
    async def chat(req: ChatRequest, x_internal_key: str | None = Header(None)):
        check_key(x_internal_key)
        result = {"session_id": None, "answer": None, "blocked": False, "blocked_by": None, "steps": [], "tools": [],
                  "latency_ms": None}
        async for name, data in await run_message(req):
            if name == "session":
                result["session_id"] = data["session_id"]
            elif name == "step":
                result["steps"].append(data)
            elif name == "tool":
                result["tools"].append(data)
            elif name == "answer":
                result.update(answer=data["text"], blocked=data["blocked"], blocked_by=data["blocked_by"])
            elif name == "done":
                result["latency_ms"] = data["latency_ms"]
            elif name == "error":
                code = 504 if data["code"] == "timeout" else 500
                return JSONResponse({"error": data["code"], "message": data["message"], **result}, status_code=code)
        return result

    @app.post("/v1/chat/stream")
    async def chat_stream(req: ChatRequest, request: Request, x_internal_key: str | None = Header(None)):
        check_key(x_internal_key)
        events = await run_message(req)

        async def sse():
            async for name, data in events:
                yield f"event: {name}\ndata: {json.dumps(data)}\n\n"

        return StreamingResponse(sse(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException):
        return JSONResponse({"error": exc.detail}, status_code=exc.status_code)

    return app


app = create_app()
