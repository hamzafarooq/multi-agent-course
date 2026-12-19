// Passing the question to the agent service (the AI backend), and its answer back to the browser as it arrives.
//
// The AI backend sends the answer as server-sent events: one event per step of the Workflow, then the answer.
// We pass those bytes straight through, so the page can light up each step while the agents work.

const SSE_HEADERS = {
  "Content-Type": "text/event-stream; charset=utf-8",
  "Cache-Control": "no-cache",
  "X-Accel-Buffering": "no",
  Connection: "keep-alive",
};

/** What the browser sees when the AI backend says no. Our own mistakes are never shown as the customer's. */
function upstreamError(status, body) {
  if (status === 503 && body?.error === "busy") {
    return [503, { error: "busy", message: "Lots of people are asking at once. Try again in a moment." }];
  }
  if (status === 404) {
    return [404, { error: "no_conversation", message: "That conversation has ended. Start a new one." }];
  }
  if (status === 504) return [504, { error: "timeout", message: "That took too long. Please try again." }];
  return [502, { error: "upstream", message: "The support desk isn't answering right now. Try again soon." }];
}

export function makeProxy(config, fetchImpl = fetch) {
  async function callAi(path, req, signal) {
    const { message, session_id } = req.body ?? {};
    return fetchImpl(`${config.aiBackendUrl}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Internal-Key": config.internalApiKey },
      // user_email and signin come from the signed token, never from the request body.
      // signin keeps each sign-in's conversations and memory apart when a class shares one login.
      body: JSON.stringify({ user_email: req.customer.email, signin: req.customer.signin, message, session_id: session_id || null }),
      signal,
    });
  }

  function checkMessage(req, res) {
    const message = req.body?.message;
    if (typeof message !== "string" || !message.trim()) {
      res.status(400).json({ error: "empty", message: "Type a question first." });
      return false;
    }
    if (message.length > 2000) {
      res.status(400).json({ error: "too_long", message: "That message is too long." });
      return false;
    }
    return true;
  }

  async function stream(req, res) {
    if (!checkMessage(req, res)) return;
    const controller = new AbortController();
    res.on("close", () => controller.abort()); // the browser went away: stop the agents working for nobody
    let upstream;
    try {
      upstream = await callAi("/v1/chat/stream", req, controller.signal);
    } catch {
      if (!res.headersSent) res.status(502).json(upstreamError(502)[1]);
      return;
    }
    if (!upstream.ok) {
      const body = await upstream.json().catch(() => ({}));
      const [status, error] = upstreamError(upstream.status, body);
      return res.status(status).json(error);
    }
    res.writeHead(200, SSE_HEADERS);
    res.flushHeaders();
    try {
      for await (const chunk of upstream.body) res.write(chunk);
    } catch {
      if (!controller.signal.aborted) {
        res.write(`event: error\ndata: ${JSON.stringify({ code: "upstream", message: "The answer was cut off. Please try again." })}\n\n`);
      }
    }
    res.end();
  }

  async function once(req, res) {
    if (!checkMessage(req, res)) return;
    try {
      const upstream = await callAi("/v1/chat", req);
      const body = await upstream.json().catch(() => ({}));
      if (!upstream.ok) {
        const [status, error] = upstreamError(upstream.status, body);
        return res.status(status).json(error);
      }
      res.json(body);
    } catch {
      res.status(502).json(upstreamError(502)[1]);
    }
  }

  /** Ask the agent service whether this email and password match. {email, name}, or null if they don't. */
  async function checkLogin(email, password) {
    const r = await fetchImpl(`${config.aiBackendUrl}/v1/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Internal-Key": config.internalApiKey },
      body: JSON.stringify({ email, password }),
      signal: AbortSignal.timeout(5000),
    });
    if (r.status === 401) return null;
    if (!r.ok) throw new Error(`agent said ${r.status}`);
    return r.json();
  }

  async function aiHealth() {
    try {
      const r = await fetchImpl(`${config.aiBackendUrl}/health`, { signal: AbortSignal.timeout(2000) });
      return r.ok ? "ok" : "down";
    } catch {
      return "down";
    }
  }

  return { stream, once, checkLogin, aiHealth };
}
