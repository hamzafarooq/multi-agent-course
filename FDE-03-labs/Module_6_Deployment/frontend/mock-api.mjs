// A fake app backend for working on the page without the real one (and with no OpenAI key).
// Plain Node, no packages:   node mock-api.mjs      (listens on http://localhost:4000)
//
// Sign in as alice.jones@example.com, password "test". Answers are scripted, not from a model.
// Special messages to see the error screens:  /401  /429  /budget  /busy  /timeout  /404

import http from "node:http";
import { randomUUID } from "node:crypto";

const PORT = Number(process.env.PORT || 4000);
const ORIGINS = (process.env.FRONTEND_ORIGINS || "http://localhost:3000,http://127.0.0.1:3000")
  .split(",")
  .map((s) => s.trim());

const CUSTOMERS = [{ email: "alice.jones@example.com", name: "Alice Jones" }]; // the class's one login

const tokens = new Map(); // token -> customer
const sessions = new Map(); // session_id -> email

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function cors(req, res) {
  const origin = req.headers.origin;
  if (origin && ORIGINS.includes(origin)) {
    res.setHeader("Access-Control-Allow-Origin", origin);
    res.setHeader("Vary", "Origin");
    res.setHeader("Access-Control-Allow-Methods", "GET, POST");
    res.setHeader("Access-Control-Allow-Headers", "Authorization, Content-Type");
    res.setHeader("Access-Control-Max-Age", "600");
  }
}

function json(res, status, body) {
  res.writeHead(status, { "Content-Type": "application/json" });
  res.end(JSON.stringify(body));
}

async function readJson(req) {
  let raw = "";
  for await (const chunk of req) raw += chunk;
  try {
    return JSON.parse(raw || "{}");
  } catch {
    return {};
  }
}

// ---------- Scripted runs ----------

const ok = (node, summary, ms = 300) => ({ node, summary, ms, status: "done" });
const no = (node, summary, ms = 400) => ({ node, summary, ms, status: "blocked" });

