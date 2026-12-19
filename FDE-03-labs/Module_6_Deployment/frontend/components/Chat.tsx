"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import {
  ApiError,
  friendlyError,
  friendlyStreamError,
  streamChat,
  type ChatEvent,
} from "@/lib/api";
import {
  applyAnswer,
  applyDone,
  applyStep,
  applyTool,
  initialPipeline,
  settle,
  type PipelineState,
} from "@/lib/pipeline";
import { clearSession, setNotice, useSession } from "@/lib/session";
import Message, { type ChatMessage } from "./Message";
import { LiveStatus } from "./Steps";
import SuggestedQuestions from "./SuggestedQuestions";

const MAX_CHARS = 500;

let nextId = 0;
const newId = () => `m${++nextId}`;

export default function Chat() {
  const router = useRouter();
  const { status, session } = useSession();

  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [pipeline, setPipeline] = useState(initialPipeline);
  const [error, setError] = useState<string | null>(null);
  const [announcement, setAnnouncement] = useState("");

  // The conversation id from the `session` event; null starts a new conversation.
  const sessionIdRef = useRef<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);
  const endRef = useRef<HTMLDivElement | null>(null);
  const inputRef = useRef<HTMLTextAreaElement | null>(null);

  useEffect(() => {
    if (status === "signed-out") router.replace("/");
  }, [status, router]);

  // Stop a running answer if the page goes away.
  useEffect(() => () => abortRef.current?.abort(), []);

  useEffect(() => {
    if (messages.length === 0) return;
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    endRef.current?.scrollIntoView({ block: "end", behavior: reduce ? "auto" : "smooth" });
  }, [messages.length]);

  function stopStream() {
    abortRef.current?.abort();
    abortRef.current = null;
    setSending(false);
  }

  function newConversation() {
    stopStream();
    sessionIdRef.current = null;
    setMessages([]);
    setPipeline(initialPipeline());
    setError(null);
    setAnnouncement("");
    inputRef.current?.focus();
  }

  function signOut() {
    stopStream();
    clearSession();
    router.replace("/");
  }

  async function send(raw: string, fromInput: boolean) {
    const text = raw.trim();
    if (!text || sending || !session) return;

    setError(null);
    setSending(true);
    setPipeline(initialPipeline());
    setMessages((m) => [...m, { id: newId(), role: "user", text }]);
    if (fromInput) {
      setInput("");
      if (inputRef.current) inputRef.current.style.height = "auto";
    }

    const ctrl = new AbortController();
    abortRef.current = ctrl;
    let gotAnswer = false;
    let streamError: string | null = null;
    let steps: PipelineState = initialPipeline(); // this answer's steps, attached to it when the stream ends
    let answerId: string | null = null;
    const track = (next: PipelineState) => {
      steps = next;
      setPipeline(next);
    };

    const onEvent = (ev: ChatEvent) => {
      if (ctrl.signal.aborted) return;
      switch (ev.type) {
        case "session":
          sessionIdRef.current = ev.data.session_id;
          break;
        case "step":
          track(applyStep(steps, ev.data));
          break;
        case "tool":
          track(applyTool(steps, ev.data));
          break;
        case "answer":
          gotAnswer = true;
          track(applyAnswer(steps, ev.data));
          answerId = newId();
          setMessages((m) => [
            ...m,
            {
              id: answerId!,
              role: "agent",
              text: ev.data.text,
              blocked: ev.data.blocked,
              blockedBy: ev.data.blocked_by,
            },
          ]);
          setAnnouncement(
            ev.data.blocked
              ? `Support desk, blocked: ${ev.data.text}`
              : `Support desk: ${ev.data.text}`,
          );
          break;
        case "done":
          track(applyDone(steps, ev.data.latency_ms));
          break;
        case "error":
          streamError = friendlyStreamError(ev.data);
          break;
      }
    };

    try {
      await streamChat({
        token: session.token,
        message: text,
        sessionId: sessionIdRef.current,
        signal: ctrl.signal,
        onEvent,
      });
      if (streamError) setError(streamError);
      else if (!gotAnswer) setError("The answer was cut off. Please try again.");
    } catch (err) {
      if (ctrl.signal.aborted) return;
      if (err instanceof ApiError && err.status === 401) {
        clearSession();
        setNotice("Your session ended, sign in again.");
        router.replace("/");
        return;
      }
      if (err instanceof ApiError && err.status === 404) {
        // The server no longer knows this conversation (e.g. it restarted).
        sessionIdRef.current = null;
        setError("This conversation ended on the server. Send your message again to start a new one.");
        return;
      }
      setError(friendlyError(err));
    } finally {
      if (abortRef.current === ctrl) {
        abortRef.current = null;
        setSending(false);
        const final = settle(steps);
        setPipeline(final);
        if (answerId) setMessages((m) => m.map((x) => (x.id === answerId ? { ...x, pipeline: final } : x)));
      }
    }
  }

  if (status !== "signed-in" || !session) {
    return (
      <main className="flex flex-1 items-center justify-center p-6">
        <p className="text-sm text-muted" role="status">
          Loading…
        </p>
      </main>
    );
  }

  const empty = messages.length === 0;
  const overLimit = input.length > MAX_CHARS;
  const canSend = !sending && !!input.trim() && !overLimit;

  const composer = (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        if (canSend) send(input, true);
      }}
      className="rounded-3xl border border-hair bg-page p-2 shadow-[0_1px_2px_rgba(20,16,15,0.04),0_8px_24px_-12px_rgba(20,16,15,0.12)] focus-within:border-ink-2/25"
    >
      <label htmlFor="message" className="sr-only">
        Your message
      </label>
      <textarea
        id="message"
        ref={inputRef}
        rows={1}
        maxLength={MAX_CHARS}
        value={input}
        autoFocus
        onChange={(e) => {
          setInput(e.target.value);
          e.target.style.height = "auto"; // grow with the text, up to max-h
          e.target.style.height = `${e.target.scrollHeight}px`;
        }}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
            e.preventDefault();
            if (canSend) send(input, true);
          }
        }}
        placeholder="Ask about an order"
        className="block max-h-48 w-full resize-none bg-transparent px-3 pt-2 pb-1 text-base text-ink placeholder:text-muted focus:outline-none"
      />
      <div className="flex items-center justify-between pl-3">
        <span className={`font-mono text-[11px] ${input.length > MAX_CHARS * 0.8 ? "text-muted" : "text-transparent"}`} aria-live="polite">
          {input.length}/{MAX_CHARS}
        </span>
        {sending ? (
          <button
            type="button"
            onClick={stopStream}
            aria-label="Stop"
            className="flex size-9 items-center justify-center rounded-full bg-ink text-page hover:bg-ink-2 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
          >
            <span className="size-3 rounded-[3px] bg-page" />
          </button>
        ) : (
          <button
            type="submit"
            disabled={!canSend}
            aria-label="Send"
            className="flex size-9 items-center justify-center rounded-full bg-accent text-white transition-colors hover:bg-accent-ink focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent disabled:bg-hair disabled:text-muted"
          >
            <svg viewBox="0 0 16 16" className="size-4" aria-hidden>
              <path d="M8 13V3m0 0L3.5 7.5M8 3l4.5 4.5" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </button>
        )}
      </div>
    </form>
  );

  const errorLine = error && (
    <p role="alert" className="px-2 text-sm text-accent-ink">
      {error}
    </p>
  );

  return (
    <div className="flex h-dvh flex-col">
      <header className="flex h-14 shrink-0 items-center justify-between px-4 sm:px-6">
        <button
          type="button"
          onClick={newConversation}
          className="flex items-center gap-2 rounded-md focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-accent"
        >
          <span className="size-2 rounded-full bg-accent" aria-hidden />
          <span className="font-serif text-xl leading-none text-ink">Support desk</span>
        </button>
        <div className="flex items-center gap-1">
          {!empty && (
            <button
              type="button"
              onClick={newConversation}
              aria-label="New chat"
              title="New chat"
              className="flex size-9 items-center justify-center rounded-full text-ink-2 hover:bg-wash focus-visible:outline-2 focus-visible:outline-accent"
            >
              <svg viewBox="0 0 20 20" className="size-[18px]" aria-hidden>
                <path d="M9 4H5.5A1.5 1.5 0 0 0 4 5.5v9A1.5 1.5 0 0 0 5.5 16h9a1.5 1.5 0 0 0 1.5-1.5V11M14.5 3.5l2 2L10 12H8v-2l6.5-6.5Z" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
            </button>
          )}
          <button
            type="button"
            onClick={signOut}
            title={`Signed in as ${session.customer.name}. Sign out`}
            className="flex items-center gap-2 rounded-full py-1 pl-1 pr-3 text-sm text-ink-2 hover:bg-wash focus-visible:outline-2 focus-visible:outline-accent"
          >
            <span className="flex size-7 items-center justify-center rounded-full bg-blush font-mono text-[11px] text-accent-ink" aria-hidden>
              {session.customer.name.split(" ").map((w) => w[0]).join("").slice(0, 2)}
            </span>
            Sign out
          </button>
        </div>
      </header>

      {empty ? (
        <main className="flex flex-1 flex-col items-center justify-center overflow-y-auto px-4 pb-16">
          <div className="w-full max-w-2xl">
            <h1 className="text-center font-serif text-4xl leading-tight text-ink sm:text-5xl">
              How can I help, {session.customer.name.split(" ")[0]}?
            </h1>
            <p className="mt-3 text-center text-sm text-muted">Ask about your orders, deliveries, returns or the shop&rsquo;s policies.</p>
            <div className="mt-8 space-y-3">
              {composer}
              {errorLine}
            </div>
            <div className="mt-6">
              <SuggestedQuestions disabled={sending} onPick={(q) => send(q, false)} />
            </div>
          </div>
        </main>
      ) : (
        <>
          <main className="flex-1 overflow-y-auto px-4">
            <section aria-label="Conversation" className="mx-auto w-full max-w-2xl py-6">
              <ul className="flex flex-col gap-8">
                {messages.map((m) => (
                  <Message key={m.id} message={m} />
                ))}
                {sending && (
                  <li>
                    <LiveStatus state={pipeline} />
                  </li>
                )}
              </ul>
              <div ref={endRef} className="h-4" />
            </section>
          </main>
          <div className="shrink-0 px-4 pb-4">
            <div className="mx-auto w-full max-w-2xl space-y-2">
              {errorLine}
              {composer}
              <p className="text-center text-[11px] text-muted">An AI agent answers. It only sees orders on your account.</p>
            </div>
          </div>
        </>
      )}

      <div aria-live="polite" aria-atomic="true" className="sr-only">
        {announcement}
      </div>
    </div>
  );
}
