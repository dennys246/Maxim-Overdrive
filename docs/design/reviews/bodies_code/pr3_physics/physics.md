# Physics and resolution: 5b PR (3a), phase1/bodies-physics at 5bbb6b2c

## What I read and ran

Read: the charter's Physics and resolution row; CLAUDE.md's verification, reconstruct-decide-integrate and outcome-bar
rules; the diff for `walk.py`, `body/motion.py`, `body/paths.py`, `body/world.py::Navigation.walk_grid`,
`body/stage2.py::room_for`, `applier.py::_imagine`, `body/needs/run.py`, `needs/registry.py` (the `linear` module),
`tests/_kindled.py`, the four moved red gates and the new aimless-strike gate, and the five changed Known gaps. O262,
bodies.md §5.2.

Ran in `work-physics/` (a copy; `simcore` resolved to it). No baseline divergence in the modules I ran:
- `test_walk`, `test_walk_cross_grid`, `test_rest_cross_grid`, `test_need_laws`, `test_needs`, `test_need_run` under
  `MAXIM_OVERDRIVE_ALL_TIERS=1`: 145 passed.
- The crate-lag scenario (`Kindled((CRATE, WALL), 60 kW)`) at 0.2 and 0.1 m to 1800 s, logging every integrity level,
  plus a probe of what is inside the pilot's 0.3 m sphere from 300 to 1210 s. The gate's numbers reproduce exactly:
  below 0.7 at 559.5 s against 483.5 s; below 0.5 at 762.5 s against 1676.5 s.
- `room_for` off cell faces: six imagined boxes at 0.2, 0.1 and 0.05 m (`_imagined` from the test).
- A planner probe on the crater's solids at 0.2, 0.1 and 0.05 m: plans from off-node starts to off-node targets near
  the crater, each kept leg walked footfall by footfall (7,022, 6,790 and 6,732 plans on a coarse lattice; 61,151 plans
  at 0.05 m on a finer one). None put a footfall where the body can't stand.
- `footfalls` at a stride of 1 mm.

Plants, each restored and `cmp`-checked against `tree/`:
1. Dropped `self.legs[k, i, j]` from `WalkGrid.astar`. Only
   `test_walk.py::test_a_star_takes_no_leg_whose_footfalls_between_nodes_fall_in_a_gap` went red. The crater tests
   stayed green.
2. Put the old 50 mm sampling back into `walk.clear`. Two tests went red:
   `test_a_plan_clears_each_footfall_where_samples_along_the_segment_straddle_a_gap` and the 0.05 m crater test. So the
   crater fix rests on `clear`, and the fix is guarded.
3. Made `_strike` refuse every aimless strike `not_on_region`. The aimless-strike gate went to XPASS(strict) and three
   other tests went red.

I did not re-run the burnt-fuel and fiercest-fire gates' numbers.

## Counts

BLOCKER 1, SHOULD-FIX 2, NIT 4.

## Findings

### BLOCKER 1: `footfalls` never ends on a diagonal at a 1 mm stride, so a posture the loader accepts hangs the engine

`src/simcore/core/walk.py::footfalls` and `::footfall`, reached through `WalkGrid.build`.

`footfalls` loops `while here != b`. Its docstring says each footfall is "at least stride - 1 mm nearer b". At
stride 1 that bound is 0. `step_of(100, 100, 1)` returns `(0, 0)`: the larger component is canonicalised to 1000,
n = isqrt(2·10¹²) = 1,414,213, and 1·1000·1000 // n = 0. So `footfall((0,0), (100,100), 1)` returns `(0, 0)` and the
loop never moves. Ran: `step_of(100,100,1) -> (0, 0)`; `footfalls((0,0),(100,100),1)` was still looping when a 3 s
alarm stopped it.

How it is reached: `spec.py` computes `step_mm = round(speed_m_s * tick_us / 1000)`. The only checks are the schema's
`speed_m_s > 0` and `0 < step_mm*1000 < radius_um`. At T3's 0.1 s tick, any posture with `speed_m_s` in [0.005, 0.015)
gets a 1 mm stride and is accepted. The first `plan` in that posture then calls `WalkGrid.build`, which runs
`footfalls((0,0), (±100, ±100), 1)` for the four diagonal legs, and the step hangs inside the write window.

Before this PR, a 1 mm diagonal step was `(0, 0)` and the body just stood still. The unbounded loop is new here.
CLAUDE.md requires that input get an error, never a crash or a hang. The archetype files are a loader-gated input, and
creator content (O159) will author them.

