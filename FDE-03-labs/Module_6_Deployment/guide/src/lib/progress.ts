// Per-reader progress, kept in this browser only. Every access is guarded:
// storage can be blocked (private windows, previews), and the page must
// still work, so an in-memory copy is used as a fallback.
const KEY = "m6-deploy-progress-v1";
const EVENT = "m6-deploy-progress";
let memory = new Set<string>();

export function loadDone(): Set<string> {
  try {
    const raw = window.localStorage.getItem(KEY);
    const arr: unknown = raw ? JSON.parse(raw) : [];
    if (Array.isArray(arr)) {
      memory = new Set(arr.filter((x): x is string => typeof x === "string"));
    }
  } catch {
    /* storage unavailable: keep the in-memory copy */
  }
  return new Set(memory);
}

function save(done: Set<string>) {
  memory = new Set(done);
  try {
    window.localStorage.setItem(KEY, JSON.stringify([...done]));
  } catch {
    /* ignore */
  }
  window.dispatchEvent(new Event(EVENT));
}

export function setStep(id: string, on: boolean) {
  const done = loadDone();
  if (on) done.add(id);
  else done.delete(id);
  save(done);
}

export function resetProgress() {
  save(new Set());
}

export function onProgress(fn: () => void): () => void {
  const handler = () => fn();
  window.addEventListener(EVENT, handler);
  window.addEventListener("storage", handler);
  return () => {
    window.removeEventListener(EVENT, handler);
    window.removeEventListener("storage", handler);
  };
}
