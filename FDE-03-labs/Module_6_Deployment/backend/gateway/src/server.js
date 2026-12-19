// The gateway (the app backend): who is asking, are they allowed, then pass the question to the agent service.
// It is the only part of the backend the browser can reach. The agent service listens on 127.0.0.1 inside
// the same container (see ../start.sh).
//
//   GET  /health          is this up, and is the agent service up?
//   POST /api/login       email + password -> a signed token
//   POST /api/chat        (token) a question -> the answer, streamed step by step
//   POST /api/chat/once   (token) a question -> the whole answer as JSON, for scripts and curl
//
// Run it:  npm run dev   (reads .env)      Test it:  npm test
import { randomUUID } from "node:crypto";
import { pathToFileURL } from "node:url";
import cors from "cors";
import express from "express";
import { makeAuth } from "./auth.js";
import { clientIp, makeLimits } from "./limits.js";
import { makeProxy } from "./proxy.js";

export function loadConfig(env = process.env) {
  const need = (name) => {
    if (!env[name]) throw new Error(`Set ${name} (see .env.example).`);
    return env[name];
  };
  const num = (name, fallback) => Number(env[name] ?? fallback);
  return {
    port: num("PORT", 8080),
    aiBackendUrl: (env.AI_BACKEND_URL || "http://127.0.0.1:8081").replace(/\/$/, ""),
    internalApiKey: need("INTERNAL_API_KEY"),
    sessionSecret: need("SESSION_SECRET"),
    frontendOrigins: (env.FRONTEND_ORIGINS || "http://localhost:3000").split(",").map((s) => s.trim()).filter(Boolean),
    tokenTtlMin: num("TOKEN_TTL_MIN", 480),
    perUserLimit: num("PER_USER_LIMIT", 20),
    perIpLimit: num("PER_IP_LIMIT", 600), // a class of 30 shares one Wi-Fi address
    loginLimit: num("LOGIN_LIMIT", 30), // wrong passwords per address per 15 minutes
    dailyMessageCap: num("DAILY_MESSAGE_CAP", 1500),
  };
}

export function createApp(config, { fetchImpl = fetch, log = (line) => console.log(JSON.stringify(line)) } = {}) {
  const app = express();
  const proxy = makeProxy(config, fetchImpl);
  const auth = makeAuth(config, proxy.checkLogin);
  const limits = makeLimits(config);

  app.disable("x-powered-by");
  app.set("trust proxy", 1); // one proxy in front of us (Fly's), so req.ip and https are read correctly

  // One log line per request: who, what, how long. Never the message, never the token.
  app.use((req, res, next) => {
    const start = Date.now();
    req.id = randomUUID();
    res.on("finish", () =>
      log({ request_id: req.id, method: req.method, path: req.path, status: res.statusCode,
            customer: req.customer?.email, ip: clientIp(req), latency_ms: Date.now() - start }));
    next();
  });

  app.use(cors({
    origin: (origin, done) => done(null, !origin || config.frontendOrigins.includes(origin)),
    methods: ["GET", "POST"],
    allowedHeaders: ["Authorization", "Content-Type"],
    maxAge: 600,
  }));
  app.use(express.json({ limit: "16kb" }));

  app.get("/health", async (req, res) => {
    const agent = await proxy.aiHealth();
    // 503 until the agent service is up too: Docker's and Fly's health checks then cover both programs
    res.status(agent === "ok" ? 200 : 503).json({ status: agent === "ok" ? "ok" : "starting", agent });
  });

  app.post("/api/login", limits.login, auth.login);

  const asking = [limits.perIp, auth.requireCustomer, limits.perCustomer, limits.dailyBudget];
  app.post("/api/chat", ...asking, proxy.stream);
  app.post("/api/chat/once", ...asking, proxy.once);

  app.use((req, res) => res.status(404).json({ error: "not_found" }));
  app.use((err, req, res, next) => {
    if (err.type === "entity.parse.failed") return res.status(400).json({ error: "bad_json" });
    console.error(err);
    res.status(500).json({ error: "server", message: "Something went wrong on our side." });
  });
  return app;
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const config = loadConfig();
  createApp(config).listen(config.port, "0.0.0.0", () => {
    console.log(JSON.stringify({ event: "started", service: "gateway", port: config.port, agent: config.aiBackendUrl,
                                 frontend_origins: config.frontendOrigins }));
  });
}