Fix (*unverified*): refuse `step_mm < 2` in `spec.py` with the posture's field. At stride 2 or more the larger
component of `step_of` is at least 1 in every direction. Or make `footfall` guarantee progress, and correct the
docstring's bound either way. Add a test that refuses the slow posture.

### SHOULD-FIX 1 (brief point 3): on `kindle`, the crate-lag gate past about 500 s measures the burnt-fuel gap; the reason and Known gap don't say so

`tests/test_cross_tier.py::test_the_crate_is_badly_burned_at_the_same_time_at_every_rig` and
`docs/known_gaps/late-in-a-burn-the-coarsest-rig-lags.md`.

`tests/_kindled.py` re-kindles each pilot at a fixed point: the crate's top-face centre, (1.5, 1.5, 0.6) m, with a
0.3 m sphere. The surface burns down under it. Counts of the crate's solid cells inside that sphere:

| time (s) | 0.1 m | 0.2 m |
|---|---|---|
| 300 | 68 | 7 |
| 400 | 24 | 6 |
| 480 | 24 | 2 |
| 500 | 0 | 2 |
| 560 | 0 | 1 |
| 610 | 0 | 0 |

From then on the 60 kW goes into air. Peak temperature in the sphere: 6,292 °C at 590 s and 231,812 °C at 1210 s at
0.1 m; 89,209 °C at 1190 s at 0.2 m. Crate integrity at 0.1 m holds at 0.6296 from about 580 s to about 1150 s.

That plateau is the whole of the 0.5 result: 762.5 s at 0.2 m against 1676.5 s at 0.1 m, with the coarse grid first.
It is the regime of `fires-don-t-consume-fuel-once-nothing-solid-is-left-under-a`, not a coarse cell degrading as one
block. The gated 0.7 crossing (483.5 s and 559.5 s) falls just before each grid's sphere empties, so it sits on the
edge of that regime change.

What this means for a flip:
- Fixing the burnt-fuel gap, or any change that moves when the sphere empties, can move the 0.7 times by the 3.5 s that
  separate this gate from its bar, with no change to the coarse-cell lag.
- The reconstructed burn rate, which the reason names as the fix, could close the coarse-cell lag and still leave a
  2.2× disagreement at 0.5. No gate holds the 0.5 level.

The gap's bullet says a flip "is a prompt to re-measure both levels, not a fix". That points the right way, but it does
not say why. The gap's title ("the coarsest rig lags") and its mechanism are contradicted by its own 0.5 numbers. Its
opening sentence "Onset agrees to within 5%" is an `ignite`-era claim: on `kindle`, onset (below 0.9) is 355.0 s
against 328.0 s, 8.2%.

Fix (*unverified*):
- In the reason and the gap, say that past about 500 s (0.1 m) and 600 s (0.2 m) no crate cell is inside the pilot's
  sphere, and that the 0.5 numbers belong to the burnt-fuel gap.
- Mark the onset claim as measured on `ignite`.
- Say that a flip here can come from the burnt-fuel fix.
- If the owner wants the 0.5 disagreement held, it needs its own strict gate under the burnt-fuel gap. A verification
  miss is a strict red gate plus a Known gap, and today the 0.5 miss has numbers but no gate.

### SHOULD-FIX 2: `room_for` decides by cell centres, so off a cell face its outcome depends on the grid; no Known gap records the band

`src/simcore/core/body/stage2.py::room_for`, with the solid from `imagination.solid_cells`, which is `Box.mask` by cell
centre.

O262 R1 says only that "every grid makes one decision when the authored faces fall on cell faces". The test's cases
all sit on 0.2 m faces. Off a face, the binary outcome flips with the grid. Measured with the test's own `_imagined`
(0.4 m concrete box, extinguisher at (3000, 1200, 400) mm, runner at (600, 2000, 400) mm, 250 mm disc):

| box min corner (m) | vs the item or body | 0.2 m | 0.1 m | 0.05 m |
|---|---|---|---|---|
| (3.05, 1.0, 0.4) | west face 50 mm clear of the item's point | refused | refused | applied |
| (3.02, 1.0, 0.4) | 20 mm clear of the item's point | refused | refused | refused |
| (2.65, 1.0, 0.4) | box holds the item's point by 50 mm | applied | applied | refused |
| (0.87, 1.9, 0.4) | 20 mm clear of the body's disc | refused | applied | applied |

So a rig-dependent band about half a coarse cell wide exists on both sides of every face. In it:
- a box that doesn't touch the item is refused `space_taken` at every grid tested (3.02);
- an item the authored box holds is not protected at 0.2 and 0.1 m (2.65);
- a body's clearance is judged differently by rig (0.87).

