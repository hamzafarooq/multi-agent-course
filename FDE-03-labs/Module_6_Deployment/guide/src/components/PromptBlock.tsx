import { useState } from "react";

const COLLAPSE_OVER = 22;
const PREVIEW_LINES = 12;

async function copyText(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    try {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand("copy");
      document.body.removeChild(ta);
      return ok;
    } catch {
      return false;
    }
  }
}

export default function PromptBlock({ text, label, kind = "prompt" }: { text: string; label?: string; kind?: "prompt" | "file" }) {
  const lines = text.split("\n");
  const long = lines.length > COLLAPSE_OVER;
  const [open, setOpen] = useState(!long);
  const [status, setStatus] = useState<"idle" | "copied" | "failed">("idle");
  const shown = open ? text : lines.slice(0, PREVIEW_LINES).join("\n");

  return (
    <figure className="my-4 overflow-hidden rounded-lg border border-line bg-card">
      <figcaption className="flex items-center gap-2 border-b border-line px-3 py-2 text-xs text-muted">
        <span className="rounded bg-accent-soft px-1.5 py-0.5 font-semibold uppercase tracking-wide text-accent">
          {kind === "file" ? "File" : "Prompt"}
        </span>
        <span className={`min-w-0 truncate ${kind === "file" ? "font-mono text-ink" : ""}`}>{label ?? "Paste into Claude Code"}</span>
        <button
          type="button"
          onClick={async () => {
            const ok = await copyText(text);
            setStatus(ok ? "copied" : "failed");
            window.setTimeout(() => setStatus("idle"), 1800);
          }}
          className="ml-auto shrink-0 rounded border border-line px-2 py-0.5 font-medium text-ink hover:border-accent hover:text-accent"
        >
          {status === "copied" ? "Copied" : status === "failed" ? "Select and copy" : "Copy"}
        </button>
      </figcaption>
      <div className="relative">
        <pre className="max-w-full whitespace-pre-wrap break-words p-3 font-mono text-[12.5px] leading-relaxed text-ink">
          {shown}
        </pre>
        {!open && (
          <div className="pointer-events-none absolute inset-x-0 bottom-0 h-16 bg-gradient-to-t from-card to-transparent" />
        )}
      </div>
      {long && (
        <button
          type="button"
          onClick={() => setOpen((o) => !o)}
          className="w-full border-t border-line px-3 py-2 text-left text-xs font-medium text-accent hover:bg-accent-soft"
        >
          {open ? `Collapse ${kind}` : `Show the full ${kind} (${lines.length} lines). Copy always copies all of it.`}
        </button>
      )}
    </figure>
  );
}
