import hashlib, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
errors = []


def tracked(pattern):
    out = subprocess.run(["git", "ls-files", pattern], cwd=ROOT, capture_output=True, text=True).stdout
    return [ROOT / p for p in out.splitlines() if "node_modules" not in p]


def file_hash(p):
    b = p.read_bytes()
    if b"\0" not in b[:1024]:
        b = b.replace(b"\r\n", b"\n")
    return hashlib.sha256(b).hexdigest()


for manifest in tracked("**/integrity.json"):
    base = manifest.parent.parent
    for rel, h in json.loads(manifest.read_text())["files"].items():
        f = base / rel
        if not f.is_file():
            errors.append(f"{manifest.relative_to(ROOT)}: {rel} is listed but missing")
        elif file_hash(f) != h:
            errors.append(f"{manifest.relative_to(ROOT)}: {rel} changed; update its hash in the same PR")

allowed = {l.strip() for l in (ROOT / ".github/allowed-clone-urls.txt").read_text().splitlines()
           if l.strip() and not l.startswith("#")}
clone = re.compile(r"git clone\s+(https?://\S+?)(?:\.git)?(?=[\s`)&]|$)")
for md in tracked("*.md"):
    for n, line in enumerate(md.read_text(errors="ignore").splitlines(), 1):
        for url in clone.findall(line):
            if url not in allowed:
                errors.append(f"{md.relative_to(ROOT)}:{n}: clones {url}, which is not in .github/allowed-clone-urls.txt")

for e in errors:
    print("FAIL", e)
print(f"{len(errors)} problem(s)")
sys.exit(1 if errors else 0)
