// Who is asking: sign in with email and password, get a signed token that says who you are.
//
// The password is checked by the agent service, which owns the database (users live next to the shop's data).
// This file never sees a stored password; it only asks "is this right?" and signs the token.
//
// The token is the only place the customer's email comes from. A chat request can put any email it likes in
// its body; it's ignored. That's the order 5 lesson from Module 5, one layer further out.
import { randomUUID } from "node:crypto";
import { SignJWT, jwtVerify } from "jose";

/** checkLogin(email, password) -> {email, name} if right, null if wrong; it throws if the agent can't answer. */
export function makeAuth(config, checkLogin) {
  const key = new TextEncoder().encode(config.sessionSecret);

  async function login(req, res) {
    const { email, password } = req.body ?? {};
    if (typeof email !== "string" || typeof password !== "string" || !email.trim() || !password) {
      return res.status(400).json({ error: "missing", message: "Type your email and password." });
    }
    let customer;
    try {
      customer = await checkLogin(email.trim().toLowerCase(), password);
    } catch {
      return res.status(502).json({ error: "upstream", message: "The support desk isn't answering right now. Try again soon." });
    }
    if (!customer) {
      // the same answer for an unknown email and a wrong password: don't tell a stranger which emails exist
      return res.status(401).json({ error: "wrong_login", message: "That email and password don't match." });
    }
    const expiresAt = new Date(Date.now() + config.tokenTtlMin * 60_000);
    const token = await new SignJWT({ name: customer.name })
      .setProtectedHeader({ alg: "HS256" })
      .setSubject(customer.email)
      .setJti(randomUUID()) // this sign-in's own id: the per-person message limit counts by it
      .setIssuedAt()
      .setExpirationTime(Math.floor(expiresAt.getTime() / 1000))
      .sign(key);
    res.json({ token, customer: { email: customer.email, name: customer.name }, expires_at: expiresAt.toISOString() });
  }

  /** Middleware: a valid "Authorization: Bearer <token>" or 401. Sets req.customer. */
  async function requireCustomer(req, res, next) {
    const [scheme, token] = (req.get("authorization") || "").split(" ");
    if (scheme !== "Bearer" || !token) {
      return res.status(401).json({ error: "signed_out", message: "Sign in first." });
    }
    try {
      const { payload } = await jwtVerify(token, key, { algorithms: ["HS256"] });
      if (!payload.sub || !payload.jti) throw new Error("not one of our tokens");
      req.customer = { email: payload.sub, name: payload.name, signin: payload.jti };
      next();
    } catch {
      res.status(401).json({ error: "signed_out", message: "Your session ended. Sign in again." });
    }
  }

  return { login, requireCustomer };
}
