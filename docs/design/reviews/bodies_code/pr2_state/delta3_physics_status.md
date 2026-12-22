# Physics status check: step 5b PR (2), fold 3 (O252, owner-ordered)

Reader: Physics and resolution lens, fresh. Tree: `tree/` at 29d28b28 (fold a45e3b9c plus the `xs.shape` follow-up).
Inputs: `delta2_physics.md` (B1, S1, S2, N-1, N-2), `fold3_rows.md` (the author's statuses, tested here as claims),
`fold3.diff`. Statuses below are mine, read from the tree and from runs.

## What I read and ran

Read: the fold's diff to `walk.py` (`rest_z`, `support_z`, `walkable`, `supported_at`, `Solids.floor_columns`,
`WalkGrid.build`, `clear`), `body/motion.py` (`_follow`, `_moved`, `_rest`), `body/paths.py::plan`, the new and
changed tests in `test_rest_cross_grid.py` and `test_walk.py`, O252, and the Known gaps
`a-step-down-or-a-spawn-near-a-cell-face-depends-on-the-grid` and `walking-near-a-body-s-width-depends-on-the-grid`.

Ran in `<scratchpad>/review-pr2-fold3/physics-copy` (`simcore.__file__` confirmed from the copy's `src`,
`PYTHONDONTWRITEBYTECODE=1`); probes in `<scratchpad>/review-pr2-fold3/probes/`. Every plant was restored, and
`diff -r src ../tree/src` and `diff -r tests ../tree/tests` came back empty at the end.

- As shipped, `MAXIM_OVERDRIVE_ALL_TIERS=1`: `test_rest_cross_grid`, `test_walk`, `test_walk_cross_grid`,
  `test_bodies`, `test_bodies_guards`, `test_replay`: **204 passed, 2 xfailed** (the shipped strict red gates).
- **Plant B1** (the old start, `range(min(z // d, nz) - 1, …)` in `rest_z`):
  `test_a_body_and_an_item_on_a_floor_top_off_a_cell_face_stand_free_at_every_grid` **2 failed** with all tiers
  (0.47: body blocked at 0.1 m, (600, 2000, 400); 0.43: item not open at 0.05 m, (1000, 2000, 400)). Default tier:
  **1 failed, 1 passed** (0.47 red; 0.43 passes, because its failure is at 0.05 m only).
- **Probe `b1_faces.py`** (B1 and S1 at and near faces):
  - Unit part, a floor whose top is on a face at 400 mm, at 0.2, 0.1 and 0.05 m. Points on the face, 1 mm above,
    1 mm below, mid-cell inside the solid, on the solid cell's bottom face, 1 mm above that, and high in the open
    cell above. `rest_z` and `support_z` both give 400, and re-resting is idempotent: **24/24** as shipped, **12/24
    bad** with the B1 plant (every point inside the solid cell sinks a cell).
  - Scene part, the test's slab with its top at 0.40, 0.401, 0.42, 0.425, 0.43, 0.449, 0.45, 0.451, 0.47, 0.475,
    0.499, 0.50, 0.501, 0.52, 0.525, 0.53 and 0.55 m, each at three grids, spawn and item on the top. As shipped,
    **47 built: in all 47 the body was not blocked, the item was in open space, and `move_to` applied and arrived.**
    The other 4 are refused at construction, all at 0.2 m (0.501 to 0.53), which is N-2's band. With the plant,
    **9 bad**: bodies `blocked` with `no path` at 0.1 m (0.451 to 0.499) and at 0.2 m (0.55), and items inside solids
    at 0.05 m (0.43, 0.449, 0.499, 0.53). As shipped, resting heights differ across grids by at most one cell, the
    authored top's rounding: on a 0.55 m top the body stands at 600, 500 and 550 mm.
- **Plants S2:**
  - Support taken out of `walkable` and of `WalkGrid.build`: `test_a_planned_walk_past_a_crater_never_strands_the_body_in_it`
    **failed** at 0.2 m (lowest 0, back refused `no path`).
  - The step half alone (`_follow` back on `blocked`): **failed** at 0.05 m only (lowest 200).
  - The planning half alone (`WalkGrid.build` and `clear` back on `blocked`): **failed** at 0.2 m (no arrival).
- **Probe `s2_craters.py`**: strikes of 20, 50, 100, 200 and 500 MJ at x = 1.6 to 2.0 m, targets past, beside and
  inside the crater, three grids, **24 runs**. As shipped, the body never went below 400 mm and `move_to` back always
  applied in all 24. Twenty arrived. One stopped short: 200 MJ at 1.6 m at 0.05 m, which stopped at (1678, 2495),
  as the Known gap states. Three, the targets inside the crater, were refused `no path`, correctly. I didn't confirm
  that the weaker strikes opened craters; they show only that a planned walk does no harm.
- **Plant N-1** (the walk cut to 5 ticks in `_walked`): both default-tier cases **failed**, the narrow one on the new
  "crossed past the far edge" assertion (`[(400, 1440), (400, 1440)]`).

## Statuses (delta 2 Physics report)

