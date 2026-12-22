# Physics and resolution review: step 5b PR (2), world state and formats

Reader: Physics and resolution lens (`docs/code_review.md`, "The situational lenses"). Tree: `tree/` at f55bfbbc.

## What I read and ran

Read: `src/simcore/core/kindle.py`, `body/held.py`, `walk.py`, `body/motion.py`, `body/paths.py`, `body/world.py`
(`Navigation`, `solids_of`), `simulation.py` (`step`, `_run`), `exposure.py`, `deposit.py` (unchanged, but kindle's
deposit runs through it), `scene.py` (painting rule, `footprint_of`), `item_types.py`, `content/items/torch.yaml`,
`content/bodies/human.yaml` (postures), `data/world/actions.yaml`; `tile_and_client.md` §2.3, §3.2, §6;
`bodies.md` §3.2, §5.2, §11; `torch_pilot.md` §9.4; O221; checklist "Step 5b"; `5b_code.md`; the known-gap files;
`tests/test_bodies.py`, `tests/test_walk.py`, the `xfail` gates in `test_cross_tier.py` and `test_act_validation.py`.

Ran, in my own copy (`<scratchpad>/review-pr2/physics-copy`, `simcore` confirmed imported from it,
`PYTHONDONTWRITEBYTECODE=1`), probes in `<scratchpad>/review-pr2/physics-probes/`:
- `energy.py`: a kindle on `wall_south` (D = 30 ticks, 500 kW), with a spy on `Deposit.power`, at 0.2, 0.1, 0.05 m.
- `grids.py`: a 0.56 m gap, a held walk into a face at 3.03 m, a drop onto a shelf whose top is at 0.83 m, at each grid.
- `target_cyl.py`: `kindle.target` against an authored cylinder.
- `through.py`: a kindle on the far face of a 0.4 m partition.
- `stack.py`: two actors kindling one point.
- `float.py`: a strike that craters the floor under a standing body.

## What holds (checked, no finding)

- **Energy accounting is exact.** Deposited energy over the pilot = P·D·tick at every grid: 1.5 × 10⁶ J against
  1.5 × 10⁶ J expected, ratio 1.000000 at 0.2, 0.1 and 0.05 m. The pilot's source is added in stage 1, removed in
  step 2 at `end_tick` before `exposure.end_tick`, so it stands at the end of exactly the D ticks [apply, end), and
  `busy` runs the tick a pilot ends on.
- **Volume overlap, never centre-inside.** The kindle feeds the existing `Deposit` (4³ sub-sampled sphere overlap,
  solid-weighted, normalised). Peak power density is per unit volume and grid-independent: 8.77, 8.88, 8.85 MW/m³ at
  0.2/0.1/0.05 m against the half-sphere's 500 kW / 0.0565 m³ = 8.84 MW/m³ (analytic). The region split is stable
  across grids (see F7).
- **Targeting is grid-independent** for box regions: judged on authored footprints in whole micrometres.
- **Integers throughout `walk.py`:** `band_solid`'s half-open index bounds are right (k_lo = ⌊z_lo/d⌋, k_hi =
  ⌈z_hi/d⌉); the disc-square test is exact; step < radius rules out tunnelling through ≥ 0.4 m features. The walk grid
  is 0.1 m at every truth grid, so A\*'s node set doesn't depend on dx; only the predicate behind it does.
- **Rest height** stays within the cell it rests on (shelf top authored at 830 mm: 800, 800, 850 mm at 0.2, 0.1,
  0.05 m), which meets `bodies.md` §11's bar, though no test holds it (F1).
- **Reach** matches `bodies.md` §3.2 and O221 R1 (a sphere of `reach_m` about either shoulder, turned by `facing`).

## Counts

BLOCKER 1, SHOULD-FIX 5, NIT 3.

## Findings

### F1. BLOCKER: `walk.py::blocked` (and every outcome built on it): grid-dependent body outcomes ship with no cross-grid test and no Known gap

