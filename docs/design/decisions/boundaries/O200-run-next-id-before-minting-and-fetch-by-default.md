---
version: 1
id: O200
slug: run-next-id-before-minting-and-fetch-by-default
title: 'The id-claim tool''s four questions: run next-id before minting, fetch by default, no staleness cutoff, `OD-` collisions left to the merge (owner, 2026-12-17).'
date: '2026-12-17'
who: owner
owner_section: []
amends:
- O177
---
**The id-claim tool's four questions: run next-id before minting, fetch by default, no staleness cutoff, `OD-`
collisions left to the merge (owner, 2026-12-17).** Source: #167 asked them, the coordinator recommended an answer to
each, and the owner accepted all four ("yes to all four of your recommendations"). This record is the ruling.
- **Q1, the rule.** Right before minting a record id, a session runs `scripts/records.py next-id <counter>`, and it
  writes the record's file right after; a stub counts. An id held only by a message isn't held: on 2026-12-17 slice 2
  held O199 and lesson number 78 by message, and `next-id` reported both as free. This amends O177 Q9's "after
  `git fetch origin` and a check of every open branch with `git ls-tree`". It is stated in `records_layout.md` §5, the
  rule's one owner, to which CLAUDE.md's "A record id names one record" points (placement: the author's, at the
  coordinator's direction under one owner per contract).
- **Q2, fetch by default.** `claimed` and `next-id` fetch `origin` first; `--no-fetch` reads it as last fetched.
- **Q3, no staleness cutoff.** Each holder keeps its date in the report, and none is dropped for its age. The
  worktree whose stale drafts collide on this machine (`.worktrees/rulings-draft`) is the owner's to look at.
- **Q4, `OD-` collisions stay deferred.** A roadmap item is held by its id alone. Two branches adding one id meet in
  one file at the merge, where `lint_ids.check_roadmap_ids` refuses the second.
