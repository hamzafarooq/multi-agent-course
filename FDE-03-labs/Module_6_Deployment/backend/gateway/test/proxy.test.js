import assert from "node:assert/strict";
import { test } from "node:test";
import { fakeAi, start, testConfig } from "./helpers.js";

test("the answer streams through unchanged", async () => {
  const t = await start();
  try {
    const r = await t.post("/api/chat", { message: "What is the status of order 3?" }, { Authorization: `Bearer ${await t.login()}` });
    assert.equal(r.status, 200);
    assert.match(r.headers.get("content-type"), /text\/event-stream/);
    const body = await r.text();
    assert.match(body, /event: session/);
    assert.match(body, /Order 3 is shipped\./);
    assert.match(body, /event: done/);
  } finally {
    await t.close();
  }
});

for (const [aiStatus, aiBody, status, error] of [
  [503, { error: "busy" }, 503, "busy"],
  [404, { error: "no such conversation" }, 404, "no_conversation"],
  [504, {}, 504, "timeout"],
  [401, { error: "missing or wrong X-Internal-Key" }, 502, "upstream"], // our misconfiguration, not the customer's fault
  [500, {}, 502, "upstream"],
]) {
  test(`AI backend ${aiStatus} becomes ${status} ${error}`, async () => {
    const t = await start(testConfig(), fakeAi(() => ({ status: aiStatus, json: aiBody })));
    try {
      const r = await t.post("/api/chat", { message: "hi" }, { Authorization: `Bearer ${await t.login()}` });
      assert.equal(r.status, status);
      assert.equal((await r.json()).error, error);
    } finally {
      await t.close();
    }
  });
}

test("an empty message is refused before it costs anything", async () => {
  const t = await start();
  try {
    const r = await t.post("/api/chat", { message: "  " }, { Authorization: `Bearer ${await t.login()}` });
    assert.equal(r.status, 400);
    assert.equal(t.ai.calls.filter((c) => c.url.includes("/v1/chat")).length, 0);
  } finally {
    await t.close();
  }
});

test("CORS allows our frontend and no other site", async () => {
  const t = await start();
  try {
    const preflight = (origin) => fetch(`${t.base}/api/chat`, {
      method: "OPTIONS",
      headers: { Origin: origin, "Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "authorization,content-type" },
    });
    const ours = await preflight("http://localhost:3000");
    assert.equal(ours.headers.get("access-control-allow-origin"), "http://localhost:3000");
    const theirs = await preflight("https://evil.example");
    assert.equal(theirs.headers.get("access-control-allow-origin"), null);
  } finally {
    await t.close();
  }
});

test("health reports the agent service", async () => {
  const t = await start();
  try {
    assert.deepEqual(await (await fetch(`${t.base}/health`)).json(), { status: "ok", agent: "ok" });
  } finally {
    await t.close();
  }
});

test("health is 503 while the agent service is down, so the container counts as not ready", async () => {
  const t = await start(undefined, { fetchImpl: async () => { throw new Error("connection refused"); }, calls: [] });
  try {
    const r = await fetch(`${t.base}/health`);
    assert.equal(r.status, 503);
    assert.deepEqual(await r.json(), { status: "starting", agent: "down" });
  } finally {
    await t.close();
  }
});

test("each sign-in reaches the agent as its own, so a shared login doesn't share one memory", async () => {
  const t = await start();
  try {
    for (const token of [await t.login(), await t.login()]) {
      await t.post("/api/chat/once", { message: "Where is my keyboard?" }, { Authorization: `Bearer ${token}` });
    }
    const sent = t.ai.calls.filter((c) => c.url.endsWith("/v1/chat")).map((c) => c.body);
    assert.equal(sent.length, 2);
    assert.ok(sent.every((b) => b.user_email === "alice.jones@example.com" && b.signin));
    assert.notEqual(sent[0].signin, sent[1].signin);
  } finally {
    await t.close();
  }
});
