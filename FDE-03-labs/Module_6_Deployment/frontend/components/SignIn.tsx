"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { ApiError, login } from "@/lib/api";
import { clearNotice, saveSession, useNotice, useSession } from "@/lib/session";

// The class's one account. Everyone signs in as this customer; the password is shared in class.
const CLASS_EMAIL = "alice.jones@example.com";

const inputClass =
  "mt-1.5 block w-full rounded-xl border border-hair bg-page px-3.5 py-2.5 text-base text-ink placeholder:text-muted focus:border-ink-2/40 focus:outline-none focus:ring-4 focus:ring-blush";

export default function SignIn() {
  const router = useRouter();
  const { status } = useSession();
  const notice = useNotice();

  const [email, setEmail] = useState(CLASS_EMAIL);
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Already signed in (e.g. came back with the browser's back button): go to the chat.
  useEffect(() => {
    if (status === "signed-in") router.replace("/chat");
  }, [status, router]);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setError(null);
    if (!email.trim() || !password) return setError("Type your email and password.");
    setBusy(true);
    try {
      const res = await login(email.trim(), password);
      clearNotice();
      saveSession({ token: res.token, customer: res.customer, expires_at: res.expires_at });
      router.push("/chat");
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) setError("That email and password don't match.");
      else if (err instanceof ApiError && err.status === 429) setError("Too many tries, wait a few minutes.");
      else if (err instanceof ApiError && err.status === 0) setError("Can't reach the support desk.");
      else if (err instanceof ApiError && err.status === 502) setError("The support desk is starting up. Try again in a moment.");
      else setError("Something went wrong. Please try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="flex flex-1 items-center justify-center px-5 py-12">
      <div className="w-full max-w-sm">
        <div className="flex items-center justify-center gap-2">
          <span className="size-2 rounded-full bg-accent" aria-hidden />
          <span className="font-mono text-[11px] uppercase tracking-[0.18em] text-muted">Module 6 · Shop</span>
        </div>
        <h1 className="mt-4 text-center font-serif text-5xl leading-none text-ink">Support desk</h1>
        <p className="mt-3 text-center text-sm text-muted">
          Sign in with the class account. Your instructor shares the password.
        </p>

        {notice && (
          <p role="status" className="mt-6 rounded-xl bg-wash px-4 py-3 text-sm text-ink-2">
            {notice}
          </p>
        )}

        <form onSubmit={onSubmit} className="mt-8 space-y-4" noValidate>
          <div>
            <label htmlFor="email" className="block text-sm font-medium text-ink-2">
              Email
            </label>
            <input
              id="email"
              name="email"
              type="email"
              autoComplete="username"
              autoCapitalize="none"
              spellCheck={false}
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className={inputClass}
            />
          </div>

          <div>
            <label htmlFor="password" className="block text-sm font-medium text-ink-2">
              Password
            </label>
            <input
              id="password"
              name="password"
              type="password"
              autoComplete="current-password"
              autoFocus
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className={inputClass}
            />
          </div>

          {error && (
            <p role="alert" className="text-sm text-accent-ink">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={busy}
            className="mt-2 w-full rounded-xl bg-ink px-4 py-3 text-base font-medium text-page transition-colors hover:bg-ink-2 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent disabled:opacity-60"
          >
            {busy ? "Signing in…" : "Sign in"}
          </button>
        </form>
      </div>
    </main>
  );
}
