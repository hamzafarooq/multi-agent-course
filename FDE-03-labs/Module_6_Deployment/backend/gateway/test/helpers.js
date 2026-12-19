// Starts the gateway on a free port with a fake agent service, so tests need no network and no model.
import { createApp } from "../src/server.js";

export const PASSWORD = "class-password";
// The fake agent's user table: two people who can sign in.
const USERS = { "alice.jones@example.com": "Alice Jones", "bob.smith@techmail.com": "Bob Smith" };

export function testConfig(overrides = {}) {
  return {
    port: 0,
    aiBackendUrl: "http://ai.test",
    internalApiKey: "internal-key",
    sessionSecret: "a-long-session-secret-for-tests-only-0123456789",
    frontendOrigins: ["http://localhost:3000"],
    tokenTtlMin: 60,
    perUserLimit: 20,
    perIpLimit: 300,
    loginLimit: 10,
    dailyMessageCap: 1500,
    ...overrides,
  };
}

const SSE = 'event: session\ndata: {"session_id": "s1"}\n\nevent: answer\ndata: {"text": "Order 3 is shipped.", "blocked": false, "blocked_by": null}\n\nevent: done\ndata: {"latency_ms": 5}\n\n';

/** A fake AI backend. It records every call; `reply` decides what it answers. */
export function fakeAi(reply = () => ({ status: 200 })) {
  const calls = [];
  async function fetchImpl(url, options = {}) {
    const call = { url, headers: options.headers, body: options.body ? JSON.parse(options.body) : null };
    calls.push(call);
    if (url.endsWith("/health")) return new Response("{}", { status: 200 });
    if (url.endsWith("/v1/auth/login")) {
      const { email, password } = call.body;
      const ok = USERS[email] && password === PASSWORD;
      return ok ? Response.json({ email, name: USERS[email] }) : new Response("{}", { status: 401 });
    }
    const { status, json } = reply(call);
    if (status !== 200) return new Response(JSON.stringify(json ?? {}), { status });
    if (url.endsWith("/v1/chat/stream")) {
      return new Response(SSE, { status: 200, headers: { "Content-Type": "text/event-stream" } });
    }
    return new Response(JSON.stringify({ answer: "Order 3 is shipped.", session_id: "s1" }), { status: 200 });
  }
  return { fetchImpl, calls };
}

export async function start(config = testConfig(), ai = fakeAi()) {
  const app = createApp(config, { fetchImpl: ai.fetchImpl, log: () => {} });
  const server = await new Promise((resolve) => {
    const s = app.listen(0, "127.0.0.1", () => resolve(s));
  });
  const base = `http://127.0.0.1:${server.address().port}`;
  const post = (path, body, headers = {}) =>
    fetch(base + path, { method: "POST", headers: { "Content-Type": "application/json", ...headers }, body: JSON.stringify(body) });
  const login = async (email = "alice.jones@example.com") =>
    (await (await post("/api/login", { email, password: PASSWORD })).json()).token;
  return { base, post, login, ai, close: () => new Promise((r) => server.close(r)) };
}
