import type { ReactNode } from "react";
import { BLOCKED_BY_LABEL, type PipelineState } from "@/lib/pipeline";
import { StepsToggle } from "./Steps";
import { looksLikeCode } from "./SuggestedQuestions";

/** **bold** inside a line, as React elements (never raw HTML: the text comes from a model). */
function inline(text: string): ReactNode[] {
  return text.split(/(\*\*[^*]+\*\*)/g).map((part, i) =>
    part.startsWith("**") && part.endsWith("**") && part.length > 4 ? (
      <strong key={i} className="font-semibold">{part.slice(2, -2)}</strong>
    ) : (
      part
    ),
  );
}

/** The little Markdown the support agent writes: paragraphs, "- " bullet lists and **bold**. */
function AgentText({ text }: { text: string }) {
  const blocks: ReactNode[] = [];
  let items: string[] = [];
  const flush = () => {
    if (items.length) {
      blocks.push(
        <ul key={blocks.length} className="my-2 list-disc space-y-1 pl-5 marker:text-muted">
          {items.map((item, i) => (
            <li key={i}>{inline(item)}</li>
          ))}
        </ul>,
      );
      items = [];
    }
  };
  for (const line of text.split("\n")) {
    const bullet = line.match(/^\s*[-*]\s+(.*)$/);
    if (bullet) {
      items.push(bullet[1]);
    } else {
      flush();
      if (line.trim()) blocks.push(<p key={blocks.length} className="my-2 first:mt-0 last:mb-0">{inline(line)}</p>);
    }
  }
  flush();
  return <>{blocks}</>;
}

export type ChatMessage = {
  id: string;
  role: "user" | "agent" | "notice";
  text: string;
  blocked?: boolean;
  blockedBy?: string | null;
  pipeline?: PipelineState; // the steps behind this answer, shown behind a toggle
};

export default function Message({ message }: { message: ChatMessage }) {
  if (message.role === "user") {
    return (
      <li className="flex justify-end">
        <div className={`max-w-[85%] whitespace-pre-wrap break-words rounded-3xl bg-wash px-4 py-2.5 text-ink ${looksLikeCode(message.text) ? "font-mono text-sm" : ""}`}>
          <span className="sr-only">You: </span>
          {message.text}
        </div>
      </li>
    );
  }

  if (message.role === "notice") {
    return (
      <li className="text-center text-sm text-muted">
        <p>{message.text}</p>
      </li>
    );
  }

  const by = message.blocked && message.blockedBy ? BLOCKED_BY_LABEL[message.blockedBy] ?? message.blockedBy : null;
  return (
    <li className="break-words leading-relaxed text-ink">
      {message.blocked && (
        <p className="mb-1.5 font-mono text-[11px] uppercase tracking-wider text-accent-ink">
          {by ? `Stopped by the ${by}` : "Stopped"}
        </p>
      )}
      <div className={message.blocked ? "text-ink-2" : undefined}>
        <span className="sr-only">{message.blocked ? "Support desk (blocked): " : "Support desk: "}</span>
        <AgentText text={message.text} />
      </div>
      {message.pipeline && <StepsToggle state={message.pipeline} />}
    </li>
  );
}
