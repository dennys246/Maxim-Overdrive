# The id-claim step's review

This review covers `phase1/id-claim` against `origin/main`. The coordinator's brief: a `records.py` command that
reports the next free id per series by reading `origin/main`, every branch, and every worktree's staged and
uncommitted records, and names who holds each id, because three ids collided on 2026-12-17 (O194, O195, O196), each
involving an id committed on a local, unpushed branch in another worktree. O177's "a check of every open branch" was
done by hand, against `origin` alone.

## Lenses

Executor, Architecture, Wire integrity, and Concurrency and lanes: the command reads other sessions' worktrees,
which must stay theirs. Each reads independently; the reports are kept here verbatim, one file per lens and round.

## The stop rule (written before round 1)

- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call: fixed in a fold or left, and recorded here with its reviewer's trigger either way.
- Reviewers, not the author, set each finding's status (O25).

## What the author flags for the reviewers

- **The rule isn't changed.** Making "run `next-id` before minting" the rule amends O177 or CLAUDE.md, which is the
  owner's ruling; the PR proposes it and this branch doesn't write it.
- **The race it can't close.** Two sessions running `next-id` at once both get the same answer. The command narrows
  the window from "until someone looks at every branch" to "between the run and the commit", and the generated index
  conflict (records_layout §5) still detects what slips through.
- **Remote branches are as last fetched.** `--fetch` refreshes them; the command never fetches unasked. (Superseded
  by O200: it fetches by default, and `--no-fetch` reads them as last fetched.)
- **It reports `.worktrees/rulings-draft`**, a detached worktree whose uncommitted drafts reuse ids main holds under
  other slugs. That's someone's work in progress; this branch doesn't touch it.