The step-down and spawn bands have their own Known gap with numbers
(`a-step-down-or-a-spawn-near-a-cell-face-depends-on-the-grid`). This band has none, and CLAUDE.md's rule is that
binary outcomes near a threshold are gated with an outcome margin or recorded.

Fix (*unverified*): a Known gap with these numbers (or a bullet on the step/spawn gap, if the owner rules it the same
band), naming B28 (voxelizing by volume overlap) as the root fix. Add a test case off a face that holds the
documented band.

### NIT 1: the first and last legs of a plan are never checked by `clear`, so the commit message's "clears exactly the footfalls its walk makes" is wider than the code

`src/simcore/core/walk.py::pruned`.

- When `rest` has one element, `ahead = 0` and `far = 0`, so the final waypoint is kept without `clear(here, last)`.
  `last` is the exact target, which is not the goal node's centre that `legs` checked.
- When no later waypoint is clear from `start`, the first waypoint is kept without `clear(start, rest[0])`. `start`
  is the body's exact position, not its node's centre.

The motion step re-checks each footfall and replans on a block, so a miss costs at worst one replan and then `blocked`.
It never drops the body. My probe found no such plan in 61,151 plans at 0.05 m around the crater, so this is a claim
and a docstring ("a path never skips a step that isn't clear"), not a demonstrated failure.

Fix (*unverified*): check `clear` on the kept leg when `far == 0`, or narrow the docstring and commit claim to legs
between nodes.

### NIT 2: the aimless-strike gate maps a point to its cell with float floor division

`tests/test_act_validation.py::test_an_aimless_strike_on_a_region_carved_hollow_lands_on_the_region`.

The line is `cell = tuple(int(c // dx_m) for c in load.point_m)`. `1.0 // 0.1 == 9.0` and `1.0 // 0.05 == 19.0`, so a
fix that lands a strike exactly on the doorway's face y = 1.0 m would read the wall's cell 9 at 0.1 m, where the
half-open convention gives the doorway's cell 10. Today's failing point (1.3, 1.5, 1.0) and the author's planted fix
(1.3, 0.5, 1.0) are unaffected.

The gate also counts any refusal, of any code, as fixed. Plant 3 above turned it XPASS by refusing every aimless strike
`not_on_region`; three other tests caught that plant.

Fix (*unverified*): micrometre integers (the geometry rule) for the cell index, and name the refusal code a fix may
return.

### NIT 3: the `linear` need law's closed-form bars are round numbers

`tests/test_need_laws.py::test_the_linear_law_drains_at_its_rate_and_stops_at_empty` and
`tests/test_need_run.py::test_a_joined_body_s_store_drains_in_the_needs_table` use `abs=1e-12`. The square-wave test
beside them derives its bar ("ten additions ... at most 10 ulp"). The outcome-bar rule asks that new bars be derived;
these two aren't.

On the brief's question: the need law reads no cell field (`reads = ()`, no cell writes, one store row per body). Its
result does not depend on the grid spacing, so a cross-grid test has nothing to refine, and I judge it legitimately
exempt. A closed form exists: drain at the rate, hold at empty
(`test_the_store_holds_at_empty_past_depletion`), and the mean over a cadence period. For a constant rate the explicit
`linear` step is exact at any cadence. A cadence-1 against cadence-10 comparison at equal times would be the honest
time-refinement check, and is cheap.

### NIT 4: the crate-lag gap's opening claims are `ignite`-era but read as current

`docs/known_gaps/late-in-a-burn-the-coarsest-rig-lags.md`. "Onset agrees to within 5%" and "integrity 0.550 vs 0.370
after 900 s" are `ignite` numbers. On `kindle` they are 8.2% and 0.4663 vs 0.6296 (0.2 against 0.1 m at 900 s), the
opposite sign. This folds into SHOULD-FIX 1's edit.

## Checked and found sound

- `motion._follow` and `walk.clear` share `footfall`, so the motion step and the planner check the same positions.
- The walk grid is keyed by stride (`Navigation.walk_grid`).
- `legs` is built by the same `walkable` at offsets that don't depend on the node, so it holds for every node.
- The crater gate's flip and removal are justified, and the gap's "Closed" bullet matches the code.
- The 15.7% arithmetic: 76 s over 483.5 s, against an allowance of 0.15 × 483.5 = 72.5 s.
- `_kindled.py` raises RuntimeError on a refused kindle, so a precondition can't pass for the gate's AssertionError.
