import assert from "node:assert/strict";
import { after, before, test } from "node:test";
import { SignJWT } from "jose";
import { PASSWORD, start } from "./helpers.js";

let t;
before(async () => (t = await start()));
after(() => t.close());

test("a wrong password is refused", async () => {
  const r = await t.post("/api/login", { email: "alice.jones@example.com", password: "guess" });
  assert.equal(r.status, 401);
  assert.equal((await r.json()).error, "wrong_login");
});

test("an unknown email gets the same answer as a wrong password", async () => {
  const r = await t.post("/api/login", { email: "mallory@evil.example", password: PASSWORD });
  assert.equal(r.status, 401);
  assert.equal((await r.json()).error, "wrong_login");
});

test("a missing email or password is a bad request", async () => {
  assert.equal((await t.post("/api/login", { email: "alice.jones@example.com" })).status, 400);
  assert.equal((await t.post("/api/login", { password: PASSWORD })).status, 400);
});

test("the right email and password give a token", async () => {
  const r = await t.post("/api/login", { email: " Alice.Jones@example.com ", password: PASSWORD });
  const body = await r.json();
  assert.equal(r.status, 200);
  assert.deepEqual(body.customer, { email: "alice.jones@example.com", name: "Alice Jones" });
  assert.ok(body.token.split(".").length === 3);
  const sent = t.ai.calls.at(-1);
  assert.equal(sent.headers["X-Internal-Key"], "internal-key");
});

test("if the agent service is down, sign-in says so (not 'wrong password')", async () => {
  const down = await start(undefined, { fetchImpl: async () => { throw new Error("connection refused"); }, calls: [] });
  try {
    assert.equal((await down.post("/api/login", { email: "alice.jones@example.com", password: PASSWORD })).status, 502);
  } finally {
    await down.close();
  }
});

test("chat without a token is refused", async () => {
  assert.equal((await t.post("/api/chat/once", { message: "hi" })).status, 401);
});

test("a tampered or foreign token is refused", async () => {
  const token = await t.login();
  const tampered = token.slice(0, -3) + (token.endsWith("AAA") ? "BBB" : "AAA");
  assert.equal((await t.post("/api/chat/once", { message: "hi" }, { Authorization: `Bearer ${tampered}` })).status, 401);
  const forged = await new SignJWT({}).setProtectedHeader({ alg: "HS256" }).setSubject("bob.smith@techmail.com")
    .setExpirationTime("1h").sign(new TextEncoder().encode("not-our-secret-not-our-secret-123"));
  assert.equal((await t.post("/api/chat/once", { message: "hi" }, { Authorization: `Bearer ${forged}` })).status, 401);
});

test("an expired token is refused", async () => {
  const short = await start({ ...(await import("./helpers.js")).testConfig(), tokenTtlMin: -1 });
  try {
    const token = await short.login();
    assert.equal((await short.post("/api/chat/once", { message: "hi" }, { Authorization: `Bearer ${token}` })).status, 401);
  } finally {
    await short.close();
  }
});

test("the customer comes from the token, never from the request body", async () => {
  const token = await t.login("alice.jones@example.com");
  const r = await t.post("/api/chat/once", { message: "Where is order 5?", user_email: "bob.smith@techmail.com" },
    { Authorization: `Bearer ${token}` });
  assert.equal(r.status, 200);
  const sent = t.ai.calls.at(-1);
  assert.equal(sent.body.user_email, "alice.jones@example.com");
  assert.equal(sent.headers["X-Internal-Key"], "internal-key");
});
