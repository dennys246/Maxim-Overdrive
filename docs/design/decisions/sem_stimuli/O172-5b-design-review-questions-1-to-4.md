---
version: 1
id: O172
slug: 5b-design-review-questions-1-to-4
title: 'Step 5b''s design review, questions 1–4: widen the scope, keep D2, self-state receipts, a `bodies` message (owner, 2026-12-14).'
date: '2026-12-14'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sem_stimuli.md
  cell: §3.1, §6.2
- log: client_rendering
  path: docs/design/client_rendering.md
  cell: §4.1
- log: tile_and_client
  path: docs/design/tile_and_client.md
  cell: §1.3, §6.2
also_in:
- client_rendering
- tile_and_client
wordings:
- log: client_rendering
  ruling: 'Step 5b builds a per-tick binary `bodies` message carrying the bodies tables, in the one protocol bump that adds `i16` and `i32`, with its Godot decoder in the same branch'
- log: tile_and_client
  ruling: 'Step 5b edits the contracts it changes where they are owned (§1.3, §6.2 among them), in place and without growth'
---
**Step 5b's design review, questions 1–4 (owner, 2026-12-14).** Source: the owner accepted, in conversation after PR
#140 merged, the author's four recommendations in `reviews/bodies/README.md` ("Questions for the owner"), in the words
"Q1 widen, Q2 keep D2, Q3 receipts, Q4 bodies message". This record, not the README, is the ruling. Lines marked
*(author's reading)* are the author's, not the owner's.
- **R1, scope (A-B3, Wire B2).** Step 5b's brief widens to the sections that own the contracts 5b changes:
  `boundaries.md` §6.3 and §6.4, `sim_core.md` §2, §9 and §14, `client_rendering.md` §4.1, `tile_and_client.md` §1.3
  and §6.2, and `sem_stimuli.md` §4.1 and §11.1. They are edited in place and do not grow; `bodies.md` links to them
  and does not restate them.
- **R2, need stores (A-B2).** D2 stands: the field registry is code primary. Each need is a registered code module
  whose parameters live in data files; a test-only need is a test-only module registered in the test, not a need
  declared from data.
- **R3, self-state refusals (BF-B2).** The refusals that state the actor's own condition (`hands_full`,
  `empty_handed`, `act_not_offered`, `item_spent`) reach an NPC as receipt kinds. D15's reason, that a
  target-dependent kind is an existence and footprint oracle, covers targets only; this narrows D15's scope and leaves
  its rule for targets standing. *(author's reading:)* a code is self-state only if its outcome depends on nothing the
  actor has not already sensed; `act_not_offered` qualifies only where the act is checked against the held thing,
  never against a thing in the world, and the delta round checks that line.
- **R4, the bodies tables' carrier (C-B2, Wire B1, C-B1).** Step 5b builds a per-tick binary `bodies` message for the
  tables `bodies.md` §7.1 defines, in one protocol version bump that adds the `i16` and `i32` dtypes, with its Godot
  decoder and golden wire fixtures in the same branch. Step 7's `tick` is not waited for, and TP11's typed tables are
  kept.
