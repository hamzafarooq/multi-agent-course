"""Run your graded questions and write a report you mark by hand.

    python run_questions.py                 # every question in questions.json
    python run_questions.py q03 q07         # just these

Writes reports/run-<time>.json (every step) and reports/run-<time>.md (a table to mark).
Fill the "Correct?" and "Right moment?" columns yourself, against your expected answers.
"""

import asyncio
import json
import os
import sys
import time

from agent import ask, tracing

HERE = os.path.dirname(os.path.abspath(__file__))


async def main(ids):
    path = os.path.join(HERE, "questions.json")
    if not os.path.exists(path):
        sys.exit("No questions.json yet: run `cp questions.example.json questions.json`, then write your own.")
    questions = json.load(open(path))
    questions = [q for q in questions if not ids or q["id"] in ids]
    results = []
    for q in questions:
        print(f"{q['id']}: {q['question']}")
        r = await ask(q["question"])
        results.append({**q, **r})
        print(f"   {r['status']} · tools: {', '.join(s['tool'] for s in r['steps']) or 'none'}")

    os.makedirs(os.path.join(HERE, "reports"), exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M")
    base = os.path.join(HERE, "reports", f"run-{stamp}")
    json.dump(results, open(base + ".json", "w"), indent=2)
    clean = lambda s: " ".join(str(s).split()).replace("|", "\\|")
    rows = [f"| {r['id']} | {r['source']} | {clean(r['question'])} | {clean(r['expected'])} | {clean(r['answer'])} | "
            f"{', '.join(s['tool'] for s in r['steps'])} | {r['status']}: {clean(r['reason'])} |  |  |" for r in results]
    head = ("| id | source | question | expected | answer | tools | status | Correct? | Right moment? |\n"
            "|---|---|---|---|---|---|---|---|---|")
    open(base + ".md", "w").write(f"# Run {stamp}\n\n{head}\n" + "\n".join(rows) + "\n")
    print(f"\nWrote {base}.md and .json")


if __name__ == "__main__":
    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit("Set OPENAI_API_KEY in .env (copy .env.example to .env first).")
    tracing()
    asyncio.run(main(sys.argv[1:]))
