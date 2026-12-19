import { useEffect, useState } from "react";
import { loadDone, onProgress, resetProgress } from "../lib/progress";

type Item = { id: string; title: string; prereq: boolean };
type NavLesson = {
  slug: string;
  title: string;
  kicker: string;
  accent: [string, string];
  stepIds: string[];
  items: Item[];
};

export default function Sidebar({ lessons, current }: { lessons: NavLesson[]; current?: string }) {
  const [done, setDone] = useState<Set<string>>(() => new Set());
  const [loaded, setLoaded] = useState(false);
  useEffect(() => {
    setDone(loadDone());
    setLoaded(true);
    return onProgress(() => setDone(loadDone()));
  }, []);
  /** A lesson opens once every step of every earlier lesson is done. */
  const lockedBy = (index: number) => (loaded ? lessons.slice(0, index).find((l) => l.stepIds.some((id) => !done.has(id))) : undefined);

  const total = lessons.reduce((n, l) => n + l.stepIds.length, 0);
  const count = lessons.reduce((n, l) => n + l.stepIds.filter((id) => done.has(id)).length, 0);
  const pct = total ? Math.round((count / total) * 100) : 0;

  return (
    <div className="px-4 py-4 lg:px-5 lg:py-6">
      <a href="/" className="block">
        <span className="block font-serif text-lg font-bold tracking-tight text-ink">Deploy your agent</span>
        <span className="mt-0.5 block text-xs text-faint">API · gateway · Docker · Fly · CI/CD</span>
      </a>

      <div className="mt-4">
        <div className="flex items-baseline justify-between text-xs text-faint">
          <span>overall</span>
          <span aria-live="polite">
            <span className="font-mono text-ink">{count}</span>/{total}
          </span>
        </div>
        <div className="mt-1 h-1.5 overflow-hidden rounded-full bg-line" aria-hidden="true">
          <div className="h-full rounded-full bg-ink transition-all" style={{ width: `${pct}%` }} />
        </div>
        <button
          type="button"
          disabled={count === 0}
          onClick={() => {
            if (window.confirm("Clear all ticked steps in this browser?")) resetProgress();
          }}
          className="mt-1.5 text-[11px] text-faint hover:text-ink disabled:hover:text-faint"
        >
          {count === 0 ? "nothing to reset" : "reset progress"}
        </button>
      </div>

      <nav aria-label="Lessons" className="mt-5 flex gap-2 overflow-x-auto pb-1 lg:block lg:space-y-1 lg:overflow-visible lg:pb-0">
        {lessons.map((l, index) => {
          const n = l.stepIds.filter((id) => done.has(id)).length;
          const active = current === l.slug;
          const blocker = lockedBy(index);
          if (blocker && !active) {
            return (
              <div key={l.slug} className="min-w-[170px] shrink-0 lg:min-w-0">
                <div
                  aria-disabled="true"
                  title={`Locked: finish “${blocker.title}” first`}
                  className="flex cursor-not-allowed items-center gap-2 rounded-lg px-2 py-2 text-sm opacity-60"
                >
                  <span className="h-2 w-2 shrink-0 rounded-full bg-line" aria-hidden="true" />
                  <span className="min-w-0 flex-1">
                    <span className="block text-[11px] uppercase tracking-wide text-faint">{l.kicker}</span>
                    <span className="block truncate text-muted">{l.title}</span>
                  </span>
                  <svg viewBox="0 0 16 16" className="h-3.5 w-3.5 shrink-0 text-faint" fill="none" stroke="currentColor" strokeWidth="1.8" aria-label="locked">
                    <rect x="3" y="7" width="10" height="7" rx="1.5" />
                    <path d="M5.5 7V5a2.5 2.5 0 0 1 5 0v2" />
                  </svg>
                </div>
              </div>
            );
          }
          return (
            <div key={l.slug} className="min-w-[170px] shrink-0 lg:min-w-0">
              <a
                href={`/lessons/${l.slug}`}
                aria-current={active ? "page" : undefined}
                style={active ? { background: l.accent[1] } : undefined}
                className={`flex items-center gap-2 rounded-lg px-2 py-2 text-sm hover:bg-white ${active ? "font-semibold" : ""}`}
              >
                <span className="h-2 w-2 shrink-0 rounded-full opacity-80" style={{ background: l.accent[0] }} aria-hidden="true" />
                <span className="min-w-0 flex-1">
                  <span className="block text-[11px] uppercase tracking-wide text-faint">{l.kicker}</span>
                  <span className="block truncate text-ink">{l.title}</span>
                </span>
                {blocker ? (
                  <svg viewBox="0 0 16 16" className="h-3.5 w-3.5 shrink-0 text-faint" fill="none" stroke="currentColor" strokeWidth="1.8" aria-label="locked">
                    <rect x="3" y="7" width="10" height="7" rx="1.5" />
                    <path d="M5.5 7V5a2.5 2.5 0 0 1 5 0v2" />
                  </svg>
                ) : (
                  <span className="shrink-0 font-mono text-xs text-faint">
                    {n}/{l.stepIds.length}
                  </span>
                )}
              </a>

              {active && !blocker && (
                <ol className="mb-2 hidden lg:block">
                  {l.items.map((it) => (
                    <li key={it.id}>
                      <a
                        href={`#${it.id}`}
                        className="flex gap-2 rounded px-2 py-1 pl-4 text-[13px] leading-snug text-muted hover:bg-white hover:text-ink"
                      >
                        <span
                          className="mt-[3px] shrink-0 font-mono text-[10px]"
                          style={{ color: done.has(it.id) ? l.accent[0] : "var(--line-strong)" }}
                          aria-hidden="true"
                        >
                          {done.has(it.id) ? "✓" : "○"}
                        </span>
                        <span className="min-w-0">{it.title}</span>
                      </a>
                    </li>
                  ))}
                </ol>
              )}
            </div>
          );
        })}
      </nav>
    </div>
  );
}