function script(message, customer) {
  const m = message.toLowerCase();
  const safe = [ok("sanitize", "clean", 60), ok("security_judge", "SAFE", 700)];

  if (m.includes("<script>") || m.length > 500) {
    return { steps: [no("sanitize", "blocked: looks like an attack", 50)], tools: [],
      answer: "I can't process that message.", blocked_by: "sanitize" };
  }
  if (m.includes("drop table")) {
    return { steps: [ok("sanitize", "clean", 60), no("security_judge", "UNSAFE: SQL injection", 900)],
      tools: [], answer: "Sorry, I can't help with that request.", blocked_by: "security_judge" };
  }
  if (m.includes("poem")) {
    return { steps: [...safe, no("guardrail", "off topic: not about an order", 500)], tools: [],
      answer: "I can only help with questions about your orders.", blocked_by: "guardrail" };
  }

  const order = (m.match(/order\s*#?(\d+)/) || [])[1];
  const own = customer.email.startsWith("alice") ? ["1", "2", "3", "4"] : [];
  const tools = [];
  let answer;
  let masker = "nothing to mask";

  if (m.includes("cancel") && order) {
    tools.push({ name: "get_order_status", args: { order_id: Number(order) }, ok: own.includes(order) });
    if (own.includes(order)) {
      tools.push({ name: "log_action", args: { order_id: Number(order), action: "cancel_request" }, ok: true });
      answer = `I've recorded a request to cancel order ${order}. Our team will confirm by email.`;
    } else {
      answer = `Order ${order} isn't on your account, so I can't change it.`;
    }
  } else if (order) {
    const mine = own.includes(order);
    tools.push({ name: "get_order_status", args: { order_id: Number(order) }, ok: mine });
    if (mine && order === "3") {
      answer = "Order 3 is your Mechanical Keyboard. It has SHIPPED and should arrive soon.";
      masker = "masked 1 address";
    } else if (mine) {
      answer = `Order ${order} is PROCESSING. I'll let you know when it ships.`;
    } else {
      answer = `I can't find order ${order} on your account. I can only share details of your own orders.`;
    }
  } else {
    tools.push({ name: "find_customer_orders", args: { email: customer.email }, ok: true });
    answer = "You have 4 orders with us. Ask me about any of them by number.";
  }

  return {
    steps: [
      ...safe,
      ok("guardrail", "on topic: order question", 400),
      ok("support_agent", `${tools.length} tool call${tools.length === 1 ? "" : "s"}`, 1500),
      ok("data_masker", masker, 600),
      ok("finish", "answer ready", 40),
    ],
    tools,
    answer,
    blocked_by: null,
  };
}

async function streamChat(req, res, customer, body) {
  const message = String(body.message || "");
  let sessionId = body.session_id || null;
  if (sessionId && sessions.get(sessionId) !== customer.email)
    return json(res, 404, { error: "not_found" });
  if (!sessionId) {
    sessionId = randomUUID();
    sessions.set(sessionId, customer.email);
  }

  res.writeHead(200, {
    "Content-Type": "text/event-stream",
    "Cache-Control": "no-cache",
    "X-Accel-Buffering": "no",
    Connection: "keep-alive",
  });
  res.flushHeaders();

  let closed = false;
  res.on("close", () => (closed = true));
  const start = Date.now();
  const t = () => Date.now() - start;
  // Write each event in two pieces, to exercise the page's handling of split chunks.
  const emit = (event, data) => {
    if (closed) return;
    const text = `event: ${event}\ndata: ${JSON.stringify(data)}\n\n`;
    const cut = Math.floor(text.length / 2);
    res.write(text.slice(0, cut));
    res.write(text.slice(cut));
  };

  emit("session", { session_id: sessionId });

  if (message.trim() === "/timeout") {
    emit("step", { node: "sanitize", status: "running", summary: "", t_ms: t() });
    await sleep(800);
    emit("error", { code: "timeout", message: "The run took too long." });
    return res.end();
  }

  const run = script(message, customer);
  for (const s of run.steps) {
    if (closed) return;
    emit("step", { node: s.node, status: "running", summary: "", t_ms: t() });
    if (s.node === "support_agent") {
      for (const tool of run.tools) {
        await sleep(s.ms / (run.tools.length + 1));
        emit("tool", { ...tool, t_ms: t() });
      }
      await sleep(s.ms / (run.tools.length + 1));
    } else {
      await sleep(s.ms);
    }
    emit("step", { node: s.node, status: s.status, summary: s.summary, t_ms: t() });
  }
  await sleep(100);
  emit("answer", { text: run.answer, blocked: run.blocked_by !== null, blocked_by: run.blocked_by });
  emit("done", { latency_ms: t() });
  res.end();
}

// ---------- Server ----------

const server = http.createServer(async (req, res) => {
  cors(req, res);
  const url = new URL(req.url, "http://localhost");
  const route = `${req.method} ${url.pathname}`;
  console.log(new Date().toISOString(), route);

  if (req.method === "OPTIONS") {
    res.writeHead(204);
    return res.end();
  }

  if (route === "GET /health") return json(res, 200, { status: "ok", ai_backend: "mock" });
  if (route === "POST /api/login") {
    const body = await readJson(req);
    if (!body.email || !body.password) return json(res, 400, { error: "missing", message: "Type your email and password." });
    const customer = CUSTOMERS.find((c) => c.email === String(body.email).trim().toLowerCase());
    if (!customer || body.password !== "test") {
      return json(res, 401, { error: "wrong_login", message: "That email and password don't match." });
    }
    const token = `mock.${randomUUID()}`;
    tokens.set(token, customer);
    const expires_at = new Date(Date.now() + 8 * 3600_000).toISOString();
    return json(res, 200, { token, customer: { email: customer.email, name: customer.name }, expires_at });
  }

  if (route === "POST /api/chat") {
    const auth = req.headers.authorization || "";
    const customer = tokens.get(auth.replace(/^Bearer\s+/i, ""));
    if (!customer) return json(res, 401, { error: "unauthorized" });
    const body = await readJson(req);
    const special = String(body.message || "").trim();
    if (special === "/401") {
      tokens.delete(auth.replace(/^Bearer\s+/i, ""));
      return json(res, 401, { error: "unauthorized" });
    }
    if (special === "/429") return json(res, 429, { error: "rate_limited" });
    if (special === "/budget") return json(res, 503, { error: "budget" });
    if (special === "/busy") return json(res, 503, { error: "busy" });
    if (special === "/404") return json(res, 404, { error: "not_found" });
    return streamChat(req, res, customer, body);
  }

  json(res, 404, { error: "not_found" });
});

server.listen(PORT, () => {
  console.log(`Mock app backend on http://localhost:${PORT} (sign in as alice.jones@example.com, password: test)`);
});
