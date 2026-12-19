// "What you should see" pictures: one per step, drawn as a VS Code window. This guide has none yet;
// add an entry keyed by step id to show one. The folder tree is cumulative across steps.

import type { ReplayEvent } from "../components/TerminalReplay";

export type ScreenLine = { t: ReplayEvent["t"]; text: string };
export type Screen = {
  adds?: string[];
  open?: { file: string; lines: string[] };
  terminal: ScreenLine[];
};

export const screens: Record<string, Screen> = {};

export type TreeRow = {
  name: string;
  depth: number;
  dir: boolean;
  open: boolean;
  state: "added" | null;
};

type Node = { name: string; path: string; dir: boolean; children: Map<string, Node> };

function sortNodes(a: Node, b: Node) {
  if (a.dir !== b.dir) return a.dir ? -1 : 1;
  const x = a.name.toLowerCase();
  const y = b.name.toLowerCase();
  return x < y ? -1 : x > y ? 1 : 0;
}

/** Folder tree rows for a snapshot. Folders open only where something is new. */
export function treeRows(paths: string[], added: Set<string>): TreeRow[] {
  const root: Node = { name: "", path: "", dir: true, children: new Map() };
  for (const p of paths) {
    const isDir = p.endsWith("/");
    const parts = p.replace(/\/$/, "").split("/");
    let node = root;
    parts.forEach((part, i) => {
      const last = i === parts.length - 1;
      const path = parts.slice(0, i + 1).join("/") + (last && !isDir ? "" : "/");
      if (!node.children.has(part)) {
        node.children.set(part, { name: part, path, dir: !last || isDir, children: new Map() });
      }
      node = node.children.get(part)!;
    });
  }
  const changed = (n: Node): boolean => added.has(n.path) || [...n.children.values()].some(changed);
  const rows: TreeRow[] = [];
  const walk = (n: Node, depth: number) => {
    for (const c of [...n.children.values()].sort(sortNodes)) {
      const open = c.dir && c.children.size > 0 && changed(c);
      const state = added.has(c.path) ? "added" : null;
      rows.push({ name: c.name, depth, dir: c.dir, open, state });
      if (open) walk(c, depth + 1);
    }
  };
  walk(root, 0);
  return rows;
}

/** Cumulative snapshot of the project after each step, in guide order. */
export function snapshots(stepIds: string[]) {
  const all = new Set<string>();
  const out: Record<string, { rows: TreeRow[]; screen: Screen }> = {};
  for (const id of stepIds) {
    const screen = screens[id];
    if (!screen) continue;
    for (const p of screen.adds ?? []) all.add(p);
    const added = new Set(screen.adds ?? []);
    out[id] = { rows: treeRows([...all], added), screen };
  }
  return out;
}
