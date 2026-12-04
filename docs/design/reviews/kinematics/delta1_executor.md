# Kinematics delta round 1: Executor lens

Design: `docs/design/kinematics.md`, fold 1, staged on `phase1/regions-design` and uncommitted (diff against
`4e855b8`). Reader: Executor. Question: can the folded text be built against `src/simcore/core` as it stands, and can
each §5 bar fail when its mechanism breaks? Each status below comes from the tree, not from `fold1.md` (O25).

## Summary

The root change works when computed. A cyclic rotation of the swept box, on the real centre rule (`scene.Box.mask`,
`GridGeometry.centers`), at 0.2, 0.1 and 0.05 m:
- keeps every region's cell count;
- leaves the door's mask equal to the authored box translated by the pose after every shift;
- carries a through-crater so that `region_breached` and `region_integrity` read the same before and after;
- returns every field and mask bit for bit after a sequence whose steps sum to zero. That holds for a 10-step (2.0 m)
  move of a 1.0 m door too.

That retires most of round 1. Four round 1 findings stay open, X6 (a BLOCKER) among them. The fold adds a new
resolution-rule failure: because the sweep reads cells, an obstacle off the lattice is refused on one grid and passed
on another.

Scratch models: `<scratchpad>/delta_exec/permute.py` imports `GridGeometry`, `Box`, `Region`, `region_breached` and
`region_integrity` from this tree and models §4.1 with `numpy.roll` over the hull. `<scratchpad>/delta_exec/gap.py`
models the flush-door claim in 1-D.

## 1. Round 1 Executor findings

| Finding | Status | Read from the tree |
|---|---|---|
| X1 remap drift | **fixed** | §2.1 and §4.1: whole 0.2 m steps, values moved verbatim. Verified: `permute.py` §1, three grids |
| X2 residual rule | **fixed** | §2.2's lattice rule plus the permutation: no cell-count change. Verified: counts invariant at three grids (door 110, 880 and 7,040 cells) |
| X3 conservation bar can't fail | **fixed** | §5 row 1 compares with a reference, not a rescaled total. See N11 on what rows 3 and 4 can't see |
| X4 repaint heals craters | **fixed** | No paint in a move (§4.1). Verified: breached True and integrity 0.890909 before and after, at three grids |
| X5 air regions lose cells | **fixed** | Displaced air keeps its labels (§4.1). Verified: room and pocket counts invariant; zero-sum sequence identical |
| X6 applier's Topology batch, no resolver | **open** (BLOCKER) | See below |
| X7 sweep misses unnamed solids | **fixed** | §3.3 reads cells. Verified: an unnamed partition in the hull refuses. The fix brings in N1 |
| X8 vocabulary order | **fixed** | §3.4: v2 after 5b (KR3). §10 lists `tile_and_client.md` §3.2 and `boundaries.md` §6.2–§6.3. §6 bumps `actions.yaml`. Pilots: §3.2 item 5 |
| X9 air rule undefined | **fixed** | The rotation defines it. Verified in `permute.py` |
| X10 rows 3 and 5 can't pass or run | **fixed** | §5's note excludes the header. Bodies exist after 5b (§7.1) |
| X11 float translation | **fixed** in contract | §2.3: integer pose, footprint recomputed. See N9 for where the integers come from |
| X12 `pose_um` has no owner | **fixed** | §2.3: in `grid.Region`, so `_Saved`'s region table (`grid.py:97`) rolls it back. The `regions` registry entry already has Topology and construction as writers (`fields.py:59`). Buildable |
| X13 S1 interplay | **open** (bullet 1) | Bullets 2 (§11.4) and 3 (fuel) are fixed in §7.2 and §2.2. Bullet 1 is not: see below |
| X14 build and sweep rules | **fixed** | Whole-range build box, one box, one axis, no cylinders, separate wall boxes, `to` stepping by min(`max_step_m`, distance left). The "union" wording brings in N2 |
| X15 `contact_tolerance_um` | **fixed** | §3.3: no tolerance, a check on cells |
| X16 readings claim | **fixed** | §8 is now true: masks move with cells. Verified in `permute.py` |
| X17 ledger | **fixed** (moot) | No remap, so no ledger term |
| X18 off-branch sources | **fixed** | The opening and §9 mark `phase1/slice2-design`. §1.3 and §9 name the lock and air flow as out of scope |
| X19 µm helper | **open** | See below and N4 |
| X20 refusal classes | **fixed** for the class | §6 names `subcell_solids.md` §11.3's class. Code reuse brings in N3 |
| X21 snapshot carrier | **deferred** | §6: the carrier and version are `client_rendering.md` §4.1–§4.2's, "decided at K1". Trigger: K1 |
| X22 rebuilds, no budget | **open** (NIT) | §4.3 adds `cells_shifted`. The B5 budget names no step or trigger ("can be set from measurement"). See N7 for the cost claim |

