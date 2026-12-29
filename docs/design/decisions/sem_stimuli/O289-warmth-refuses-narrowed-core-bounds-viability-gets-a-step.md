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
2026-12-27).** Source: 3b delta 5 (Trust D5-SF1, Physics D5-1, BF5-1); the owner, relayed by the coordinator: "agreed
with your recommendations on both", twice (the rulings, the scope). Amended before merge (relayed likewise, 2026-12-27):
"agreed with your recommendations on all four" (3b delta 6 BF6-2, D6-3); "agreed, cited physiological capacity for the
coupling too" (delta 7 BF7-1); "agreed on every factor of the exchange" (delta 8 P8-1, P8-4); "agreed with your
recommendations on both" (delta 8, the h_c crash).
- **Route d, fixed in 3b.** A need file could narrow the core store's bounds; the stand-in crossed them, raising
  `StoreBoundExceeded` and rolling the tick back (the breaking files: `tests/test_warmth.py`'s refusal cases).
  `Warmth.check` now refuses at registration core bounds other than [0, `CORE_TOP_K`] (10,000 K, `core_temperature`'s
  valid range, `sem_stimuli.md` §2.2). Bounds stay physical impossibility only (`bodies.md` §8.1).
- **The viability law's design step** (`docs/plans/checklists.md`): §8.1's later law. It defines lethal limits from
  physiological sources and refuses at registration an effector range beyond cited physiological capacity, not one whose
  held command no body survives, and a coupling below that capacity: each factor of the core's exchange with the skin,
  wherever its file authors it (passive and blood conductances, skin areas, basal flow, dilation, flow floor), each
  against a cited value; and an h_c below a cited heat-transfer floor (that source the coordinating session's), after
  tissue's solve fix. A body pushed past survivable limits, by held commands, the world or otherwise, is the law's
  outcome, never a refusal or a bound (`bodies.md` §8.1). The shipped ranges reach one: flow and sweat at their floors,
  metabolism at its 400 W ceiling, the core passes 41 °C in about an hour and holds 82.5 °C from about 111 h (83.18 °C
  linearised; the author's rerun, 3b delta 6), and the flow floor, 0, is unsourced (O287). It follows the evaporative
  cap (O288), so re-derives the quanta once. It lands before agents part 8, `agents-host`, where the rows a body plant
  law writes (`tissue_temperature`, `core_temperature`) first join a real NPC (its row in
  `reviews/agents_audit/audit.md` §3). `held_type` and `held_charged` don't wait. Part 1's thermal row goldens are
  re-quantized there, like O288's bump. Until then, routes a–c stay Known gaps with strict red gates
  (`an-accepted-warmth-file-can-heat-the-core-past-its-bound`,
  `an-accepted-warmth-file-can-cut-the-core-off-from-the-skin`), and it closes both, with its part of
  `body-rows-quanta-are-set-by-unsurvivable-states`.
