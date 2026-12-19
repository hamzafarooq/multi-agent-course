import { useEffect, useState } from "react";
import { loadDone, onProgress } from "../lib/progress";

/** The "next lesson" link: shown locked until every step up to and including this lesson is done. */
export default function NextLink({ href, title, ids }: { href: string; title: string; ids: string[] }) {
  const [left, setLeft] = useState<number | null>(null);
  useEffect(() => {
    const read = () => {
      const all = loadDone();
      setLeft(ids.filter((id) => !all.has(id)).length);
    };
    read();
    return onProgress(read);
  }, [ids]);

  if (left === 0) {
    return <a href={href} className="font-semibold text-ink hover:opacity-80">{title} →</a>;
  }
  return (
    <span
      aria-disabled="true"
      title={left ? `Mark the ${left} remaining step${left === 1 ? "" : "s"} done to open ${title}` : undefined}
      className="inline-flex cursor-not-allowed items-center gap-1.5 text-faint"
    >
      {title}
      <svg viewBox="0 0 16 16" className="h-3.5 w-3.5" fill="none" stroke="currentColor" strokeWidth="1.8" aria-label="locked">
        <rect x="3" y="7" width="10" height="7" rx="1.5" />
        <path d="M5.5 7V5a2.5 2.5 0 0 1 5 0v2" />
      </svg>
    </span>
  );
}
