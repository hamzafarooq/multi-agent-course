// How much anyone can ask. Every message costs about five model calls on our OpenAI key, and the URL is public.
import { rateLimit, ipKeyGenerator } from "express-rate-limit";

/** On Fly, the visitor's address is in Fly-Client-IP; locally it's the connection's address. */
export const clientIp = (req) => req.get("fly-client-ip") || req.ip || "unknown";

const tooMany = (message) => (req, res) => res.status(429).json({ error: "rate_limited", message });

export function makeLimits(config) {
  const perIp = rateLimit({
    windowMs: 10 * 60_000,
    limit: config.perIpLimit, // high on purpose: a whole class shares one Wi-Fi address
    keyGenerator: (req) => ipKeyGenerator(clientIp(req)),
    standardHeaders: "draft-8",
    legacyHeaders: false,
    handler: tooMany("Too many messages from this network. Try again in a few minutes."),
  });

  // Per sign-in, not per customer: the whole class signs in as one customer, and each person must still get
  // their own allowance. Signing in again gives a fresh one, so the per-address limit and the daily budget
  // are what really cap the spending.
  const perCustomer = rateLimit({
    windowMs: 10 * 60_000,
    limit: config.perUserLimit,
    keyGenerator: (req) => req.customer.signin,
    standardHeaders: "draft-8",
    legacyHeaders: false,
    handler: tooMany("Slow down: try again in a minute."),
  });

  // Only wrong passwords count: a class signing in from one Wi-Fi address must not lock itself out.
  const login = rateLimit({
    windowMs: 15 * 60_000,
    limit: config.loginLimit,
    skipSuccessfulRequests: true,
    keyGenerator: (req) => ipKeyGenerator(clientIp(req)),
    standardHeaders: "draft-8",
    legacyHeaders: false,
    handler: tooMany("Too many tries. Wait a few minutes."),
  });

  // The day's budget, for everyone together. Counts in memory: it resets when the machine restarts, which is
  // fine for a demo. A real product keeps it in a database (or uses the model provider's spending limit).
  let day = "";
  let used = 0;
  function dailyBudget(req, res, next) {
    const today = new Date().toISOString().slice(0, 10);
    if (today !== day) [day, used] = [today, 0];
    if (used >= config.dailyMessageCap) {
      return res.status(503).json({ error: "budget", message: "Today's demo budget is used up. Try again tomorrow." });
    }
    used += 1;
    next();
  }

  return { perIp, perCustomer, login, dailyBudget };
}
