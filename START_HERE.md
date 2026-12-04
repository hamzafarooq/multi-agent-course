# Start here

Read this once, before your first assignment. It applies to every assignment in the course, the
final project and the voice workshop alike, and it answers the three questions everyone hits
in week one: *which of these files do I actually read, what am I supposed to decide for myself,
and how do I start the build with Claude Code?*

Assignment 2A ships the full set of files below. They look redundant. They aren't — each one
exists because a different reader needs it, and two of those readers are not you.
**Assignment 3 is lighter:** a README and a starter, and you hand in a Loom video and your eval
report (see its README).

---

## The files, and who reads them

*This section and the next two are for Assignment 2A. Assignment 3 has no PRD, SPEC or
DESIGN.md: read its README, then skip to [Driving a coding agent through the build](#driving-a-coding-agent-through-the-build).*

| File | Who reads it | What it is |
|---|---|---|
| `README.md` | **You**, first | The map. What you're building, in what order, and how you prove it. Start here, always. |
| `PRD.md` | **You**, second | What the product *is* and the rules that decide your grade. Product, not implementation. |
| `TECHNICAL.md` | **You**, while building | The build guide — architecture, commands, checklists, the failures that cost people days. |
| `DESIGN.template.md` | **You**, before writing code | Copy to `DESIGN.md` and answer it. This is the part that is genuinely yours. It is graded. |
| `AGENTS.md` | **Your coding agent** | The non-negotiables. Short, blunt, written for a machine. |
| `SPEC.md` | **Your coding agent** | Every requirement stated explicitly, so an agent can build without guessing. |

You *can* read `SPEC.md` and `AGENTS.md` — nothing is hidden. But they are written to be
unambiguous rather than readable. If you're trying to understand the assignment, the README
and the PRD are the ones written for a human.

## The one rule that resolves every conflict (2A)

**`SPEC.md` is the contract. `DESIGN.md` is your reasoning about how you'll satisfy it.**

Where they disagree, the SPEC wins — and your DESIGN should change. You are never expected to
invent requirements that the SPEC already fixes, and you are never graded for restating them.
The SPEC says *what must be true*. Your design says *how you'll make it true, and what you gave
up to do it.*

So: your `DESIGN.md` does **not** need to be complete enough for an agent to build from. That's
the SPEC's job. Yours is the thinking — the parts a spec can't fix for you.

## What's actually yours to decide (2A)

The scaffolding is deliberately heavy. Contracts, gates and budgets are fixed so that everyone
is graded on the same thing. What's left open is the part that transfers:

- **Which components exist, and what each is the only one allowed to do.**
- **How they talk, and what happens to an in-flight request when one is down.**
- **What state is authoritative and what is a cache you could delete.**
- **The trade-offs** — decisions a reasonable engineer would have made differently.

If you find yourself agonising over a choice the SPEC already made, stop and re-read the SPEC.
If you find yourself with no choices at all, you're probably not looking at the design layer yet.

---

## Driving a coding agent through the build

This course assumes you build with Claude Code. If you haven't used it to write real code
before, do one of the [`Starter_Projects/`](Starter_Projects/README.md) first — a couple of
hours there will save you a day here.

The loop that works. Steps 2, 3 and 5 name 2A's files; **on Assignment 3** the loop is: finish one
TODO, run `python agent.py "…"`, then `python run_questions.py`, and read what came back.

**1. Read it yourself before the agent does.** Skim the README and the PRD with your own eyes.
You cannot supervise a build you don't understand, and every one of these assignments is a
reading assignment first.

**2. Point the agent at its files, not yours** (2A).

```
Read AGENTS.md and SPEC.md. Then read the contract in packages/contract/ (or src/).
Summarise what I'm building in ten lines, and list anything the spec leaves undecided.
```

That last clause is the useful one. What comes back is your design surface.

**3. Write DESIGN.md by argument, not dictation** (2A). Use the agent as a sparring partner — the
`grill-me` skill exists for exactly this. Make it interrogate your choices before you commit to
them. Write the answers in your own words; a design doc that reads like generated text is
graded as one.

**4. Build one vertical slice at a time.** Not "implement the backend". One route, one tool,
one pipeline stage — then run it. The README's build order is sequenced so each step is
provable on its own.

**5. Run the gates constantly, not at the end** (2A; on Assignment 3, `run_questions.py`).

```bash
node eval/eval.mjs       # or the assignment's equivalent
```

The gates are not a final exam. They're your feedback loop, and they're the same ones the
grader runs.

**6. When something tiny looks arbitrary, ask why.** The nine rules in
[`modules/Module_1_Agent_Foundations_Harness_System_Design/reference/harness-principles.md`](modules/Module_1_Agent_Foundations_Harness_System_Design/reference/harness-principles.md)
cover most of them. Instructions like *"flush after every
token"* are small on purpose and load-bearing anyway — that one is the difference between a
streaming product and a batch one wearing a streaming costume. If a rule looks pointless, ask
your agent to explain what breaks without it. That question is where most of the learning in
this course actually lives.

## What "done" means

Done is not "it runs." Done is: your eval came from a real run, the video shows the thing
working, and you can explain every decision without looking anything up. For 2A that means the
gates pass against your **deployed** app and the numbers sit on your `/evals` page; for
Assignment 3, your `run_questions.py` report meets the targets in its README.

See [`SUBMISSION.md`](SUBMISSION.md) for what you hand in.

---

## If you're stuck at the start

That feeling of *"I've read all the files and still don't know where to put my hands"* is
common, and it's usually one of three things:

| It feels like | It's actually | Do this |
|---|---|---|
| "I don't know this stack" | A tooling gap, not a design gap | Run the app first, break it, read the provided code for the *one* path that already works end to end. Mirror it. |
| "I don't know what my design should say" | You're trying to write the SPEC again | Re-read the section above. Design = components, responsibilities, communication, state, trade-offs. |
| "I don't know how to start with the agent" | No entry command | 2A: use the prompt in step 2 above, verbatim. Assignment 3: ask Claude Code to read the Assignment 3 README and the starter's `agent.py`, then summarise the three TODOs. |

Still stuck after an hour: ask in the cohort channel with what you tried. That's what it's for.
