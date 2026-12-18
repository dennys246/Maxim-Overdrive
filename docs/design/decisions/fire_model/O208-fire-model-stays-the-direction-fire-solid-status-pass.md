---
version: 1
id: O208
slug: fire-model-stays-the-direction-fire-solid-status-pass
title: "`fire_model.md` stays the direction; `fire_solid.md`'s fold gets a reviewer status pass before step 6.0b's code (owner, 2026-12-18)."
date: '2026-12-18'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_model.md
  cell: "header"
---
**`fire_model.md` stays the direction; `fire_solid.md`'s fold gets a reviewer status pass before step 6.0b's code (owner, 2026-12-18).** Source: the author's CS-S6 survey (`reviews/design_acceptance/survey.md`), item 7; the owner: "accept the proposals as written" (2026-12-18, relayed by the coordinating session). This record is the ruling. - **`fire_model.md`** keeps its label, "the direction, not the build spec". `fire_solid.md` §7 assigns its 12 delta BLOCKERs (to `fire_solid.md`, `client_objects.md`, the 6.2 design and the NPC fire note), and no acceptance is due before the 6.2 design. D-N2, D-N3, D-N4, NN7 and `douse` wait on its next revision (trigger: the 6.2 design). - **`fire_solid.md`:** its round-1 fold (`reviews/fire_solid/fold.md`: 16 BLOCKER, 55 SHOULD-FIX, 27 NIT) has 98 rows, all `open`. No reviewer has set one, and no delta ran, yet 6.0a's data was built from it. A fresh session, neither its author nor 6.0b's builder, runs independent reviewer readers over those rows. They set each status (O25), deferring a mechanism to its step. **Step 6.0b does not start until that pass has merged** (`docs/plans/next_steps/6_0b_fuel_objects.md`).
