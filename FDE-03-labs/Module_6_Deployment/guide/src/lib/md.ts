// Tiny inline formatter for lesson prose: `code`, **bold**, [text](url).
// Input is authored in src/data/lessons.ts; it is escaped first.
export function md(s: string): string {
  const escaped = s
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
  return escaped
    .replace(/`([^`]+)`/g, '<code class="code-inline">$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, '<a class="prose-link" href="$2">$1</a>');
}
