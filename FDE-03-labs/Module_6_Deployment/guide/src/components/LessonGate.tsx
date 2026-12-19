import { useEffect, useState, type ReactNode } from "react";
import { loadDone, onProgress } from "../lib/progress";

type Earlier = { slug: string; title: string; ids: string[] };

/**
 * Hides a whole lesson until every step of every earlier lesson is marked
 * done. The lesson's title and summary stay visible above it. Until progress
 * has been read the content is kept invisible, so a locked lesson never
 * flashes open; without JavaScript it is shown.
 */
export default function LessonGate({ earlier, children }: { earlier: Earlier[]; children: ReactNode }) {
  const [ready, setReady] = useState(false);
  const [blocking, setBlocking] = useState<{ lesson: Earlier; left: number } | null>(null);

  useEffect(() => {
    const read = () => {
      const all = loadDone();
      const first = earlier.find((l) => l.ids.some((id) => !all.has(id)));
      setBlocking(first ? { lesson: first, left: first.ids.filter((id) => !all.has(id)).length } : null);
    };
    read();
    setReady(true);
    return onProgress(read);
  }, [earlier]);

  if (!ready) {
    return (
      <div data-gate="pending" style={{ visibility: "hidden" }}>
        <noscript>
          <style>{`[data-gate="pending"]{visibility:visible !important}`}</style>
        </noscript>
        {children}
      </div>
    );
  }
  if (!blocking) return <>{children}</>;

  const { lesson, left } = blocking;
  return (
    <div className="mt-8 rounded-xl border border-line bg-white p-6">
      <div className="flex items-center gap-4">
        <span className="grid h-8 w-8 shrink-0 place-items-center rounded-full bg-line text-faint" aria-hidden="true">
          <svg viewBox="0 0 16 16" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth="1.8">
            <rect x="3" y="7" width="10" height="7" rx="1.5" />
            <path d="M5.5 7V5a2.5 2.5 0 0 1 5 0v2" />
          </svg>
        </span>
        <div>
          <p className="font-semibold text-ink">This lesson is locked</p>
          <p className="mt-0.5 text-sm text-muted">
            {left} step{left === 1 ? "" : "s"} of “{lesson.title}” still to mark done. Each lesson builds on the files the
            one before it produced, so it opens once every earlier step is ticked.
          </p>
        </div>
      </div>
      <a
        href={`/lessons/${lesson.slug}`}
        className="mt-4 inline-block rounded-lg bg-ink px-4 py-2 text-sm font-medium text-paper hover:opacity-90"
      >
        Back to {lesson.title} →
      </a>
    </div>
  );
}
