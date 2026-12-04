# Releasing course material

For staff. Every assignment, lab and starter project goes through this before students see
it, and again after any fix a student reports. Students who hit a broken step lose an
evening; this costs about 30 minutes.

## Before release

1. **Dry run.** In Claude Code, from this repo:
   `Use the student-dry-run agent on <folder> (branch <branch>)`.
   It follows the README word for word from a fresh clone and returns `SHIP` or `FIX FIRST`.
   Fix every BLOCKER and CONFUSING item, then run it again.
2. **Hamza reviews the report** and signs off in the PR: `Dry run: SHIP, reviewed`.
3. **The release checks pass** (GitHub Actions, on every PR):
   - every `integrity.json` matches its files,
   - every `vercel.json` source pattern is one Vercel accepts,
   - no README tells students to clone a repo outside `.github/allowed-clone-urls.txt`.
4. **Names agree everywhere:** the module number and title, the assignment number and part,
   and the due point read the same in the folder's README, `FDE-03-assignments/README.md`,
   the course `README.md`, `CLAUDE.md`, the deck and the companion page.

## When a student reports a problem

A fix is done when all three are in the PR description:

1. **Root cause** in one line (not the symptom).
2. **Sweep:** the search you ran for the same mistake elsewhere, and what it found.
3. **A check** that would have caught it, added to `.github/scripts/` if one doesn't cover it.

Then post the PR link in the student's thread, and re-run the dry run on that folder.

## Copied-in kits

A kit from another repo (Sprint Zero, for example) keeps a credit line, but its setup steps
must point at our copy. Never tell students to clone the original.