Counts: 17 fixed, 1 deferred, 4 open (X6, X13, X19, X22).

**X6, open.** §4.1 says the `Shift` request "takes the same path step 5a's PR 4b builds for `imagine`'s requests". No
such path exists in the tree or in a contract:
- PR 4b is open and unmerged (`roadmap.md:85`), and no branch for it is in this repository's refs.
- Today `imagine` builds its own requests and applies them itself: `imagination._voxelize` imports
  `simcore.core.topology` and calls `topology.apply` in a window it opens (`imagination.py:141-164`), under a
  `TEMPORARY(phase1/sim-clock)` marker. That is a requester applying its own batch, not the applier appending a
  request.
- B43's scan forbids the applier to import `simcore.core.topology` or call `as_writer`
  (`tests/test_ownership.py:665-705`). So the applier can't build a `topology.Shift` itself.
- `fields.INPUTS` has no world-edit input kind. `test_fields.py:35-39` requires every input's resolver to be a law, and
  Topology is not one.
- `sim_core.md` §5.1 lists "a world-edit request" among the applier's inputs. §13 has `imagine`'s stage 2 "produce
  topology requests". Neither says who calls `topology.apply` for a record's batch.

So the build hits one of three outcomes, and the design names none: the applier calls a core module that applies
Topology itself (the imagination pattern, which the scan doesn't see because `imagination` isn't in
`OUTCOME_MODULES`), or `Simulation` applies a request that the applier returns, or the scan and `test_fields` are
revised. §10 lists none of those revisions. K1 lands after PR 4b (§7.1), so this could close as deferred with "PR 4b
merged" as its trigger, but the text doesn't defer it. It asserts a path.

**X13, open (bullet 1).** `subcell_solids.md` §3.1's `region_geometry` (each cell part's authored primitive, in world
µm) and `craters` (spheres in world µm) define a cell region's present geometry from S1 on (§3.1 "present geometry",
line 148). K1 lands before S1 (§7.1; S1 comes after 6.0b). §7.2 lets a movable part of 0.4 m or more stay movable
between S1 and K2. §7.2's revision list covers object `pose` (§3.1 row, §11.4) but neither `region_geometry` nor
`craters` for a moved cell region. Failure scenario, after S1: a slid-open door's present geometry is still its
authored box minus craters at their world positions. A strike or pilot aims at S1's geometry (`subcell_solids.md:236`, the
strike row: "the nearest by torch_pilot's ranked query"), so it finds the door where it was authored, while the cells
show it moved.

**X19, open.** §3.1 says "all arithmetic is on integers; there is no quantization to disagree about". But every
authored length (box bounds, `travel_m`, `poses`, `max_step_m`, `shift_max_m`) is metres and must become µm.
`geometry.whole_micrometres` refuses 0 and negatives (`geometry.py:21-27`). A box at the origin, `travel_m`'s min of 0
or below, and negative poses all need a helper that doesn't exist, and §10 doesn't list one. Stage 1's check is still
float: see N4.

## 2. New findings in the fold's text

### BLOCKER

