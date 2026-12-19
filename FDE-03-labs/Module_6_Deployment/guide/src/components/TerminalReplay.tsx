import { useEffect, useRef, useState } from "react";

export type ReplayEvent = {
  t: "you" | "say" | "tool" | "out" | "ok" | "warn";
  text: string;
  ms?: number;
};

const STYLE: Record<ReplayEvent["t"], string> = {
  you: "text-term-you font-semibold",
  say: "text-term-ink",
  tool: "text-term-ink",
  out: "text-term-dim",
  ok: "text-term-ok",
  warn: "text-term-warn",
};
const PREFIX: Record<ReplayEvent["t"], string> = {
  you: "> ",
  say: "",
  tool: "● ",
  out: "  ",
  ok: "  ",
  warn: "  ",
};

export default function TerminalReplay({ events, caption }: { events: ReplayEvent[]; caption?: string }) {
  const [shown, setShown] = useState(events.length);
  const [playing, setPlaying] = useState(false);
  const timer = useRef<number | undefined>(undefined);

  useEffect(() => () => window.clearTimeout(timer.current), []);

  function play() {
    window.clearTimeout(timer.current);
    setPlaying(true);
    setShown(0);
    let i = 0;
    const tick = () => {
      i += 1;
      setShown(i);
      if (i < events.length) {
        timer.current = window.setTimeout(tick, events[i].ms ?? (events[i].t === "you" ? 700 : 380));
      } else {
        setPlaying(false);
      }
    };
    timer.current = window.setTimeout(tick, 250);
  }

  return (
    <figure className="my-4 overflow-hidden rounded-lg border border-line">
      <div className="flex items-center gap-2 border-b border-line bg-term px-3 py-2 text-xs text-term-dim">
        <span className="flex gap-1" aria-hidden="true">
          <span className="h-2.5 w-2.5 rounded-full bg-term-dim/40" />
          <span className="h-2.5 w-2.5 rounded-full bg-term-dim/40" />
          <span className="h-2.5 w-2.5 rounded-full bg-term-dim/40" />
        </span>
        <span className="min-w-0 truncate">Claude Code · replay</span>
        <button
          type="button"
          onClick={play}
          disabled={playing}
          className="ml-auto shrink-0 rounded border border-term-dim/40 px-2 py-0.5 text-term-ink hover:border-term-ok hover:text-term-ok disabled:opacity-50"
        >
          {playing ? "Playing…" : "▶ Replay"}
        </button>
        {playing && (
          <button
            type="button"
            onClick={() => {
              window.clearTimeout(timer.current);
              setShown(events.length);
              setPlaying(false);
            }}
            className="shrink-0 rounded border border-term-dim/40 px-2 py-0.5 text-term-ink"
          >
            Show all
          </button>
        )}
      </div>
      <pre
        aria-live="polite"
        className="min-h-24 max-w-full whitespace-pre-wrap break-words bg-term p-3 font-mono text-[12.5px] leading-relaxed"
      >
        {events.slice(0, shown).map((e, i) => (
          <div key={i} className={STYLE[e.t]}>
            {PREFIX[e.t]}
            {e.text}
          </div>
        ))}
      </pre>
      {caption && <figcaption className="border-t border-line bg-card px-3 py-2 text-xs text-muted">{caption}</figcaption>}
    </figure>
  );
}
