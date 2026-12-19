import { useEffect, useState, type ReactNode } from "react";
import { loadDone, onProgress, setStep } from "../lib/progress";

/**
 * One step, drawn as a card. Locked until the previous step in the lesson is
 * marked done. The tick sits at the bottom right.
 */
export default function Step({
  id,
  kicker,
  title,
  prevIds = [],
  prevLabel,
  children,
}: {
  id: string;
  kicker: string;
  title: string;
  /** Every tick before this step, in order. All must be done before it opens. */
  prevIds?: string[];
  prevLabel?: string;
  children: ReactNode;
}) {
  const [ready, setReady] = useState(false);
  const [done, setDone] = useState(false);
  const [missing, setMissing] = useState(prevIds.length);

  useEffect(() => {
    const read = () => {
      const all = loadDone();
      setDone(all.has(id));
      setMissing(prevIds.filter((p) => !all.has(p)).length);
    };
    read();
    setReady(true);
    return onProgress(read);
  }, [id, prevIds.join("|")]);

  const unlocked = missing === 0;

  // Steps further ahead stay out of the page entirely; only the next one shows
  // a locked card, so the lesson grows as the reader works through it.
  if (ready && !unlocked && missing > 1) return null;

  if (ready && !unlocked) {
    return (
      <div className="mt-6 flex items-center gap-4 rounded-xl border border-line bg-paper p-5 text-faint">
        <span className="grid h-6 w-6 shrink-0 place-items-center rounded-full bg-line" aria-hidden="true">
          <svg viewBox="0 0 16 16" className="h-3 w-3" fill="none" stroke="currentColor" strokeWidth="1.8">
            <rect x="3" y="7" width="10" height="7" rx="1.5" />
            <path d="M5.5 7V5a2.5 2.5 0 0 1 5 0v2" />
          </svg>
        </span>
        <span className="text-sm">
          Locked. Finish {prevLabel ?? "the step above"} and mark it done to open this one.
        </span>
      </div>
    );
  }

  return (
    <section id={id} className={`mt-6 scroll-mt-8 rounded-xl border bg-white transition-colors ${done ? "border-line-strong" : "border-line"}`}>
      <div className="flex items-start gap-4 p-5">
        <span
          className={`mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-full text-xs ${
            done ? "bg-ink text-paper" : "border-2 border-line-strong"
          }`}
          aria-hidden="true"
        >
          {done ? "✓" : ""}
        </span>
        <span className="min-w-0 flex-1">
          <span className="block font-mono text-[11px] uppercase tracking-wider text-faint">{kicker}</span>
          <span className="block text-lg font-semibold leading-snug">{title}</span>
        </span>
      </div>

      <div className="px-5 pb-5 sm:pl-[3.75rem]">{children}</div>

      <div className="flex justify-end border-t border-line px-5 py-3">
        <label
          className={`inline-flex cursor-pointer select-none items-center gap-2 rounded-lg border px-3 py-1.5 text-sm ${
            done ? "border-ink bg-ink text-paper" : "border-line text-muted hover:border-ink"
          }`}
        >
          <input
            type="checkbox"
            className="h-4 w-4 accent-[var(--ink)]"
            checked={done}
            onChange={(e) => setStep(id, e.target.checked)}
          />
          {done ? `${kicker} done` : `Mark ${kicker.toLowerCase()} done`}
        </label>
      </div>
    </section>
  );
}
