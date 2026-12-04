import { readFileSync } from "node:fs";
import { execSync } from "node:child_process";
import { pathToRegexp } from "path-to-regexp";

const files = execSync("git ls-files '**/vercel.json' vercel.json", { encoding: "utf8" })
  .split("\n").filter((f) => f && !f.includes("node_modules"));
let bad = 0;
for (const f of files) {
  let cfg;
  try { cfg = JSON.parse(readFileSync(f, "utf8")); }
  catch (e) { console.log(`FAIL ${f}: not valid JSON (${e.message})`); bad++; continue; }
  for (const key of ["headers", "redirects", "rewrites", "routes"]) {
    (cfg[key] || []).forEach((r, i) => {
      const src = r.source ?? r.src;
      if (key === "routes" || !src) return;
      try { pathToRegexp(src); }
      catch (e) { console.log(`FAIL ${f}: ${key}[${i}] source "${src}": ${e.message}`); bad++; }
    });
  }
}
console.log(`${files.length} vercel.json checked, ${bad} problem(s)`);
process.exit(bad ? 1 : 0);