| Finding | Status (mine) | Evidence |
|---|---|---|
| B1 BLOCKER: `rest_z` skipped the feet's own cell; a body sank into it, stuck at 0.1 m only | **fixed** | `rest_z` starts at `min(z // d, nz - 1)`. `support_z` inherits it, and `floor_columns` (the vectorised twin for planning) does the same. On a face, 1 mm above, 1 mm below, inside and on the bottom face of a solid cell, at 0.2, 0.1 and 0.05 m: 24/24 rest correctly and idempotently. Scene tops from 0.40 to 0.55 m: 47/47 built cases free and walking. The rise is bounded: a body the predicate lets stand has its own cell's top no more than 50 mm above its feet, since a taller cell overlaps the band (z + 50, z + h). The test is a real guard: the old start turns it red. Coverage caveat: in the default tier only the 0.47 m case (body at 0.1 m) guards it, and the 0.43 m case's 0.05 m failure needs `ALL_TIERS`, which the gate sets. |
| S1 SHOULD-FIX: an item rested inside a solid cell | **fixed** | Same line, same test. The item was in open space at every built case of the probe (47/47), and the plant puts it inside a solid at 0.05 m (4 tops) and 0.1 m (4 tops). The 0.43 m assertion goes red under the plant at 0.05 m. |
| S2 SHOULD-FIX: a plan crossed a hole and stranded the body | **fixed** (O252 R1) | The walk grid, pruning's samples, a plan's target and every step along a path now need `walkable`: not blocked, with support no more than 50 mm below the feet. `_moved`'s settle runs `support_z` at the same point, so a path step can drop at most 50 mm, and a 50 mm step is climbable (the band starts at z + 50). The test turns red under each plant (both halves at 0.2 m, the step half alone at 0.05 m, planning alone by no arrival at 0.2 m). Probe: 24/24 never stranded. What remains is recorded: a held `move` still walks off a ledge, and at 0.05 m a plan past the 200 MJ crater stops on its rim where 0.2 and 0.1 m arrive (gap `a-step-down-…`). |
| N-1 NIT: no-drop cases didn't show a crossing | **fixed** | `_walked` returns the final x, and no-drop cases assert it is past the far edge. A stalled walk turns it red (plant above). |
| N-2 NIT: spawns judged on cells, unrecorded | **deferred** (owner ruling O252 R2, as a Known gap; **no trigger**) | The gap `a-step-down-or-a-spawn-near-a-cell-face-depends-on-the-grid` states the band and the grids. Its `closes_at` reads "not scheduled", so there is no trigger; the owner's ruling accepts that, and I record it as the owner's choice, not as a real trigger. Its number is slightly narrow. The gap says "0.11 to 0.14 m above a 0.2 m face". Measured: 0.101 m above (a 0.501 m top) is already refused at 0.2 m, and by the predicate the band runs (0.10, 0.15) m, since 0.55 m builds. The gap is accurate to the 0.01 m steps it was measured in. |

The author's statuses agree with mine on all five; N-2 differs in detail only.

## New defect tripped over

None. Observation (recorded in the Known gap, not new): at 0.05 m the crater test asserted nothing about arrival, so
the rim stop could change silently. The owner has since ordered a strict red gate (delta 3b below).

## Summary for the caller

B1 **fixed**, S1 **fixed**, S2 **fixed** (O252 R1), N-1 **fixed**, N-2 **deferred** by owner ruling O252 R2 as a Known
gap with no trigger (band edges understated by under 10 mm). Nothing is **open**. Every guard the author named turned
red under its plant. Caveat: B1's item half (0.43 m at 0.05 m) and S2's step half are guarded only with all tiers,
which the gate runs.

## Confirmation (delta 3b)

The owner's two rulings, the author's change `confirm.diff` applied on 29d28b28 in `<scratchpad>/review-pr2-fold3/confirm-copy`
(`simcore` confirmed from the copy). Every plant restored; `diff -r src` and the test file against their originals are empty.

- As patched: with all tiers, the two crater tests give **1 passed, 1 xfailed**. In the default tier the gate is skipped
  (the 0.05 m tier switch, as every 0.05 m test here; the gate sets it). Under `--runxfail` the gate fails on
  `assert w.arrived` (`AssertionError`), so the red is the arrival itself.
- Plants: arrival forced (`arrived = True` in `_walk_past_crater`): **XPASS(strict), failed**. The step half out
  (the body drops to 200 mm at 0.05 m): the precondition raises `RuntimeError`, **failed**, not xfailed. On the refactored
  `…never_strands…` test: the planning half out, **failed** at 0.2 m (no arrival); support out of `walkable` and the walk
  grid, **failed** at 0.2 m (lowest 0, back `no path`). Its guards held.
- `spawn_band.py`, floor tops 0.50 to 0.55 m: at 0.2 m, tops 0.501, 0.54 and 0.549 are refused for the spawn and
  0.50, 0.5495 (which rounds to 550 mm) and 0.55 build; 0.1 and 0.05 m build them all. (0.5005 is refused at every
  grid for the item: delta 2's sub-mm rounding quirk, not the band.)

| Point | Status (mine) | Evidence |
|---|---|---|
| (1) The spawn band | **fixed** | "More than 0.10 and less than 0.15 m above a 0.2 m face" matches the predicate and the measurement (spawn heights 501 to 549 mm refused, 500 and 550 built). One NIT: the parenthetical "a 0.501 to 0.53 m floor top" names the measured tops, not the band's edge; 0.549 is refused too. |
| (2) The 0.05 m crater-rim red gate | **deferred** to 5b PR (3) (owner, 2026-12-21; real trigger) | Strict, `raises=AssertionError`; red on the arrival itself; forced arrival XPASSes strict; a failed precondition fails it. The gap's numbers ((2600, 2000, 400) at 0.2 and 0.1 m, (1678, 2495, 400) at 0.05 m, never below 400, back applied) match my `s2_craters.py` run; its `closes_at` names 5b PR (3), and checklists step 5b lists the gate under PR (3). The old test still holds no strand at every grid and arrival at 0.2 and 0.1 m. |

Nothing is open.
