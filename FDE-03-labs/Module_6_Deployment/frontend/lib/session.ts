// Where the sign-in token lives: sessionStorage, so it goes away when the tab closes.
// No cookies: the page and the backend are different sites on fly.dev, and
// Safari blocks cookies between them. If storage is blocked (some private modes),
// we keep the session in memory for this page instead.

import { useMemo, useSyncExternalStore } from "react";
import type { Customer } from "./api";

export type StoredSession = {
  token: string;
  customer: Customer;
  expires_at: string;
};

const SESSION_KEY = "m6.support.session";
const NOTICE_KEY = "m6.support.notice";

const memory = new Map<string, string>();
const listeners = new Set<() => void>();

function storage(): Storage | null {
  if (typeof window === "undefined") return null;
  try {
    const s = window.sessionStorage;
    const probe = "m6.support.probe";
    s.setItem(probe, "1");
    s.removeItem(probe);
    return s;
  } catch {
    return null;
  }
}

function read(key: string): string | null {
  const s = storage();
  if (s) {
    try {
      return s.getItem(key);
    } catch {
      /* fall through to memory */
    }
  }
  return memory.get(key) ?? null;
}

function write(key: string, value: string | null): void {
  const s = storage();
  if (value === null) {
    memory.delete(key);
    try {
      s?.removeItem(key);
    } catch {
      /* ignore */
    }
  } else {
    memory.set(key, value);
    try {
      s?.setItem(key, value);
    } catch {
      /* memory copy is enough */
    }
  }
  listeners.forEach((fn) => fn());
}

function subscribe(fn: () => void): () => void {
  listeners.add(fn);
  return () => {
    listeners.delete(fn);
  };
}

function parseSession(raw: string | null): StoredSession | null {
  if (!raw) return null;
  try {
    const s = JSON.parse(raw) as StoredSession;
    if (!s?.token || !s.customer?.email) return null;
    if (s.expires_at && Date.parse(s.expires_at) <= Date.now()) return null;
    return s;
  } catch {
    return null;
  }
}

export function saveSession(session: StoredSession): void {
  write(SESSION_KEY, JSON.stringify(session));
}

export function loadSession(): StoredSession | null {
  return parseSession(read(SESSION_KEY));
}

export function clearSession(): void {
  write(SESSION_KEY, null);
}

/** A one-line message for the sign-in page, e.g. "Your session ended, sign in again". */
export function setNotice(text: string): void {
  write(NOTICE_KEY, text);
}

export function clearNotice(): void {
  write(NOTICE_KEY, null);
}

export type SessionStatus = "loading" | "signed-out" | "signed-in";

/**
 * The current session. "loading" during server rendering and hydration,
 * because the server can't see the browser's storage.
 */
export function useSession(): { status: SessionStatus; session: StoredSession | null } {
  const raw = useSyncExternalStore(
    subscribe,
    () => read(SESSION_KEY),
    () => undefined,
  );
  return useMemo(() => {
    if (raw === undefined) return { status: "loading" as const, session: null };
    const session = parseSession(raw);
    return session
      ? { status: "signed-in" as const, session }
      : { status: "signed-out" as const, session: null };
  }, [raw]);
}

export function useNotice(): string | null {
  return useSyncExternalStore(
    subscribe,
    () => read(NOTICE_KEY),
    () => null,
  );
}
