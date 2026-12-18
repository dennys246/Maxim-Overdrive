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
  cell: §7.3
---
**Step 5b PR (1)'s review: reach from cited data or a Known gap, per-archetype effector defaults, one unit
vocabulary closed over every format, and item types in a module of their own (owner, 2026-12-18).** Source: the
owner, answering four questions from PR (1)'s review round (`reviews/bodies_code/pr1_data/`), each on the author's
recommendation.
- **R1, reach** (Physics B1, Architecture A6). The arm comes from a cited column measured in the sites' standing
  frame, and each lean or crouch number comes from a cited source. Where no source is found, the number stays marked
  `[engineering]` with a Known gap naming it, and the checklist item for O194 R2 stays open. O194 R2 is unchanged.
- **R2, the hand-off** (Bio-faithful SF-1). A need file gives each effector a per-archetype initial value, as it gives
  each store one, so a body's effectors hold a value from `join` until a controller first sets them, and again
  after `agent_failed`. Who regulates is unchanged.
- **R3, units** (Architecture A2, Wire S1 and S2). O176 R1's one vocabulary is closed now. Every unit annotation of
  every format, the wire catalogue's units and the frame quantities' units are held to `fields.UNITS`, and `degC`
  and `C` become `celsius`.
- **R4, item types** (Architecture A3, Wire S5). The item-type formats move to their own module,
  `simcore.core.item_types`, which joins the core's public surface beside `body.spec`. The live item table is world
  state and goes in a module the file gates may not import. §7.3's surface line names `item_types`.