`bodies.md` §3.2 ("Grid-dependent posture outcomes get cross-tier tests with an outcome margin"), §11 (the item's
rest height across grids) and checklist "Step 5b" §3.2 (agreement at 0.2/0.1/0.05 m for `space_taken`, with scenarios
more than one coarse cell from their threshold) all require it. PR (2) ships the predicate, walking, `move_to`,
postures, `join`'s clearance and resting, and every test in `test_bodies.py` and `test_walk.py` runs at 0.2 m alone
(`tests/_log.py::DX_M = 0.2`). The alley is aligned to 0.4 m, so moving it to other grids would show nothing either.

The predicate reads cells painted centre-inside (`scene.py`, line 7), so each face moves by up to dx/2 with the grid, and
a gap's width by up to dx. Measured (`grids.py`): a 0.56 m gap across the corridor (gate_a to y = 1.72 m, gate_b from
2.28 m), 60 mm wider than the 0.5 m body, gives **`no_path` at 0.2 m and a path at 0.1 and 0.05 m**. A binary outcome
flips across grids, unflagged by any test or gap. The same band applies to `space_taken` for a posture change or a
join near a non-aligned face.

CLAUDE.md's verification rule makes this required now: a strict red gate plus a Known gap with its numbers if it
can't pass, never a future bar. Fix (*unverified*): add the checklist's three-grid tests (walk through a gap and
`space_taken` under a roof, each placed more than 0.2 m from its threshold, with an outcome margin; rest height within
the cell), plus a Known gap stating the band: up to ±dx/2 per face, so 0.2 m of gap width at 0.2 m, with the 0.56 m
case as its number. If the author means this for PR (3), the checklist and the hand-off must say so. Today neither
does.

There is a design question for the owner here, not a code defect: `tile_and_client.md` §2.3 (AR-S4) chooses solid
truth cells for the predicate, while §3.2 chooses authored footprints for `kindle`'s target precisely so it "doesn't
move with the grid". Under CLAUDE.md's "Reconstruct, decide at the point", passability is a binary outcome decided
on sub-cell geometry that the 0.2 m cells don't resolve. Whether static authored geometry should feed the predicate is
the owner's call. Until it's decided, the band has to be measured and recorded.

### F2. SHOULD-FIX: `kindle.py::target`: a region's surface is its footprint's bounding box, which is wrong for cylinders and multi-primitive regions

`target` reads `entry.footprint.bounds_m`, which `scene.py::footprint_of` makes the joint bounding box. Scenes author
cylinders, and imagined objects are multi-primitive regions. Measured (`target_cyl.py`, a wood pillar, centre
(8.0, 2.0), r = 0.5 m): a point **on the curved surface at 45°** (8354, 2354, 900) → `[]`, so `not_on_surface`,
because it lies 146 mm inside the box. A point **in air at the box corner, about 0.2 m off the surface** (8510, 2510,
900) → `['pillar']`, applied. An L-shaped imagined object behaves the same way in its notch. The design says "authored
box surface", but the code applies that rule to non-box regions without refusing them and without a Known gap. Fix
(*unverified*): judge distance per primitive (box and cylinder closed forms, in µm), or refuse or record non-box
targets until 6.1b's `torch_pilot.md` §3 rule. Either way, add a test with a cylinder.

### F3. SHOULD-FIX: `body/held.py::kindle` (source key `kindle.py::source_key`): pilots stack past the TEMPORARY power ceiling

`actions.yaml`'s marked ceiling exists to keep "fires at the powers the current physics has been measured at (at most
500 kW)". `ignite` keyed its source `fire:<region>`, so one region held one fire at most. `kindle` keys `pilot:<actor>`,
so every actor adds one. Measured (`stack.py`): two actors kindle (1750, 400, 1200) on one tick, and both apply.
`sources` then holds two 500 kW spheres at one point, **1.0 MW**, twice the measured ceiling, on the shipped path. N
actors give N × 500 kW, and a v0 `ignite` can add to them in-process. Fix (*unverified*): refuse a kindle whose sphere
overlaps a live source past the ceiling's total, or record the stacking as a Known gap with numbers and say why the
ceiling still holds. Either way, test it with two actors.

### F4. SHOULD-FIX: `body/paths.py::in_reach`: reach passes through solids; unrecorded