**N1 (§3.3, §5 rows 5 and 6): a sweep on cells has a knife edge for obstacles off the lattice, so the outcome
depends on the grid.**
§2.2 puts the moving box on the lattice, but nothing puts obstacles there. Unnamed solids, imagined objects (placed at
any whole mm), bodies' footprints and other regions' faces can sit anywhere. The sweep reads which cells they cover
under the centre rule (`scene.py:92-95`), and that differs by grid. The build check (§2.2, `space_taken`) covers only
named solid regions' authored footprints. Measured (`permute.py` §3): a 1.0 m door at x ∈ [0.6, 1.6) shifts +0.6 m
toward an unnamed concrete box starting at x = 2.15 m. The shift is applied at 0.2 m and refused at 0.1 and 0.05 m.
At 0.2 m the cell [2.0, 2.2) has its centre at 2.1 < 2.15, so it counts as air. At 0.1 m the cell [2.1, 2.2) has its
centre at 2.15, so it is concrete.

Failure scenario: a player imagines a crate 5 cm into a sliding door's path. `imagination._within_world_rules` reads
only solid regions' footprints (`imagination.py:130-132`), so it accepts the crate. The door then opens fully on the
0.2 m grid and stops one step short on the finer grids. That is a different outcome class: in one case the alley is
open, in the other it isn't. §5 row 5 ("the same outcome and refusal sequence … at the three grids") is red by
construction for any such scene. Row 6's Hypothesis placements will produce one unless they are restricted to the
lattice, and restricting them would hide the defect. Round 1's sweep on footprints had no knife edge, but it missed
unnamed solids (X7). The fold traded one defect for the other.

### SHOULD-FIX

**N2 (§3.3): "the union of the present box and its box after the move" is two boxes when the move is longer than the
region.**
§3.3 calls the union "one box along the axis". That holds only for |d| ≤ L. §2.2 allows |d| > L: a part 0.4 m thick on
its axis, with `max_step_m` up to `shift_max_m`. A lift slab 0.4 m thick rising 1.0 m in one act is an example. The
rotation is correct over the hull (verified: a 10-step move of a 1.0 m door gives the right mask and is undone
exactly). But a check built from the literal union skips the gap between the two boxes. Measured (`permute.py` §2): a
door 0.4 m thick sliding 1.0 m along y past an unnamed 0.2 m partition at y ∈ [0.6, 0.8). The literal union reads
free on all three grids, and the hull reads not free. Failure scenario: the build check catches named solids in the
gap, but an unnamed partition, an imagined object or a body standing in the gap is jumped over, and the rotation
carries its cells to the vacated end. A body would be moved through a wall. That contradicts "bodies are never pushed
or carried".

**N3 (§3.2, §6 refusal row): reused codes keep their old stage, reply and meaning, so they break `tile_and_client.md`
§3.4's one row per code.**
- `busy` is a decode code, replied with `error` and not logged (`tile_and_client.md:249`; `refusals.py:25`, under
  "decode"). §3.2 item 3 makes it a logged stage-2 `intent_result`.
- `out_of_range` is a stage-1 code, not logged (`tile_and_client.md:251`). §3.2 item 4 uses it at stage 2, for a step
  over `max_step_m`, and it gets logged there.
- `pilot_live` means "this actor already has a live pilot" (`tile_and_client.md:216`). §3.2 item 5 reuses it for "a
  pilot, anyone's, targets this region".
- `space_taken` is not in the `refusal.codes` contract marker (`tile_and_client.md:246`) at all, so it is new to
  §3.4, not reused.

Failure scenario: a client or an NPC's receipt (§8: "every stage-2 shift refusal … goes through `sem_stimuli.md`
§6.2's receipt rule") gets `pilot_live` for a door it never kindled, and reads it under the documented meaning ("you
are holding a torch"). The §3.4 table can't give one stage, reply and logged value to `busy` or `out_of_range`, and its
marker lint (`lint_contracts.py`) holds the code list, not their stages.

**N4 (§3.1): stage 1's length check is float as written, and refuses shifts the limit allows.**
"`|steps| × 0.2 m ≤ shift_max_m`" in floats: 3 × 0.2 = 0.6000000000000001 > 0.6 and 7 × 0.2 = 1.4000000000000001 >
1.4, while 9 and 11 steps pass at 1.8 and 2.2 (`permute.py` §5). Failure scenario: `shift_max_m: 0.6`, and the
authored `max_step_m: 0.6` door can never take its own maximum step through `steps`. A `to` act whose remaining
distance is 0.6 m would pass, if stage 2 compares in µm, so the two parameters disagree at the same length. §2.2 also
doesn't require `shift_max_m` to be a multiple of 0.2 m, so the check in µm needs that rule or a stated rounding.
Unverified fix direction, not designed here: the comparison belongs in integers, with X19's helper.

