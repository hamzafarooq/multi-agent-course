import { useState } from "react";

export type Question = { q: string; options: string[]; answer: number; why: string };

export default function Check({ questions, lessonSlug }: { questions: Question[]; lessonSlug: string }) {
  const [picked, setPicked] = useState<(number | null)[]>(() => questions.map(() => null));
  const right = picked.filter((p, i) => p === questions[i].answer).length;
  const answered = picked.filter((p) => p !== null).length;

  return (
    <div className="space-y-5">
      {questions.map((qu, qi) => {
        const p = picked[qi];
        return (
          <fieldset key={qi} className="rounded-lg border border-line bg-card p-4">
            <legend className="px-1 text-sm font-semibold text-ink">
              {qi + 1}. {qu.q}
            </legend>
            <div className="mt-2 space-y-2">
              {qu.options.map((opt, oi) => {
                const chosen = p === oi;
                const correct = oi === qu.answer;
                const state =
                  p === null ? "border-line hover:border-accent" : correct ? "border-accent bg-accent-soft" : chosen ? "border-warn" : "border-line opacity-70";
                return (
                  <label key={oi} className={`flex cursor-pointer items-start gap-2 rounded border px-3 py-2 text-sm ${state}`}>
                    <input
                      type="radio"
                      name={`${lessonSlug}-q${qi}`}
                      className="mt-1 accent-[var(--accent)]"
                      checked={chosen}
                      onChange={() => setPicked((prev) => prev.map((v, i) => (i === qi ? oi : v)))}
                    />
                    <span>{opt}</span>
                  </label>
                );
              })}
            </div>
            {p !== null && (
              <p className={`mt-3 text-sm ${p === qu.answer ? "text-accent" : "text-warn"}`} role="status">
                <strong>{p === qu.answer ? "Right." : "Not quite."}</strong> {qu.why}
              </p>
            )}
          </fieldset>
        );
      })}
      {answered === questions.length && (
        <p className="text-sm text-muted">
          {right} of {questions.length} right.
        </p>
      )}
    </div>
  );
}
