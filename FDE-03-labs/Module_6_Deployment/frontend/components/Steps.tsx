"use client";

// The Module 5 Workflow, shown quietly: one live line while it runs, and a small toggle under each answer
// that opens the six steps (Sanitize, Security Judge, Guardrail, support agent, Data Masker, Finish).

import { useId, useState } from "react";
import { BLOCKED_BY_LABEL, PIPELINE, formatToolCall, stepSeconds, type PipelineState } from "@/lib/pipeline";

const WORKING: Record<string, string> = {
  sanitize: "Reading your message",
  security_judge: "Security Judge is checking it",
  guardrail: "Checking it's about your orders",
  support_agent: "Looking up your orders",
  data_masker: "Masking personal details",
  finish: "Writing the answer",
};

// What each tool call means, in the customer's words. The steps toggle still shows the real tool names.
const TOOL_WORDS: Record<string, string> = {
  get_order_status: "Looking up the order",
  find_customer_orders: "Looking through your orders",
  get_shop_policy: "Checking the shop's policy",
  log_action: "Recording your request",
  remember_preference: "Saving your preference",
};

/** "Security Judge is checking it…", with a soft pulsing dot. */
export function LiveStatus({ state }: { state: PipelineState }) {
  const running = PIPELINE.filter((p) => state.steps[p.id].status === "running").at(-1);
  const lastTool = state.tools.at(-1);
  let text = running ? WORKING[running.id] : "Thinking";
  if (running?.id === "support_agent" && lastTool) text = TOOL_WORDS[lastTool.name] ?? `Calling ${lastTool.name}`;
  return (
    <div className="flex items-center gap-2.5 text-sm text-muted" aria-hidden>
      <span className="relative flex size-2">
        <span className="absolute inline-flex size-full rounded-full bg-accent opacity-60 motion-safe:animate-ping" />
        <span className="relative inline-flex size-2 rounded-full bg-accent" />
      </span>
      <span>{text}…</span>
    </div>
  );
}

function summaryLine(state: PipelineState): string {
  const blocked = PIPELINE.find((p) => state.steps[p.id].status === "blocked");
  const secs = state.latencyMs !== null ? `${(state.latencyMs / 1000).toFixed(1)} s` : null;
  if (blocked) return [`Stopped at ${BLOCKED_BY_LABEL[blocked.id] ?? blocked.label}`, secs].filter(Boolean).join(" · ");
  const ran = PIPELINE.filter((p) => state.steps[p.id].status === "done").length;
  const tools = state.tools.length ? `${state.tools.length} tool call${state.tools.length > 1 ? "s" : ""}` : null;
  return [`${ran} steps`, tools, secs].filter(Boolean).join(" · ");
}

function Icon({ status }: { status: string }) {
  if (status === "done")
    return (
      <svg viewBox="0 0 16 16" className="size-3.5 text-ink-2" aria-hidden>
        <path d="M3.5 8.5l3 3 6-7" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    );
  if (status === "blocked")
    return (
      <svg viewBox="0 0 16 16" className="size-3.5 text-accent" aria-hidden>
        <path d="M4.5 4.5l7 7m0-7l-7 7" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
      </svg>
    );
  return <span className="block h-px w-3 bg-hair" aria-hidden />;
}

const STATUS_WORD: Record<string, string> = { done: "passed", blocked: "stopped it", skipped: "skipped", idle: "skipped" };

/** Under an answer: "6 steps · 1 tool call · 9.9 s" that opens the steps. */
export function StepsToggle({ state }: { state: PipelineState }) {
  const [open, setOpen] = useState(false);
  const id = useId();
  return (
    <div className="mt-3">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        aria-controls={id}
        className="inline-flex items-center gap-1.5 rounded-md py-1 font-mono text-xs text-muted hover:text-ink-2 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
      >
        {summaryLine(state)}
        <svg viewBox="0 0 16 16" className={`size-3 transition-transform ${open ? "rotate-180" : ""}`} aria-hidden>
          <path d="M4 6l4 4 4-4" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </button>

      {open && (
        <ol id={id} className="mt-2 space-y-2.5 border-l border-hair pl-4">
          {PIPELINE.map((p) => {
            const s = state.steps[p.id];
            const time = s.status === "done" || s.status === "blocked" ? stepSeconds(s) : null;
            return (
              <li key={p.id} className={s.status === "skipped" || s.status === "idle" ? "opacity-45" : ""}>
                <div className="flex items-center gap-2.5 text-sm">
                  <span className="flex w-3.5 justify-center">
                    <Icon status={s.status} />
                  </span>
                  <span className={s.status === "blocked" ? "font-medium text-accent-ink" : "text-ink"}>{p.label}</span>
                  {p.tag && <span className="font-mono text-[11px] uppercase tracking-wide text-muted">{p.tag}</span>}
                  <span className="sr-only">{STATUS_WORD[s.status]}</span>
                  {time && <span className="ml-auto font-mono text-xs text-muted">{time}</span>}
                </div>
                {s.summary && s.status !== "skipped" && (
                  <p className="mt-0.5 pl-6 text-xs leading-relaxed text-muted line-clamp-2">{s.summary}</p>
                )}
                {p.id === "support_agent" &&
                  state.tools.map((t, i) => (
                    <p key={i} className="mt-1 pl-6 font-mono text-xs text-ink-2">
                      {formatToolCall(t)}
                      {!t.ok && <span className="text-accent-ink"> · refused</span>}
                    </p>
                  ))}
              </li>
            );
          })}
        </ol>
      )}
    </div>
  );
}
