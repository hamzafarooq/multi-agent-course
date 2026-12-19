// Every call the page makes goes to the backend's gateway (NEXT_PUBLIC_API_URL).
// Next.js writes NEXT_PUBLIC_API_URL into the browser's JavaScript at build time,
// so changing it means rebuilding (in Docker it is a build argument).

export const API_URL = (
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:4000"
).replace(/\/+$/, "");

// ---------- Types: the gateway's API (backend/gateway/README.md) ----------

export type Customer = { email: string; name: string };

export type LoginResponse = {
  token: string;
  customer: { email: string; name: string };
  expires_at: string;
};

export type NodeName =
  | "sanitize"
  | "security_judge"
  | "guardrail"
  | "support_agent"
  | "data_masker"
  | "finish";

// ---------- Types: the stream events (spec P1.2, passed through unchanged) ----------

export type SessionEvent = { session_id: string };
export type StepEvent = {
  node: NodeName | string;
  status: "running" | "done" | "blocked";
  summary?: string;
  t_ms?: number;
};
export type ToolEvent = {
  name: string;
  args?: Record<string, unknown>;
  ok: boolean;
  t_ms?: number;
};
export type AnswerEvent = {
  text: string;
  blocked: boolean;
  blocked_by: string | null;
};
export type DoneEvent = { latency_ms: number };
export type ErrorEvent = { code: string; message?: string };

export type ChatEvent =
  | { type: "session"; data: SessionEvent }
  | { type: "step"; data: StepEvent }
  | { type: "tool"; data: ToolEvent }
  | { type: "answer"; data: AnswerEvent }
  | { type: "done"; data: DoneEvent }
  | { type: "error"; data: ErrorEvent };

const EVENT_TYPES = new Set(["session", "step", "tool", "answer", "done", "error"]);

// ---------- Errors ----------

/** status 0 means the request never got an answer (network down, CORS, server off). */
export class ApiError extends Error {
  status: number;
  code: string;
  constructor(status: number, code: string, message?: string) {
    super(message || code);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

async function errorFromResponse(res: Response): Promise<ApiError> {
  let code = "";
  let message: string | undefined;
  try {
    const body = (await res.json()) as { error?: string; message?: string };
    code = body.error ?? "";
    message = body.message;
  } catch {
    /* not JSON */
  }
  return new ApiError(res.status, code || `http_${res.status}`, message);
}

async function send(url: string, init: RequestInit): Promise<Response> {
  try {
    return await fetch(url, init);
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") throw err;
    throw new ApiError(0, "network");
  }
}

// ---------- Calls ----------

export async function login(email: string, password: string): Promise<LoginResponse> {
  const res = await send(`${API_URL}/api/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) throw await errorFromResponse(res);
  return (await res.json()) as LoginResponse;
}

/**
 * Send one message and call onEvent for each stream event as it arrives.
 * EventSource can't send a POST or an Authorization header, so we read the
 * response body ourselves. Resolves when the stream ends.
 */
export async function streamChat(opts: {
  token: string;
  message: string;
  sessionId: string | null;
  signal?: AbortSignal;
  onEvent: (event: ChatEvent) => void;
}): Promise<void> {
  const res = await send(`${API_URL}/api/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "text/event-stream",
      Authorization: `Bearer ${opts.token}`,
    },
    body: JSON.stringify({ message: opts.message, session_id: opts.sessionId }),
    signal: opts.signal,
  });
  if (!res.ok) throw await errorFromResponse(res);
  if (!res.body) throw new ApiError(0, "network");

  const parser = createSSEParser((name, data) => {
    if (!EVENT_TYPES.has(name)) return;
    let parsed: unknown;
    try {
      parsed = JSON.parse(data);
    } catch {
      return; // a malformed event: skip it rather than break the whole answer
    }
    opts.onEvent({ type: name, data: parsed } as ChatEvent);
  });

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  try {
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      parser.push(decoder.decode(value, { stream: true }));
    }
    parser.push(decoder.decode());
    parser.end();
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") throw err;
    throw new ApiError(0, "network");
  } finally {
    reader.releaseLock();
  }
}

// ---------- A small Server-Sent Events parser ----------

/**
 * Feed it text chunks in any size. It calls onEvent(name, data) for each
 * complete event: `event:` and `data:` lines, ended by a blank line.
 * A chunk can end in the middle of a line; the rest waits for the next chunk.
 */
export function createSSEParser(onEvent: (name: string, data: string) => void) {
  let buffer = "";
  let eventName = "";
  let dataLines: string[] = [];

  function dispatch() {
    if (dataLines.length > 0) onEvent(eventName || "message", dataLines.join("\n"));
    eventName = "";
    dataLines = [];
  }

  function line(raw: string) {
    const text = raw.endsWith("\r") ? raw.slice(0, -1) : raw;
    if (text === "") return dispatch();
    if (text.startsWith(":")) return; // a comment, used as a keep-alive
    const colon = text.indexOf(":");
    const field = colon === -1 ? text : text.slice(0, colon);
    let value = colon === -1 ? "" : text.slice(colon + 1);
    if (value.startsWith(" ")) value = value.slice(1);
    if (field === "event") eventName = value;
    else if (field === "data") dataLines.push(value);
    // id: and retry: aren't used here
  }

  return {
    push(chunk: string) {
      buffer += chunk;
      let nl: number;
      while ((nl = buffer.indexOf("\n")) !== -1) {
        line(buffer.slice(0, nl));
        buffer = buffer.slice(nl + 1);
      }
    },
    end() {
      if (buffer) line(buffer);
      buffer = "";
      dispatch();
    },
  };
}

// ---------- Plain-words messages for the page ----------

export function friendlyError(err: unknown): string {
  if (err instanceof ApiError) {
    if (err.status === 0) return "Can't reach the support desk.";
    if (err.status === 401) return "Your session ended, sign in again.";
    if (err.status === 429) return "Slow down: try again in a minute.";
    if (err.status === 503 && err.code === "budget")
      return "Today's demo budget is used up. Thanks for trying it!";
    if (err.status === 503)
      return "Lots of people are asking at once, try again in a moment.";
    if (err.status === 504) return "That took too long. Please try again.";
    return "Something went wrong on our side. Please try again.";
  }
  return "Something went wrong. Please try again.";
}

export function friendlyStreamError(e: ErrorEvent): string {
  switch (e.code) {
    case "busy":
      return "Lots of people are asking at once, try again in a moment.";
    case "budget":
      return "Today's demo budget is used up. Thanks for trying it!";
    case "timeout":
      return "That took too long. Please try again.";
    default:
      return e.message || "The support agent hit a problem. Please try again.";
  }
}