### NIT

**N5 (§2.2): "a door shut flush against its frame leaves no gap on any grid" holds only if the frame is on the lattice
too.**
Walls aren't required to be. Measured (`gap.py`): with the door's face at 1.6 m and the wall's face at 1.65, 1.70 or
1.75 m, the gap is 0 / 0 / 0.05 m, 0 / 0.1 / 0.1 m, and 0.2 / 0.1 / 0.15 m at 0.2 / 0.1 / 0.05 m. Conduction through
the gap then differs by grid.

**N6 (§4.2): the 0.44 m³ figure is for a move normal to the door's face.**
A door 1.0 × 2.2 m and at least 0.4 m thick, sliding along its width, displaces 0.2 × 0.4 × 2.2 = 0.176 m³ per step.
0.2 × 1.0 × 2.2 = 0.44 m³ is a move along its thickness. That number goes into `known_gaps.md` at K1.

**N7 (§4.3): "costs the swept box's cells … never the whole grid" is false for region membership in today's
container.**
`Region.cells` is a full-grid boolean mask (`grid.py:59-62`). An edit copies each region it touches whole
(`_take_cells`, `grid.py:276-283`), and commit freezes each again. A shift touches the door and every air region in
the hull (room and pocket in the model), so it costs at least three full-grid mask copies, plus the rebuilt
conductances. "`(movable_max_m3 + travel)` worth" also adds m³ to m.

**N8 (§2.3, §6): the movable block has two digest owners.**
It is "carried … into the region table", which is digested every tick (`sim_core.md` §9, member 4; `fields.py:59`
`digested=True`), and it is also "the scene's to save and digest". §6's tick-digest row says only `pose_um` goes into
the region member. Building the block into `grid.Region` puts all of it into member 4.

**N9 (§2.3): "recomputes it from integers" needs an authored footprint in µm, and none is stored.**
`grid.Footprint` holds float metres, filled by `scene.footprint_of`. Adding the pose in floats differs from the integer
sum in 268 of 861 lattice pairs (x = 0 to 4.0 m, pose −20 to +20 steps; `permute.py` §6). The text doesn't say where
the µm copy lives, or that it is derived once from the authored primitives.

**N10 (§4.1, §10): "Topology becomes a writer of `temperature`, for permutation only" has no check.**
`FieldSpec.writers` (`fields.py:58`) carries no qualifier, so the "only" is review-held. The permutation is also a new
in-place writer in `grid.py`. The writer allowlist names `MaterialGrid._set_cells` alone
(`tests/test_ownership.py:389`), so the scan's revision belongs in §10's list.

**N11 (§5 rows 3 and 4): neither sees a move that leaves region masks behind.**
Measured (`permute.py` §4), with a variant that rotates every field but no mask: row 3 (counts) passes and row 4
(`region_breached` after a 0.2 m slide) reads True on all three grids, because the crater is still inside the old
mask. Only row 2 catches it, indirectly: the return shift's sweep finds the door's leading cell outside its own mask
and refuses. Row 1's "every cell field" doesn't cover masks, which live in the region table. Row 1's reference is
also `numpy.roll` over the same hull, so if the test takes the hull from the implementation's helper, a wrong hull
can't fail row 1.

## 3. Checked and true

- Every verification spacing divides `STEP_UM`, and cells start at the origin (`geometry.py:63`; `grid.py:8`). On the
  lattice the centre rule's margin is dx/2, so no rounding of float centres flips a cell (the measured masks are
  exact at every pose tried).
- §2.3's rollback claim holds: `_Saved` restores the region table (`grid.py:97`, `_roll_back`).
- `pilot_live` is checkable: a pilot carries `target_kind` and `region_id` (`torch_pilot.md` §2 marker, line 55).
- `region_breached` reads masks and `original_material` (`reductions.py:20-34`), so it follows a permuted region.
- §4.2 holds: no source is attached to a region before 6.0b once 5b retires `ignite` (`tile_and_client.md` §3.2).
