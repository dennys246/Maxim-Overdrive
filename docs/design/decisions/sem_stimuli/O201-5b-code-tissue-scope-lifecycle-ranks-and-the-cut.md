---
version: 1
id: O201
slug: 5b-code-tissue-scope-lifecycle-ranks-and-the-cut
title: 'Step 5b''s code: one skin node per point over the column''s depths in 5b, ranks for the lifecycle records, and the step cut into four PRs (owner, 2026-12-17).'
date: '2026-12-17'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sem_stimuli.md
  cell: §3.1, §11.1
- log: boundaries
  path: docs/design/boundaries.md
  cell: §6.2
also_in:
- boundaries
---
**Step 5b's code: one skin node per point over the column's depths in 5b, ranks for the lifecycle records, and the
step cut into four PRs (owner, 2026-12-17).** Source: the owner, on the author's recommendations, twice: "no one else
is on it, go with your recommendations", then, after the owner-section review (`reviews/bodies_code/owner_sections/`),
"yes, go with your recommendations", which replaced the first's ranks and cut. This record states the result.
- **R1, tissue scope.** 5b builds one skin node per point (`tissue.py`), its convection, evaporation and radiation to
  the ambient and from a point source (`irradiance.py`, no occlusion), the core node and warmth's plant and stand-in.
  The other laws stay with `tissue_temperature`, in the checklist's order.
- **R2, depth** (BF-1). Each 5b node spans its column's declared depths, so the core keeps its capacity when the
  three-layer column splits that volume, a recorded break (`sim_core.md` §12). The slower surface until then is a
  Known gap with its number.
- **R3, lifecycle records.** `kind_rank`: `join` 0, `agent_ready` 1, `agent_failed` 2, `leave` 3. Lifecycle lines
  are keyed as `join` is with the joined `actor_id`, unstamped, at most one per kind, actor and tick, carry
  `npcs_and_sem.md` §6.6's `npc` (the `body_key`), and are in digest member 5.
- **R4, the cut,** each PR one review round and one delta:
  (1) data and loaders, no world change: units, item numbers, item types, archetypes, the body instance, need and
  coupling files, `body/spec.py` with `body-protected`;
  (2) world state and every format's shape, about 4,500 lines (twice O113's bar, one unit): the store, items, `join`,
  `leave`, lifecycle kinds, motion, A\*, postures, gaze, appearance, held acts, `kindle`'s interim deposit, `regulate`
  refused `no_regulation`, efference copy, the bridge's `ignite` and `extinguish` gone, intent log v2, record v1,
  vocabulary v1, `sha256/raw-2` with members 6, 7 and 9 filled, the checkpoint, header, scene v2, `actions.yaml`'s
  next version, the `v2/` golden;
  (3) needs and body physics, values only: the registry, warmth, R1's laws, O195's store token, `body-layers`, the
  held-thing rows, couplings; a field it adds moves the header's `registry` digest, so older logs are refused by name;
  (4) the wire: the `bodies` message at protocol 1 with the pilots' `i32`, its Godot decoder and goldens.
- **R5.** No other session is attached to `phase1/bodies`.
