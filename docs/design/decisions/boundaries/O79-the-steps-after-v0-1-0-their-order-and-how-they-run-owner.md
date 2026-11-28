---
version: 1
id: O79
slug: the-steps-after-v0-1-0-their-order-and-how-they-run-owner
title: The steps after `v0.1.0`, their order and how they run (owner, 2026-11-23; parts 3 to 5 after round 1 of this PR's review, A1, A6, A11).
date: '2026-11-23'
legacy:
  rows:
  - log: boundaries
    position: 42
who: owner
owner_section: []
---
**The steps after `v0.1.0`, their order and how they run (owner, 2026-11-23; parts 3 to 5 after round 1 of this PR's review, A1, A6, A11).** (1) First, step 1a, the records-layout design fold. Two steps, 2 (`phase1/drift-and-lock`) and 3 (`phase3/upstream-sync`), may run beside it. Then step 4, the records build and migration, which runs alone: no other step, and no recurring trigger (O77's reconciliation, O78's repeat), runs while step 4 is open. A trigger that falls while step 4 is open runs when step 4 merges, and step 4's hand-off lists any that fell (delta review AD3). Then step 5, slice week 4. Then step 6, step 5a's PR 4b. This replaces the roadmap's old trigger, which had records-layout run as the only active session. (2) Step 2 owns the roadmap rows OD-I1, OD-I3, OD-I5, OD-I6 and OD-I7 until it merges, and step 3 leaves them alone. (3) The three steps that run together take reserved ids. Step 2 takes lesson number 41 and B49 to B51. Step 3 takes lesson number 42 and B52 to B54. Step 1a takes lesson number 43 and up and B55 and up, and records its rulings in a decision log of its own, `docs/design/decisions/records_layout.md`. Steps 2 and 3 record their owner rulings in decision logs of their own, `docs/design/decisions/drift_and_lock.md` (ids `DK…`) and `docs/design/decisions/upstream_sync.md` (ids `UP…`) (delta review AD1). A step releases an unused reservation in its PR. The reservations hold for each step's first run only; a rerun (O77, O78) takes the ids the owner names when starting it, and without them it writes no record id (delta review ED2). (4) Each step's brief is committed at `docs/plans/next_steps/` and is the one owner of its exit test; the roadmap links to it. A session ends when its PR is handed to the owner. If `main` moves after that, the owner resumes the session, or starts a fresh one from the same brief, to merge `main` in and gate again. (5) The owner starts the next planning session when step 5 merges. It writes step 6's brief and assigns steps 5b to 9.
