---
version: 1
id: O261
slug: 5b-pr3a-author-rulings-on-the-need-machinery
title: 'Step 5b PR (3a): what the author decided building the need machinery (author, 2026-12-22; R1 to R5 unopposed by the owner).'
date: '2026-12-22'
who: author
owner_section:
- log: sem_stimuli
  path: docs/design/bodies.md
  cell: §8.2
---
**Step 5b PR (3a): what the author decided building the need machinery (author, 2026-12-22; R1 to R5 unopposed by
the owner).** These rulings are the author's. They were sent to the owner through the coordinating session on
2026-12-22. The coordinator recommended recording R1 to R5, and the owner answered "agreed with your
recommendations" (relayed the same day). R6 was not in that list and stands until the owner rules on it.
- **R1, one coupling per plant input.** The registry refuses two couplings that write one plant input. `bodies.md`
  §8.2 doesn't forbid it, but with two writers the input's value would depend on their order. Couplings write plant
  inputs only and read stores only, so a coupling can't read a value another coupling wrote in the same tick.
- **R2, the registry is checkpoint state.** `BodySnapshot` carries the `NeedRegistry`, and `Simulation.restore`
  takes no `needs=`, so a restored run can't take other need parameters than the run it was saved from.
- **R3, the need files are in the registry digest.** The header's `registry` digest covers the assembled fields,
  `INPUTS` and every need and coupling file, written out as plain data. A change to a need's parameters therefore
  refuses an older log at the header's `registry` key. The header gains no key.
- **R4, no wire scale on a site-set store.** A frame's needs row holds one value per actor and store, so a store kept
  per site may not declare `wire_scale` (`BAD_SHAPE`). It is published when a format for per-site rows exists.
- **R5, law names.** A need's law is `need/<need>` and a coupling's is `coupling/<coupling>`. The header's law names
  are identity keys, and identity keys refuse `:`.
- **R6, the applier is a declared writer.** `fields.WRITERS` gains `APPLIER` after `LOADER`, as `boundaries.md` §6.4
  orders them. The applier writes the body store's rows at `join` and `leave` and is the one writer of the held-thing
  rows `held_type` and `held_charged`, which are derived from the item table through `held_rows.pays`, the rule
  `item_spent` uses.
