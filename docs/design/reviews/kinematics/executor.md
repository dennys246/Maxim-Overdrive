# Kinematics design review: Executor lens

Design: `docs/design/kinematics.md` at `b5cf8e0`. Reader: Executor. Question: can it be built as written, and do its
bars fail when the mechanism breaks?

## Summary

The pose and act parts (§2, §3) can be built, with gaps. The physics of a move (§4.2, §4.3) does not hold up when
computed. The remap moves energy by the material's translation, but the cells move by the cell-centre rule's
rounding. So a sub-cell shift turns a uniform block non-uniform. Ten 0.1 m steps cut a 300 °C band to 118 °C on the
0.2 m grid and leave it at 300 °C on the 0.1 m and 0.05 m grids. The residual rule conserves energy while mass changes,
which forces a temperature change, and the size of that change depends on the energy reference. The conservation
bar can't fail under the renormalisation that §4.3 prescribes. §4.1's "repaint from authored primitives" heals
craters and takes cells from air regions for good. Its Topology batch from the applier breaks B43's scan. Its swept
check misses unnamed solids.

Scratch models are in `<scratchpad>/counts.py` (it runs `GridGeometry.centers` from this tree) and
`<scratchpad>/remap.py` (a 1-D model of §4.2 and §4.3 with `scene.py`'s centre rule).

## BLOCKER

**X1 (§4.2): the remap drifts because the material's translation and the cell set disagree.**
§4.2 weights each new cell by its overlap with "the old cell translated by the move". The new cell set comes from the
centre rule (`scene.py:7`, `scene.py:92-95`), and for a move under half a cell that set doesn't change at all. The
energy still moves by d. Measured (`remap.py`, ρcV = 1 per cell):
- A 0.4 m box at uniform 20 °C, shifted 0.1 m on the 0.2 m grid, keeps the same cells [5, 6]. The temperatures become
  [13.33, 26.67] °C with the energy referenced to °C, and [−77.7, 117.7] °C with it referenced to kelvin.
- A 1.2 m box with a 0.2 m leading band at 300 °C (rest 20 °C), after ten shifts of 0.1 m, peaks at 118.3 °C, with a
  minimum of 10.2 °C on the 0.2 m grid. That minimum is colder than any starting cell. On the 0.1 m and 0.05 m grids
  the same moves are whole cells, so the band stays at 300 °C and the rest at 20 °C.
- A 0.1 m move and back on the 0.2 m grid turns [300, 20, 20, 20, 20, 20] into
  [196.8, 114.3, 25.4, 25.4, 25.4, 12.7].

Failure scenario: a door heated on its alley face slides open over several ticks with `max_step_m` = 0.1. On the
0.2 m grid its hot face cools by more than half and its far edge drops below ambient. On the finer grids nothing
changes. A hot-face outcome (ignition, damage.thermal, an NPC's `temperature_max` reading) then differs by grid, which
breaks the resolution rule. None of §5's bars measures the profile, and the one sentence on a profile bar leaves it
optional ("if any test needs one").

**X2 (§4.3): the residual rule forces a temperature change, and its size depends on the energy reference.**
"Spread in proportion to their remapped energy, so the total is held" makes cell volume change and temperature
trade off against each other. A uniform region whose cell count goes from 2 to 3 must end at 2/3 of its temperature,
measured from whatever zero the energy uses. `heat.heat_energy_j` takes `reference_c` (`heat.py:147`), so the
engine's energy has no fixed zero. Against 0 °C, 20 °C becomes 13.3 °C. Against 0 K, it becomes −77.7 °C. A scene may
author `ambient_c` below 0 (`scene.py:280`, bound −273.15). A region with cold air cells and a hot face can sum to near
zero in °C, and the proportional factor then divides by roughly zero or flips sign.

The design's own example is also false today. Under the centre rule, a box whose edges are whole cells covers exactly
L/dx cells at every offset. Measured at offsets of 0 to 0.2 m in 0.01 m steps: 1.2 m gives 6, 12 and 24 cells; 0.4 m
gives 2, 4 and 8 (`counts.py`). Only lengths that aren't whole cells vary: 0.5 m gives 2 or 3 cells at 0.2 m, which is
1.5×. So the slice's 0.4 m door measures a residual of 0 at K1. The residual appears when S1's half-coverage rule
lands (`subcell_solids.md` §2.4: "a 0.4 m box becomes 0.4 to 0.6 m"), and that is after K1's measurement. Failure
scenario: at S1, the slice door at 20 °C opens and arrives at 13 °C, or at −78 °C.

**X3 (§5, row 1): the conservation bar can't fail.**
Under §4.3, after any remap the total is rescaled by E_old / E_remapped. So the energy bar holds for any weights: the
wrong ones in X1, all the energy in one cell, a transposed axis. It catches only a bug in the rescale itself. CLAUDE.md
calls a test that cannot fail a BLOCKER. "To one rounding of a fixed-order sum" also can't be computed as written.
Measuring the energy takes ρc·V·T per cell plus a sum, so there are many roundings on each side.

**X4 (§4.1): repainting from authored primitives heals destruction and leaves cells looking destroyed.**
§4.1 paints the new pose "from its authored primitives translated by the pose". `MaterialGrid.paint` sets material
and original_material, and sets integrity to 1.0 for a solid (`grid.py:400-402`). So a door with a strike crater
(cells at air, integrity 0, original_material = wood) arrives intact. Then §4.2's integrity remap writes integrity 0
into cells whose material is now wood again: a solid cell at integrity 0, a state no law produces today. "The cells
the region leaves" are "destroyed". `MaterialGrid.destroy` keeps original_material (`grid.py:430-438`) and doesn't
touch region masks, so those cells keep the door's original_material.

Failure scenario: a breached door is shifted. `region_breached` (`reductions.py:20-34`) reads holes as
original_material solid with material air. The old crater is solid again, so the door is no longer breached. If the
mask isn't replaced, the vacated cells inside the old mask count as a hole through the door, and the door reads
breached while intact. §2.3 of `subcell_solids.md` and D35 (2) put holes in cells for good, and a move erases them.

**X5 (§4.1, §5 row 3): a paint takes cells from air regions for good, so "there and back" can't be bit-identical.**
`CellStore._take_cells` (`grid.py:266-284`) narrows every earlier region's mask, air regions such as rooms and
doorways included. Nothing ever gives the cells back. A door that slides into a named air region (a doorway or the
room behind it) takes those cells. When it slides back, the vacated cells become air, owned by no region. The region
table is digested (`fields.py:59`; `sim_core.md` §9 member 4), so the whole-cell there-and-back bar is red by
construction. The room's readings (`frames.py:146-158` reduces over `region.cells`) also change after every round trip.

**X6 (§4.1, §4.5): a Topology batch from the applier is forbidden, and no resolver is named.**
`tests/test_ownership.py:662-688` (B43) fails the applier for importing `simcore.core.topology` or for calling
`paint`, `destroy`, `name_region` or `as_writer`. The scan's only allowed writes are `_ignite` and `_extinguish` on
sources. §4.5 calls the source edit "the applier's half of the act", so by implication the cell half is the applier's
too. `sim_core.md` §5.1 lets the applier append a world-edit request, but gives each input kind exactly one resolver.
§4.1 never says who resolves a `Shift`, who computes the remap (which reads temperature, so it is outcome
computation), or what runs it in the batch. Building §4.1 as written either fails the gate or needs a writer role the
design doesn't define.

**X7 (§3.3): the swept check misses unnamed solids, so a move deletes them.**
The sweep is checked against "any other solid region's ... authored footprint". A primitive's name is optional
(`scene.py:53`), and an unnamed solid is cells with no region and no footprint. The shift's paint overwrites whatever
cells it covers (later paint wins, `sim_core.md` §5.1). Failure scenario: a scene with an unnamed concrete partition.
The dumpster's `travel_m` crosses it, the sweep passes, the dumpster's cells replace the partition's, and moving on
leaves air. The dumpster has passed through a wall and deleted part of it.

## SHOULD-FIX

**X8 (§3.2, §6.1, §4.5): the vocabulary order doesn't hold.**
`shift` "joins vocabulary v1". But v1 ships with 5b, and "5a's logs carry action vocabulary v0" (`sim_core.md` §14;
`tile_and_client.md` §3.2, whose `intent.kinds` contract marker lists `move move_to kindle strike douse imagine`). K1
lands after PR 4b, so it has to add a kind to v0 or wait for 5b. The design does neither and edits no contract owner.
"From its first golden" is also wrong, because PR 4b records the log's first goldens before K1 exists.
`data/world/actions.yaml` (`shift_max_m`) has the same v0/v1 split, and §7 gives no version bump for it. At 5b,
`kindle` retires `ignite`, and a pilot is per actor at a point (`tile_and_client.md` §3.2; `torch_pilot.md` §2), not
`fire:<region>`. From then on, §4.5's "fire moves with its region" covers no shipped fire: a pilot on a sliding door
stays put and heats air.

**X9 (§4.2, third bullet): the air rule is undefined.**
Take a 1-D case with S = [0, 5) and d = 2. Then S′ = [2, 7), the vacated set is V = [0, 2), and the displaced air is
D = [5, 7). "The same overlap weights" (translation by d) map D − d onto [3, 5), the door's own cells, and V + d onto
[2, 4). Neither maps D onto V. When |V| ≠ |D| (the residual), no such mapping can exist. So the energy bar's
"displaced air" half can't be computed.

**X10 (§5, rows 3 and 5): two bars can't pass or can't run at K1.**
- **Row 3:** the tick digest hashes `topology_version` in its header (`sim_core.md` §9), and each shift bumps it, so
  there and back is +2. `source_exposure`'s closed segments (member 3) record a moved fire's two values, and member 5
  holds the records. So "the digest before and after" differs from never moving, by design. The bar needs the
  members it compares named.
- **Row 5:** "blocks a body or not" has no body in `src/` until 5b (§3.3 says so) and no openings until Phase 2
  zones. At K1 the bar has nothing to measure.

**X11 (§2.2, §4.1, §4.5): incremental float translation breaks "moves cancel exactly".**
"Footprint and centroid move by the same translation", and the source's `point_m` is moved "by the translation". Done
by adding in floats, (x + d) − d ≠ x for 560 of 2,394 pairs (x = 0.01 to 3.99 m; d = 0.1, 0.2, 0.3, 0.7, 1.0 and
−0.5 m). The first failing pair is x = 0.01, d = 0.1, which gives 0.009999999999999995. §2.2's claim needs the
footprint, the centroid and the source point recomputed from authored + `pose_um` every time. The design doesn't say
so. Sources are digest member 2.

**X12 (§2.1, §7): `pose_um` has no owner.**
It isn't a `FieldSpec` (`fields.py:52-60`). `sim_core.md` §6 has every reader (digest, save, snapshot) take its field
from the registry, with a container and writers. It isn't in the window's rollback state either:
`_Saved = (channels, regions, versions, topology_version)` (`grid.py:97`). A tick that shifts and then raises would
roll back the cells but keep the pose, unless the pose lives somewhere that rolls back. §7 lists the formats and
leaves storage unstated.

**X13 (§6): S1's interplay with K1 isn't scheduled.**
- `region_geometry` is "each cell part's authored primitive in µm, written at insertion", and `craters` are spheres
  in world µm (`subcell_solids.md` §3.1). After K1, a moved region's present geometry (§4.1 there) needs the pose,
  and its craters must move with it. Otherwise S1's overlap rules read the door at its authored place.
- §6.2 lists §3.1's text but not §11.4's save rule, which refuses "a `pose` other than identity before D32"
  (`subcell_solids.md:471`).
- "Anything at least 0.4 m thick stays cells for good" is false for fuel. A fuel entry is an object at every
  thickness (`subcell_solids.md` §2.2, row 1). Slice 2 makes the dumpster fuel (`plans/slice2.md` line 52, on
  `phase1/slice2-design`), so once 6.0a lands, K1 can no longer move it.

**X14 (§2.1, §3.3): build and sweep rules that don't do what they say.**
- Checking `travel_m`'s corners doesn't prove "no overlap in any pose": an obstacle in the middle of the travel box
  passes the check.
- "A union of axis-aligned boxes" can't be authored in a scene. Each primitive is its own region
  (`scene.py:352-355`), and a second primitive with the same name is refused `name_taken` (`grid.py:393`).
- The sweep "grown by d along each axis" is exact only for axis-aligned d. Along a diagonal it is a bounding box that
  refuses clear paths. "A single primitive" also admits cylinders, for which no sweep is defined.
- The design's own door can't be authored in a doorway. The wall's footprint is a bounding box that includes the
  carved opening, so `_check_no_solid_overlaps` refuses the door at build (`scene.py:165-183`). A door sliding along
  y within the wall's plane is refused by the sweep. Only a face-mounted door works, and the design doesn't say so.
- `to: open` with `max_step_m` below the pose distance is always refused, so a named-pose door needs
  `max_step_m` ≥ its travel, which is one tick's teleport.

**X15 (§3.3): `contact_tolerance_um` doesn't exist before S1.**
`grep -rn contact_tolerance src data` finds nothing. It is S1's `limits.yaml` value (`subcell_solids.md` §11.1). At
K1, the sweep needs a stated value and owner, or `boxes_overlap`'s strict inequality (`scene.py:161-162`).

**X16 (§8): the claim about readings is false.**
"Every reading built from a region in metres follows it (`frames.Frame.reading`)": `Frame.reading` reduces over
`region.cells` (`frames.py:146-158`), and `region_integrity` and `region_breached` read `original_material` within the
mask (`reductions.py:15`, `:22`). Readings follow the mask, never the footprint, so X4 and X5 reach NPCs directly.

**X17 (§4.3): the ledger doesn't exist.**
"Recorded in the ledger as `voxel_aliasing`": `src/` has no ledger. The ledger is step 6's (`tile_and_client.md`
§5.4). K1 has nowhere to record it.

**X18 (opening, §6.1): the cited sources aren't on this branch.**
`reviews/slice2/rulings.md` and `plans/slice2.md` exist only on `phase1/slice2-design` (`2fa2730`), an unmerged
draft. That plan also has the AI "open or lock the door" (§3.5), which K1 doesn't cover. Its door's heat loss
"through the door when it is open" is a room node in spike code. So §9's "the real engine path, played" covers the
cells moving, not the door's gameplay effect.

## NIT

**X19 (§2.1, §3.1):** "quantized once to µm" needs a new rounding helper. `geometry.whole_micrometres` refuses 0,
negatives and values off the whole µm (`geometry.py:21-27`), and `subcell_solids.md` §2.1's q(v) = rint isn't built.
The stage-1 length check on `by_m` is a float norm, and it isn't the integer decision §2.2 promises.

**X20 (§7):** `not_movable` and `out_of_travel` each need D36 (3)'s class (spec fault or world outcome) and agent text
(`refusals.agent_text`). §3.1's check order also needs a row in `tile_and_client.md` §3.4.

**X21 (§7, §2.2):** the snapshot pose's container (region map, `tick` table or a channel) and whether it bumps the
protocol go unstated (`client_rendering.md` §4.1's extension rules). The cell frame already shows the move. §2.2 cites
`tile_and_client.md` §3.3, which covers client-to-server messages, not positions the client is sent.

**X22 (§5):** each shift bumps `material`'s version, so the conductances and every source's deposit weights rebuild on
each tick of a multi-tick slide (`deposit.py:87-106`; `sim_core.md` §7). There is no budget row (B5).

## Checked and true

- Temperature's writers are heat and construction (`fields.py:58`).
- Topology has `Destroy`, `Paint` and `NameRegion` only (`topology.py:48`).
- `fire:<region>` sits at the authored centroid (`applier.py:135`).
- The source table is the applier's inside `World.writing` (`world.py:70-86`).
- The deposit caches key on the source value (`deposit.py:90`).
- The rank-30 world actions and the `move` 20 slot are as stated (`intents.py:156`; `boundaries.md` §6.2).
- The pinned affordances are `strike`, `ignite` and `extinguish` (`bridge.py:7-8`).
- The hollow-region gap exists (`known_gaps.md:78`).
- PR 4b is open and 5b waits on it (`roadmap.md:85-86`).
- The object store follows 6.0b (`subcell_solids.md` §1).
