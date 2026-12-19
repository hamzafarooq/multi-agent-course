// The steps' state (components/Steps.tsx): the six Workflow steps from Module 5, updated as
// `step`, `tool`, `answer` and `done` events arrive. Pure functions, no React.

import type { AnswerEvent, NodeName, StepEvent, ToolEvent } from "./api";

export const PIPELINE: { id: NodeName; label: string; tag?: string }[] = [
  { id: "sanitize", label: "Sanitize" },
  { id: "security_judge", label: "Security Judge", tag: "A2A" },
  { id: "guardrail", label: "Guardrail" },
  { id: "support_agent", label: "Support agent", tag: "MCP tools" },
  { id: "data_masker", label: "Data Masker", tag: "A2A" },
  { id: "finish", label: "Finish" },
];

export const BLOCKED_BY_LABEL: Record<string, string> = {
  sanitize: "Sanitize",
  security_judge: "Security Judge",
  guardrail: "Guardrail",
};

export type StepStatus = "idle" | "running" | "done" | "blocked" | "skipped";

export type StepState = {
  status: StepStatus;
  summary?: string;
  startMs?: number;
  endMs?: number;
};

export type ToolCall = { name: string; args: Record<string, unknown>; ok: boolean; tMs?: number };

export type PipelineState = {
  steps: Record<NodeName, StepState>;
  tools: ToolCall[];
  latencyMs: number | null;
};

const ORDER = PIPELINE.map((p) => p.id);

function isNode(n: string): n is NodeName {
  return (ORDER as string[]).includes(n);
}

export function initialPipeline(): PipelineState {
  const steps = {} as Record<NodeName, StepState>;
  for (const id of ORDER) steps[id] = { status: "idle" };
  return { steps, tools: [], latencyMs: null };
}

/** Every step after `node` that hasn't started yet becomes "skipped". */
function skipAfter(steps: Record<NodeName, StepState>, node: NodeName) {
  const next = { ...steps };
  for (const id of ORDER.slice(ORDER.indexOf(node) + 1)) {
    if (next[id].status === "idle") next[id] = { status: "skipped" };
  }
  return next;
}

export function applyStep(state: PipelineState, e: StepEvent): PipelineState {
  if (!isNode(e.node)) return state;
  const prev = state.steps[e.node];
  const step: StepState =
    e.status === "running"
      ? { status: "running", summary: e.summary || undefined, startMs: e.t_ms }
      : {
          status: e.status === "blocked" ? "blocked" : "done",
          summary: e.summary || prev.summary,
          startMs: prev.startMs,
          endMs: e.t_ms,
        };
  let steps = { ...state.steps, [e.node]: step };
  if (step.status === "blocked") steps = skipAfter(steps, e.node);
  return { ...state, steps };
}

export function applyTool(state: PipelineState, e: ToolEvent): PipelineState {
  return {
    ...state,
    tools: [...state.tools, { name: e.name, args: e.args ?? {}, ok: e.ok, tMs: e.t_ms }],
  };
}

/** A blocked answer names the step that said no; make sure the panel shows it. */
export function applyAnswer(state: PipelineState, e: AnswerEvent): PipelineState {
  if (!e.blocked || !e.blocked_by || !isNode(e.blocked_by)) return state;
  const node = e.blocked_by;
  const prev = state.steps[node];
  let steps = state.steps;
  if (prev.status !== "blocked") {
    steps = { ...steps, [node]: { ...prev, status: "blocked" } };
  }
  return { ...state, steps: skipAfter(steps, node) };
}

export function applyDone(state: PipelineState, latencyMs: number): PipelineState {
  return { ...state, latencyMs };
}

/** Called when the stream stops early (error, network): nothing is still "running". */
export function settle(state: PipelineState): PipelineState {
  const steps = { ...state.steps };
  let changed = false;
  for (const id of ORDER) {
    if (steps[id].status === "running") {
      steps[id] = { ...steps[id], status: "idle" };
      changed = true;
    }
  }
  return changed ? { ...state, steps } : state;
}

/** "get_order_status(order_id=3)" */
export function formatToolCall(t: ToolCall): string {
  const args = Object.entries(t.args)
    .map(([k, v]) => {
      const shown =
        typeof v === "number" || typeof v === "boolean" ? String(v) : JSON.stringify(v);
      return `${k}=${shown}`;
    })
    .join(", ");
  return `${t.name}(${args})`;
}

/** Seconds for a step: how long it took if it finished, else when it started. */
export function stepSeconds(s: StepState): string | null {
  if (s.endMs !== undefined && s.startMs !== undefined)
    return `${((s.endMs - s.startMs) / 1000).toFixed(1)} s`;
  if (s.endMs !== undefined) return `at ${(s.endMs / 1000).toFixed(1)} s`;
  if (s.startMs !== undefined) return `at ${(s.startMs / 1000).toFixed(1)} s`;
  return null;
}
