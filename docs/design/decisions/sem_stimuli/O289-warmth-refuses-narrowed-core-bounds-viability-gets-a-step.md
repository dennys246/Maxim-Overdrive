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
coordinating session: "agreed with your recommendations on both", for the rulings and again for the step's scope.
Amended in place before merge (3b delta 6 BF6-2, D6-3): the owner, relayed by the coordinating session, 2026-12-27:
"agreed with your recommendations on all four".
- **Route d, fixed in 3b.** A need file could narrow the core store's bounds to the body's own range, and the
  stand-in drove the core across them: [0, 309.76] K with a set point of 311 K broke at tick 64, [309.75, 10,000] K
  with 300 K at tick 2, each a `StoreBoundExceeded` and a rolled-back tick. `Warmth.check` now refuses, at
  registration, a core store whose bounds are not exactly [0, `CORE_TOP_K`], 10,000 K, `core_temperature`'s valid
  range (`sem_stimuli.md` §2.2), as `OUT_OF_RANGE` on `bounds`. Bounds stay physical impossibility only
  (`bodies.md` §8.1); `NeedModule.check` says a module refuses bounds its law can drive past.
- **The viability law's design step** (`docs/plans/checklists.md`, "The viability law"): the later law §8.1 names. It
  defines lethal limits from physiological sources and refuses at registration an effector range beyond cited
  physiological capacity, not one whose held command no body survives. A body pushed past survivable limits, by commands
  held at their extremes, by the world or otherwise, is the law's outcome, never a refusal or a bound (§8.1). The
  shipped ranges reach one: with flow and sweat at their floors and metabolism at its 400 W ceiling, the core
  passes 41 °C in about an hour and holds 82.5 °C from about 111 h (83.18 °C linearised; the author's rerun,
  3b delta 6), and the flow floor, 0, is unsourced (O287). It follows the evaporative cap (O288), so its re-derivation
  of the quanta runs once, on the capped law. It lands before the rows whose values a body plant law writes (today
  `tissue_temperature` and `core_temperature`) join a real NPC: agents part 8, `agents-host`, the first part that does
  (`reviews/agents_audit/audit.md`:111). `held_type` and `held_charged` don't wait. Its cost: part 1's thermal row
  goldens are re-quantized at that step, the kind of bump O288 plans. Until it lands, routes a–c stay Known gaps with
  strict red gates (`an-accepted-warmth-file-can-heat-the-core-past-its-bound`,
  `an-accepted-warmth-file-can-cut-the-core-off-from-the-skin`), and it closes both, with the survivable half of
  `body-rows-quanta-are-set-by-unsurvivable-states`.
