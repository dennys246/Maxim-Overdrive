---
version: 1
id: O152
slug: step-6c-review-rulings-the-world-is-bound-to-its-documents
title: 'Step 6c''s review rulings (owner, 2026-12-07): a world is built from its documents, the header''s world part loses the SEM slots and the engine, the writer enforces the log''s budgets, and the replay golden is recorded on CI''s Linux image.'
date: '2026-12-07'
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §6.3
amends:
- O123
---
**Step 6c's review rulings (owner, 2026-12-07): a world is built from its documents, the header's world part loses
the SEM slots and the engine, the writer enforces the log's budgets, and the replay golden is recorded on CI's Linux
image.** Each answers a round-1 finding in `docs/design/reviews/intent_log/`. (1) **A new `simcore/core/inputs.py`**
(the Executor and Architecture BLOCKER): `Simulation.from_documents` reads each document by its format, judges the
fuel tables together and keeps their identity, and `restore` given the run's documents refuses a material table or
action limits other than the checkpoint's. A header can't name documents its world wasn't built from. (2) **Move both
out** (Architecture A4, Bio-faithful BF1): the engine version leaves the world part, since the engine's commit is
environment, and the SEM slots are reported, never refused, so a replay isn't refused over slots no v0 world fills.
This amends O123's list. (3) **The writer enforces both budgets** (Wire S1, S4): each line round-trips through its
reader within 1 MiB, and a tick that could take the log past 64 MiB is refused before anything is logged, with the
reader's time on a hostile file recorded as a known gap. (4) **Record on CI's Linux image** (Determinism): the golden
is recorded in ubuntu:24.04 (linux/amd64) on the locked stack, and its digests are asserted wherever every bit entry
matches the recording; CI's Linux job requires the image's entries to match. (5) **`refusal.codes` keeps its
threshold of 8** in `contracts.md`.
