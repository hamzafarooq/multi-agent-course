import { useEffect, useState } from "react";
import { loadDone, onProgress, setStep } from "../lib/progress";

export default function StepCheck({ id, label }: { id: string; label?: string }) {
  const [on, setOn] = useState(false);
  useEffect(() => {
    setOn(loadDone().has(id));
    return onProgress(() => setOn(loadDone().has(id)));
  }, [id]);
  return (
    <label
      className={`inline-flex cursor-pointer select-none items-center gap-2 rounded border px-2.5 py-1 text-sm ${
        on ? "border-ink bg-ink text-paper" : "border-line text-muted hover:border-ink"
      }`}
    >
      <input
        type="checkbox"
        className="h-4 w-4 accent-[var(--ink)]"
        checked={on}
        onChange={(e) => setStep(id, e.target.checked)}
      />
      {on ? "Done" : (label ?? "Mark done")}
    </label>
  );
}
