import assert from "node:assert/strict";
import { test } from "node:test";
import { PASSWORD, start, testConfig } from "./helpers.js";

async function ask(t, token) {
  return t.post("/api/chat/once", { message: "hi" }, { Authorization: `Bearer ${token}` });
}

test("each sign-in gets 20 messages per 10 minutes, even when everyone is the same customer", async () => {
  const t = await start();
  try {
    const token = await t.login();
    for (let i = 0; i < 20; i++) assert.equal((await ask(t, token)).status, 200);
    const r = await ask(t, token);
    assert.equal(r.status, 429);
    assert.equal((await r.json()).error, "rate_limited");
    // a classmate signed in as the same customer is not affected
    assert.equal((await ask(t, await t.login())).status, 200);
  } finally {
    await t.close();
  }
});

test("the daily budget stops everyone once it is used up", async () => {
  const t = await start(testConfig({ dailyMessageCap: 2 }));
  try {
    const token = await t.login();
    assert.equal((await ask(t, token)).status, 200);
    assert.equal((await ask(t, token)).status, 200);
    const r = await ask(t, await t.login("bob.smith@techmail.com"));
    assert.equal(r.status, 503);
    assert.equal((await r.json()).error, "budget");
  } finally {
    await t.close();
  }
});

test("guessing the password is slowed down", async () => {
  const t = await start(testConfig({ loginLimit: 3 }));
  try {
    for (let i = 0; i < 3; i++) {
      assert.equal((await t.post("/api/login", { email: "alice.jones@example.com", password: "guess" })).status, 401);
    }
    const r = await t.post("/api/login", { email: "alice.jones@example.com", password: PASSWORD });
    assert.equal(r.status, 429);
  } finally {
    await t.close();
  }
});

test("a whole class can sign in from one address", async () => {
  const t = await start(testConfig({ loginLimit: 3 }));
  try {
    for (let i = 0; i < 40; i++) {
      const r = await t.post("/api/login", { email: "alice.jones@example.com", password: PASSWORD });
      assert.equal(r.status, 200);
    }
  } finally {
    await t.close();
  }
});
