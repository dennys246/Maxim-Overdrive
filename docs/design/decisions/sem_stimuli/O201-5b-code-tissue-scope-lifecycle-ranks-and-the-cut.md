---
version: 1
id: O201
slug: 5b-code-tissue-scope-lifecycle-ranks-and-the-cut
title: 'Step 5b''s code: one skin node per point in 5b, ranks for the lifecycle records, and the step cut into five PRs (owner, 2026-12-17).'
date: '2026-12-17'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sem_stimuli.md
  cell: §11.1
- log: boundaries
  path: docs/design/boundaries.md
  cell: §6.2
also_in:
- boundaries
---
**Step 5b's code: one skin node per point in 5b, ranks for the lifecycle records, and the step cut into five PRs
(owner, 2026-12-17).** Source: the owner, in conversation with step 5b's code session, on the author's four
questions: "no one else is on it, go with your recommendations". The author's recommendations, accepted as written:
- **R1, tissue scope.** `sem_stimuli.md` §11.1 put the laws, the plant and the stand-in with `tissue_temperature`,
  while `bodies.md` §8.2 and checklist "Step 5b" put per-point exchange, radiation and warmth's stand-in in 5b. 5b
  builds one skin node per point (the two-node system `bodies.md` §11's bar tests), its convection and radiation
  against the fixed ambient and a point source, the core node with its metabolic source, and warmth's stand-in. The
  three-layer column, contact, occlusion and the refresh schedule stay with `tissue_temperature`. §11.1 says so.
- **R2, lifecycle records.** `agent_ready` and `agent_failed` (O177) take `kind_rank` 2 and 3, after `join` and
  `leave` and before `time`, keyed as `join` is, `(apply_tick, kind_rank, 0, actor_id, 0)`, each carrying the NPC's
  `body_key` (`npcs_and_sem.md` §6.6's `npc`). `boundaries.md` §6.2 says so.
- **R3, the cut,** one branch and one review round each, in order: (1) data and loaders, no world change; (2) world
  state with the log unchanged (bodies, items, `join` and `leave` as core records, motion, walk grids and A\*,
  postures, gaze, appearance, held things and their acts, `kindle`'s interim deposit, the new refusal codes);
  (3) every format's shape, each moved once (intent log v2, record v1, vocabulary v1, the lifecycle record kinds,
  digest `sha256/raw-2` with members reserved, checkpoint, header, scene v2, `actions.yaml` v2, the `v2/` golden);
  (4) needs and body physics, filling those members; (5) the wire at protocol 1 with its Godot decoder and goldens.
  The sizes were estimates against merged PRs, about 9,000 to 10,000 lines in all.
- **Said plainly:** between (2) and (3), body and item state is in neither the tick digest nor the checkpoint, and
  the v1 log refuses the new kinds, so no logged replay can carry a body. (2) marks each site as a scheduled
  band-aid that (3) removes, and asks that (3) merge straight after it.
- **R4.** No other session is attached to `phase1/bodies`.
