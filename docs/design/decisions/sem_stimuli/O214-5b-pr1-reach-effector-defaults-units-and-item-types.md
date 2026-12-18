---
version: 1
id: O214
slug: 5b-pr1-reach-effector-defaults-units-and-item-types
title: 'Step 5b PR (1)''s review: reach from cited data or a Known gap, per-archetype effector defaults, one unit vocabulary closed over every format, and item types in a module of their own (owner, 2026-12-18).'
date: '2026-12-18'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sem_stimuli.md
  cell: §7.3, and bodies.md §8.2 (R2)
---
**Step 5b PR (1)'s review: reach from cited data or a Known gap, per-archetype effector defaults, one unit
vocabulary closed over every format, and item types in a module of their own (owner, 2026-12-18).** Source: the
owner, answering PR (1)'s review round (`reviews/bodies_code/pr1_data/`, R1–R4) and its delta (R5–R9), each on the
author's recommendation.
- **R1, reach** (Physics B1, Architecture A6). The arm comes from a cited column in the sites' standing frame, and
  each lean or crouch number from a cited source; an uncited one stays `[engineering]` with a Known gap, and O194
  R2's checklist item stays open.
- **R2, the hand-off** (Bio-faithful SF-1). A need file gives each effector a per-archetype initial, as each store
  has, held from `join` until a controller first sets it, and again after `agent_failed`. Who regulates is unchanged.
- **R3, units** (Architecture A2, Wire S1, S2). O176 R1's vocabulary is closed: every format's unit annotations, the
  wire catalogue's and the frame quantities' are held to `fields.UNITS`; `C` becomes `celsius`.
- **R4, item types** (Architecture A3, Wire S5). The item-type formats get their own module, `item_types`, on the
  core's public surface; the live item table is world state, in a module the file gates may not import.
- **R5** (Architecture delta D1). Renaming the temperature field's `degC` moves the log header's registry digest and
  would refuse every recorded log a PR early, so it waits for PR (2) (O201 R4), under a `TEMPORARY` marker.
- **R6** (the no-facade scan). Two surface modules: `body.spec` (archetype, body instance) and `body.need_files`
  (need and coupling files); §7.3 names both.
- **R7** (Wire delta W2). `flag` stays, for two-valued quantities.
- **R8** (Physics delta S1). The one-sphere envelope's overhead and backward excess ships as the Known gap; PR (2),
  which builds the grab, rules the shape.
- **R9** (Physics delta S2). The cylinder is unchanged; each arm segment's outer face is on it, and the overlap with
  the trunk is in the Known gap.