Measured (`through.py`): a body at (4000, 1500), its cylinder 50 mm from a 0.4 m wood partition (y 1.8 to 2.2 m),
kindles **the partition's far face** (4000, 2200, 1200), which applies with `region = partition`. A 0.3 m sphere then
heats it from the hidden side. `grab`, `drop` and `douse` use the same check. O221 R1 and the reach Known gap
(`the-human-archetypes-lean-and-crouch-…`) record the overhead and behind-the-shoulder excess, not reach through
solids. `tile_and_client.md` §10 defers line of sight to Phase 4/5, but reach isn't sight. Fix (*unverified*): add a
Known gap with this number, or add a segment-vs-solid check from the shoulder (integer, sampled at ≤ 50 mm like
`clear`) with a test.

### F5. SHOULD-FIX: `body/motion.py` / `walk.py`: a body's feet z never changes, so a body walks on air; unrecorded

Resting items fall to the first solid below (`rest_z`), but bodies keep their spawn z forever: no fall, no step-up, one
floor height per walk grid. Measured (`float.py`): a 2 × 10⁸ J strike craters the floor under the spawn. The cells
under (600, 2000) are empty from z = 0 to 0.8 m, the body stays at z = 400, and it then walks to x = 1440 at z = 400.
Neither design nor Known gap states this. The pilot's and the exit's craters (tile §6.4, destroyed concrete) make it
reachable in Phase 1. Fix (*unverified*): record it as a Known gap with the case above, naming the step that owns body
support (K1 or `fallen`), or refuse motion over an unsupported column.

### F6. SHOULD-FIX: checklist "Step 5b" item "the four `ignite` red gates' precondition moves to [kindle] here" is not done or answered

`torch_pilot.md` §9.4 says the precondition moves to the sphere `kindle` at 5b, "so each stays red on its own
subject". All four gates still drive `Ignite` (`test_cross_tier.py::_lit`, `test_act_validation.py` line 330), which
O221 R4 keeps only for in-process spike hosts and no v1 log can carry. So no cross-grid gate covers the deposit the
shipped vocabulary actually produces: a sphere centred **on a face** (half its volume in air, all its power in the
solid half, at twice the centroid sphere's density), which can spill onto neighbouring regions (F7). O221 R4 doesn't
cover the gates. Fix: move the precondition as the checklist says, or have the owner amend the item. Either way, state
it in the hand-off.

### F7. NIT: `body/held.py::kindle`: part of the power lands in solids other than the named target, unrecorded

Measured (`energy.py`): a crouched kindle at (1500, 400, 600) on `wall_south`, 0.2 m above the floor's top, puts
**13.9% / 13.6% / 13.8%** of its energy into `floor` at 0.2/0.1/0.05 m (consistent across grids, which is good). The
receipt names `wall_south`. The exit's point (tile §6.2, z = 725 mm) clears the floor by 25 mm at the torch's
`[engineering]` 0.3 m radius, so a radius change would spill there. It's a band-aid with a known end, but a line in
the band-aid's docstring or a Known gap would stop someone reading the receipt as the whole story.

### F8. NIT: the band-aid's live code is in `body/held.py`, but the marker is only in `kindle.py`

`held.kindle` builds the sphere `HeatSource` (`sources[source_key(actor_id)] = HeatSource(...)`), and the roadmap row
lists only `kindle.py`. `held.py`'s docstring names the band-aid, but no `TEMPORARY(phase1/torch-pilot)` marker sits
at the line 6.1b must change, so `lint_markers` can't flag it. Put the marker at the source's creation and list the
file.

### F9. NIT: `tests/test_bodies.py::test_a_posture_the_archetype_lacks_is_out_of_range_and_standing_under_a_ceiling_is_space_taken`: the scenario sits on its threshold's edge

The roof is 0.2 m thick, one coarse cell, under CLAUDE.md's two-cell floor for thin features. Its underside at 1.8 m
clears the crouched head (1.6 m) by exactly one coarse cell, where checklist §3.2 asks for more than one. It passes
because the alley is 0.2 m aligned. When F1's three-grid version is written, thicken the roof to 0.4 m and widen the
crouched clearance past 0.2 m.
