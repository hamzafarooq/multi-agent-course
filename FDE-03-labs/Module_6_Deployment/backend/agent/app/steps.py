"""Turns ADK events into the steps a browser may see.

The browser gets which step is running, which step said no, which tools were called and with what arguments.
It never gets a tool's result: get_order_status can return another customer's order, and the stream goes to
whoever is signed in. That rule is tested in tests/test_api.py.

Every ADK event names its node in node_info.path, e.g. "support_orchestrator@1/guardrail@1", and lists the
nodes it finishes in node_info.output_for. after_judge and after_guardrail are plain Python that turn a
verdict into a route, so their event says whether the step before them passed or blocked.
"""

PUBLIC_STEPS = ["sanitize", "security_judge", "guardrail", "support_agent", "data_masker", "finish"]


def node_name(event) -> str:
    path = getattr(getattr(event, "node_info", None), "path", None) or ""
    return path.rsplit("/", 1)[-1].split("@", 1)[0]


def finishes(event) -> bool:
    """True if this event is the output of its own node (the node is done)."""
    info = getattr(event, "node_info", None)
    return bool(info and info.output_for and info.path in info.output_for)


def _text(event) -> str:
    parts = (event.content and event.content.parts) or []
    return "".join(p.text for p in parts if p.text and not p.thought).strip()


def _state(event) -> dict:
    return dict(event.actions.state_delta) if event.actions and event.actions.state_delta else {}


def _parts(event):
    return (event.content and event.content.parts) or []


class StepTracker:
    """Feed it every ADK event of one message, in order; it returns the events to send, as (name, data) pairs."""

    def __init__(self, clock):
        self.clock = clock  # returns milliseconds since the message arrived
        self.verdicts = {}  # the Judge's and the Guardrail's words, kept until the route is known
        self.calls = {}  # tool call id -> (name, args)
        self.tool_count = 0
        self.answer = None

    def _step(self, node, status, summary=""):
        return ("step", {"node": node, "status": status, "summary": summary, "t_ms": self.clock()})

    def _running(self, node):
        return self._step(node, "running")

    def feed(self, event) -> list[tuple[str, dict]]:
        out = []
        node = node_name(event)
        state = _state(event)

        if node == "sanitize" and finishes(event):
            if state.get("blocked_by") == "sanitize":
                out.append(self._step("sanitize", "blocked", "message too long"))
            else:
                out += [self._step("sanitize", "done", "ok"), self._running("security_judge")]

        elif node == "security_judge" and finishes(event):
            self.verdicts["security_judge"] = _text(event)[:40]

        elif node == "after_judge":
            verdict = self.verdicts.get("security_judge", "")
            if state.get("blocked_by") == "security_judge":
                out.append(self._step("security_judge", "blocked", verdict or "BLOCKED"))
            elif finishes(event):
                out += [self._step("security_judge", "done", verdict or "SAFE"), self._running("guardrail")]

        elif node == "guardrail" and finishes(event):
            if isinstance(event.output, dict):
                decision = str(event.output.get("decision", "")).lower()
                reasoning = str(event.output.get("reasoning", ""))
                self.verdicts["guardrail"] = f"{decision}: {reasoning}"[:160]

        elif node == "after_guardrail":
            verdict = self.verdicts.get("guardrail", "")
            if state.get("blocked_by") == "guardrail":
                out.append(self._step("guardrail", "blocked", verdict or "unsafe"))
            elif finishes(event):
                out += [self._step("guardrail", "done", verdict or "safe"), self._running("support_agent")]

        elif node == "support_agent":
            for part in _parts(event):
                if part.function_call:
                    call = part.function_call
                    self.calls[call.id or call.name] = (call.name, dict(call.args or {}))
                elif part.function_response:
                    resp = part.function_response
                    name, args = self.calls.pop(resp.id or resp.name, (resp.name, {}))
                    result = resp.response if isinstance(resp.response, dict) else {}
                    ok = not (result.get("isError") or "error" in result)
                    self.tool_count += 1
                    out.append(("tool", {"name": name, "args": args, "ok": ok, "t_ms": self.clock()}))
            if finishes(event):
                n = self.tool_count
                summary = f"{n} tool call{'s' if n != 1 else ''}" if n else "answered without tools"
                out += [self._step("support_agent", "done", summary), self._running("data_masker")]

        elif node == "data_masker":
            for part in _parts(event):
                resp = part.function_response
                if resp and resp.name == "mask_pii" and isinstance(resp.response, dict):
                    masked = resp.response.get("masked") or []  # the kinds of data masked, never the text
                    self.verdicts["data_masker"] = ("masked: " + ", ".join(sorted(set(masked)))) if masked else "nothing to mask"
            if finishes(event):
                out += [self._step("data_masker", "done", self.verdicts.get("data_masker", "checked")), self._running("finish")]

        elif node in ("finish", "refuse") and finishes(event):
            if node == "finish":
                out.append(self._step("finish", "done", "answer sent"))
            self.answer = event.output if isinstance(event.output, str) else _text(event)

        return out
