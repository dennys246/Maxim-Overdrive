---
version: 1
id: O289
slug: warmth-refuses-narrowed-core-bounds-viability-gets-a-step
title: 'Warmth refuses a core store whose bounds are not 0 to 10,000 K; the viability law gets its design step (owner, 2026-12-27).'
date: '2026-12-27'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/bodies.md
  cell: §8.1
---
**Warmth refuses a core store whose bounds are not 0 to 10,000 K; the viability law gets its design step (owner,
2026-12-27).** Source: 5b PR (3b)'s delta round 5 (Trust D5-SF1, Physics D5-1, BF5-1); the owner, relayed by the
coordinating session: "agreed with your recommendations on both", twice (the rulings, the step's scope). Amended in
place before merge (2026-12-27, relayed likewise): "agreed with your recommendations on all four" (3b delta 6 BF6-2,
D6-3); "agreed, cited physiological capacity for the coupling too" (delta 7 BF7-1).
- **Route d, fixed in 3b.** A need file could narrow the core store's bounds to the body's own range, and the stand-in
  drove the core across them: [0, 309.76] K with a set point of 311 K broke at tick 64, [309.75, 10,000] K with 300 K at
  tick 2, each rolling its tick back. `Warmth.check` now refuses at registration core bounds other than [0,
  `CORE_TOP_K`] (10,000 K, `core_temperature`'s valid range, `sem_stimuli.md` §2.2), as `OUT_OF_RANGE` on `bounds`.
  Bounds stay physical impossibility only (§8.1); `NeedModule.check` says a module refuses bounds its law can drive
  past.
- **The viability law's design step** (`docs/plans/checklists.md`): §8.1's later law. It defines lethal limits from
  physiological sources and refuses at registration an effector range beyond cited physiological capacity, not one whose
  held command no body survives, and a coupling below it: the passive conductance, the stand-in's basal flow and
  dilation, and the flow range's floor, each against a cited value. A body pushed past survivable limits, by commands
  held at their extremes, by the world or otherwise, is the law's outcome, never a refusal or a bound (§8.1). The
  shipped ranges reach one: with flow and sweat at their floors and metabolism at its 400 W ceiling, the core passes
  41 °C in about an hour and holds 82.5 °C from about 111 h (83.18 °C linearised; rerun at 3b delta 6), and the flow
  floor, 0, is unsourced (O287). It follows the evaporative cap (O288), so it re-derives the quanta once, on the capped
  law. It lands before agents part 8, `agents-host`, where the rows a body plant law writes (`tissue_temperature`,
  `core_temperature`) first join a real NPC (its row in `reviews/agents_audit/audit.md` §3). `held_type` and
  `held_charged` don't wait. Part 1's thermal row goldens are re-quantized there, like O288's bump. Until then, routes
  a–c stay Known gaps with strict red gates (`an-accepted-warmth-file-can-heat-the-core-past-its-bound`,
  `an-accepted-warmth-file-can-cut-the-core-off-from-the-skin`), and it closes both, with its part of
  `body-rows-quanta-are-set-by-unsurvivable-states`.
