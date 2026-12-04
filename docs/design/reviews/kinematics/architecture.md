# Kinematic poses: Architecture lens, round 1

Reviewed: `docs/design/kinematics.md` at `b5cf8e0` (branch `phase1/regions-design`), against `sim_core.md`,
`boundaries.md`, `subcell_solids.md`, `fire_solid.md` §0–§2, `world_v2.md` §2, `world_model.md` §5,
`contracts.md`, `decisions/world_model.md` (D31–D37), `plans/long_term_features.md`, `roadmap.md`,
`plans/foundations_plan.md`, `tile_and_client.md` §3, `torch_pilot.md` §2–§3, and `src/simcore/core/{topology,
applier,intents,grid,world,fields,writers,scene}.py`.

## Summary

A kinematic sliding region is a real, lasting need. `subcell_solids.md` §2.2 keeps parts 0.4 m or thicker as cells,
so the object store does not make K1 obsolete. But the mechanism as drafted does not fit the architecture. The
draft is not the root fix in four places:

- The temperature and integrity remap is an outcome computed outside any law, so the "inputs declare, laws resolve"
  rule (`sim_core.md` §5.1) is bypassed.
- Repainting from authored primitives contradicts present geometry (`subcell_solids.md` §4.1) and heals craters.
- The sweep and the repaint break one owner per cell.
- The region's position is held in three places.

The landing row also contradicts the vocabulary versions it depends on. The draft has no "revisions this design
requires" section, although it changes contracts owned by at least ten sections elsewhere. It claims to be D32's
first step without a decision record, and it puts K2 against S1 alone, when S2–S4 and the save contract all assume
identity poses.

5 BLOCKER, 10 SHOULD-FIX, 4 NIT.

## BLOCKER

### A1. §4.1–§4.2: the remap is an outcome written outside a law

**Defect.** `kinematics.md:121-125` makes Topology a writer of `temperature` and gives the `Shift` request "the remap
of §4.2". §4.2 (`:133-142`) computes each new cell's energy and integrity from the old cells' state. That is a
resolved outcome. Either the requester computes it (the applier's stage 2 builds the request), or Topology does.

- `sim_core.md:127-128`: the applier "writes no outcome".
- `sim_core.md:141-146`: Topology applies `material`, `original_material`, `region_id`, "a new cell's `integrity`"
  (an initial value) and keyed rows. It resolves nothing.
- `sim_core.md:134-138`: one resolver per input kind, and "no law outside damage writes" `integrity`. A
  volume-weighted mean of damage states is a damage write.
- `fields.py:62-66`: `INPUTS` gains no row for a shift, so the shift is an input kind with no resolver.

**Failure scenario.** The gate grants writes per field per token (`writers.py:125-127`, `fields.py:58`). Once
`TOPOLOGY` is a declared `temperature` writer, every Topology batch may write temperature: an `imagine`, a
`Destroy` from `damage.loads`, the admin `set_material`. The registry can no longer catch a stray write. Topology
also narrows with `reads=None` (`topology.py:57`), so the remap's reads of `temperature`, `integrity` and ρc escape
`sim_core.md` §5's declared-reads guard. No law owns the energy transfer, so the ledger (`world_v2.md` §2.6) has no
writer to book it against. `sim_core.md` §11 bar 3 (tuple order reversed) cannot see an operator that sits outside
the tuple.

**Fix (unverified).** Apply the strike pattern. The applier appends a shift input. One `per_record` law resolves it
under declared reads and writes and emits Topology's structural requests. Topology keeps no physics.

### A2. §4.1: repainting from authored primitives heals craters and creates mass

**Defect.** `kinematics.md:117-119` destroys the region's cells at the old pose and paints "its cells at the new
pose ... from its authored primitives translated by the pose". Today a strike turns cells to air
(`grid.py:430-438`), and the region's mask keeps them. The rule a cell region is judged by is "present geometry is
its `region_geometry` minus its `craters`" (`subcell_solids.md:148-149`), and its craters persist as rows
(`subcell_solids.md:102`).

**Failure scenario.** A strike blows a 0.3 m hole through the slice's dumpster. The player drags it 1 m. It arrives
whole: air cells are painted back to steel, and mass and heat capacity appear from nothing. A wall region that
strikes have destroyed cell by cell is not "gone" (`applier.py:94-98` judges gone on authored geometry only).
Shifted, it comes back intact. After S1 the problem gets worse: the craters are world-frame µm spheres, so either
they stay behind (present geometry is wrong at both poses) or they are dropped. The draft says neither.

### A3. §3.3, §4.1, §4.2: the sweep and the repaint break one owner per cell

**Defect.** The sweep checks "any other solid region's ... authored footprint, as `scene._check_no_solid_overlaps`
judges today" (`kinematics.md:103-104`). That check compares only against earlier **named** solids
(`scene.py:178`). Unnamed solid primitives have no region and no footprint, so the sweep cannot see them. The
repaint goes through `paint`, whose `_take_cells` takes cells from **every** region, air regions included
(`grid.py:266-284`). The cells the region leaves "become air" (`kinematics.md:140`) with no owner. Nothing in the
draft says which `region_id` a vacated cell gets, although `world_model.md:125` / `world_v2.md:109` promise exactly
one owner per cell in the u16 array.

**Failure scenarios.**
- **An unnamed solid.** A scene's unnamed concrete pillar sits in the travel box. The sweep passes and the paint
  turns pillar cells into door. On the return shift those cells are destroyed, and the pillar is left with a hole.
- **An air region.** A sliding door closes into a named air region, a room or a doorway. The paint takes the room's
  cells. When the door reopens, the cells are air owned by no one, so the room's reduction (`Frame.reading`, the
  SEM sensor over it) loses volume with every toggle.

### A4. §3.2, §6.1, §7: `shift` has no vocabulary version to land in

**Defect.** §3.2 puts `shift` in "vocabulary v1's closed list" (`kinematics.md:91`). K1 lands "after step 5a's
intent log (PR 4b), so the log carries `shift` from its first golden" (`:205`). But 5a's logs carry v0 (`ignite`,
`strike`, `douse`) and v1 "ships with 5b" (`sim_core.md:310`, `tile_and_client.md:195-197`). The roadmap shows PR
4b open and 5b not started (`roadmap.md:85-86`).

**Failure scenario.** K1 merges between PR 4b and 5b. There are two ways out, and neither is in the draft. Either
the v0 log reader accepts a kind v0 was frozen without, which is an unversioned change to a format (CLAUDE.md,
"Every format is versioned"), or K1 waits for 5b, which slice 2's schedule doesn't show. PR 4b's first golden, a v0
log, cannot carry `shift` in either case.

### A5. §2.1, §4.1, §4.5: the region's position is held in three places, two of them floats

**Defect.** The draft keeps three copies of the region's position:
- `pose_um`, int64 (`:51`);
- the region's footprint and centroid, which "move by the same translation" (`:119`), as floats;
- the fire source's `point_m`, moved by the applier (`:170-171`).

The footprint is the **authored** shape by contract: `world_model.md:126`, `world_v2.md:112` and `sim_core.md` §7
all say "a `Region` keeps its authored footprint". The digest hashes "the footprint's scene digest"
(`sim_core.md:229`). Mutating the footprint makes it a third, drifting copy.

**Failure scenarios.**
- **The bar fails.** §5's bar "shift there and back by whole cells is bit-identical to never moving" (`:189`) fails
  whenever the footprint moves by float addition. Verified with `python3`: `(c + 0.3) - 0.3 != c` for 80 of 1,000
  centroids `c = i·0.013`.
- **Readers disagree.** Some readers use the footprint (`applier._on_region`, `_centroid_m`). Others use authored
  primitives: `torch_pilot.md` §3's candidates, `fire_solid.md` §1.3's contact "before S1, its authored primitives",
  and `imagination._within_world_rules`. After a move they disagree about where the door is, so an `imagine` into
  the door's new position can pass an authored-primitive check.
- **No store for the primitives.** `World` holds no authored primitives (`Region` has a bounding box and a centroid
  only, `grid.py:47-62`). "Painted from its authored primitives" therefore needs a new per-region primitive store
  that §7 neither saves nor digests, and S1's `region_geometry` (`subcell_solids.md:101`) will duplicate it.

**Fix (unverified).** Make `pose_um` the one state. Present footprint, centroid and source point are derived from
authored geometry plus the pose, through one accessor.

## SHOULD-FIX

### A6. The whole draft: no "revisions this design requires" table

**Defect.** `subcell_solids.md` §12 is the pattern this draft should follow. This draft changes contracts owned
elsewhere and lists only §6.2's K2 edits:
- `tile_and_client.md` §3.2: the `intent.kinds` marker and the v1 list. §3.4: the `refusal.codes` marker and table.
  §3.3: a client message for `use`.
- `boundaries.md` §6.2: the `kind_rank` list (`ordering.key`'s owner). §6.4: the writer table (the applier's shift
  row; Topology writing temperature).
- `sim_core.md` §5.1 (writers, the new request), §6 (registry rows for pose and temperature), §7 (the authored
  footprint), §9 (member order), §12 (the break: a new member changes every digest), §14 (vocabulary).
- `world_model.md` §5 and `world_v2.md` §2.4: the authored footprint.
- `subcell_solids.md` §2.3 (A10), §3.1, §4.1 and §11.4 for **cell** regions at S1, not only K2's objects.
- `fire_solid.md` §1.3: contact against posed primitives.
- `torch_pilot.md` §2–§3: the pilot's `centre_m` and the candidates by posed primitives.
- `decisions/world_model.md`: a new row (A8).
- `long_term_features.md`: "Structure and motion" still says "no design document yet" (`:92`, `:97`).
- `roadmap.md` and `foundations_plan.md`: no step row for K1 or K2.
- `docs/known_gaps.md` (A11, A14).

**Failure scenario.**
- **Merged as is:** `scripts/lint_contracts.py` fails when K1's code adds `shift` to the code without the
  `intent.kinds` marker.
- **Merged with the markers edited ad hoc:** the owner sections go stale on the points this draft is the only
  source for.

### A7. §7: owners misnamed, and the registry bypassed

**Defect.**
- **Refusal codes.** §7's row names `refusals.py` as the owner of refusal codes (`:237`). `contracts.md` gives
  `refusal.codes` to `tile_and_client.md` §3.4.
- **Snapshot.** The snapshot row cites `client_rendering.md` §4.1. Channels are §4.2's (`snapshot.channels`).
- **Action limits.** "`data/world/` limits" is ambiguous between `actions.yaml` (`ActionLimits`) and S1's
  `limits.yaml`.
- **The digest member.** It is added "in sorted key order", with no place in `sim_core.md` §9's member order.
- **The registry bypassed.** Pose's storage, save, digest and snapshot are listed by hand, although
  `sim_core.md` §6 makes the code registry "every reader's" single source. Its perceivable flag (`sem_stimuli.md`
  §7.4) is never declared.

**Failure scenario.** The codes are added to `refusals.py` alone, `tile_and_client.md` §3.4's marker no longer
matches, and the client's error table misses `not_movable`. The digest member lands at an arbitrary position, so a
replay golden recorded on one branch fails on another.

### A8. §1.1, §6.1: D32's questions are answered without a ruling, and the root alternative isn't put to the owner

**Defect.** D32 is "a research line that must settle ... what a body is against the grid, how a body hands back to
cells". K1 answers both by fiat: repaint plus remap. It calls itself "D32's first step" (`:24-25`), but no decision
row amends D32. The draft itself concedes the object store is "the natural home ... no remap" (`:208-209`), and it
chooses cells for schedule ("months away"). That is the choice CLAUDE.md ("No band-aids") says to describe and ask
about. R2 approved "the src/ change", not this trade, with its costs: the remap, the residual and the healing. The
cited R2 is in `reviews/slice2/rulings.md`, which exists only on `phase1/slice2-design`.

**Failure scenario.** D32's research concludes that a moving body is an object in its own frame while it moves, and
hands back to cells at rest. K1's append-only log kind, its scene `movable` block, its ledger term and its remap
golden then have to be carried forever as legacy.

### A9. §6.1–§6.2: K2 is placed after S1, but S2–S4 and the save assume identity poses

**Defect.** K2 lands "after S1" (`:206`), and §6.2 edits only §3.1, §6 and `fire_solid.md` §1.1. But:
- `subcell_solids.md:107` says "Geometry stays immutable until D32", and S2's tiles, S4's statics (`:291-307`) and
  `object_contact` are designed on that;
- `subcell_solids.md:471`: the save reader refuses "a `pose` other than identity before D32";
- the pilot's `centre_m` (`torch_pilot.md` §2) is fixed in world metres.

K2 also repurposes a column that D32 reserved for dynamics.

**Failure scenario.**
- **The save refuses.** K2 ships before S4. A thin door object is rotated open, and step 9's save, following
  `subcell_solids.md` §11.4, refuses the world.
- **The pilot misses.** A torch pilot on a fuel slab keeps heating the slab's old position after the slab is moved.

### A10. §4.4, §6.1: the representation decides whether a part can move

**Defect.** Between S1 and K2 the outcome depends on thickness alone:
- a 0.41 m movable part is cells and shifts;
- a 0.39 m part is an object, and nothing can shift it.

`subcell_solids.md:453-454` says a code "never" depends on representation and must read the same for 0.39 and
0.41 m. `:56-76` says every outcome-class difference across the threshold is a §2.3 row with a red gate. The draft
adds no row, and does not say whether scene build refuses `movable` on an object part or accepts it as inert.

**Failure scenario.** A designer thins a door from 0.40 to 0.38 m after S1. The door silently stops opening, or it
is refused with a code the 0.40 m door never gets.

### A11. §4.3: the residual rule hides the aliasing in temperature, against `subcell_solids.md` §2.4

**Defect.** When cell volume changes, the energy is "spread ... in proportion to their remapped energy" (`:153-154`).
With mass changed and energy held, temperature must change, and the reference temperature for "energy" is never
stated. `subcell_solids.md:83` rules "Mass is the authored volume's, never the counted cells'". The draft also books
`voxel_aliasing` in a ledger that is still reserved (`sim_core.md:32`) and owned by `world_v2.md` §2.6.

**Failure scenario.** A 1.1 m dumpster at a uniform 20 °C (energy referenced to 0 °C) goes from 5 to 6 cells
across. It becomes 16.7 °C: a cold body made by moving it. The energy bar still passes, so the bar certifies a
wrong temperature. This is the loosened-outcome pattern CLAUDE.md calls a band-aid. The root is B28's material
fraction, or `subcell_solids.md` §2.4's mass rule.

### A12. §4.1: K1 puts B28's knife edge in play at runtime, and B28 isn't taken

**Defect.** The repaint uses `Box.mask`'s cell-centre rule (`scene.py:92-95`). B28's trigger is "whichever first
touches voxelization" (`standards_backlog.md:36`). K1 voxelizes on every move, and its own example (0.3 m on a
0.2 m grid) puts an authored edge at x = 1.0 exactly on a cell centre (1.3 m). The draft cites B28 only for the
residual.

**Failure scenario.** One ulp decides whether the door's leading cell column is painted. A door shut flush against
its frame leaves a one-cell gap on one machine or grid and not on another. When zones land, that is a gap open or
closed, an outcome class.

### A13. §3.3: the sweep omits objects

**Defect.** The sweep lists regions, bodies and bounds (`:103-107`), not fuel objects. 6.0b's invariant is "a fuel
object may not overlap ... any solid region's present geometry" (`fire_solid.md:98`), and today it is enforced only
when an object is inserted.

**Failure scenario.** In slice 2 the stall is a fuel object (rulings R3). The dumpster, a K1 cell region, slides
through it. The overlap invariant now fails from the cell side, and `contact` rows are derived on overlapping
geometry.

### A14. §3.3, §9: the body check is held by spike code, with no marker

**Defect.** Until 5b, "the caller's bodies are the caller's" (`:105-106`), and the slice checks its own body
(`:259-260`). An engine invariant (no body inside a solid) is delegated outside `src/`, with no `TEMPORARY(phase1/…)`
marker, no roadmap entry and no Known gap. §5's bar "a door's outcome class (blocks a body or not)" (`:191`) cannot
run in `src/` before 5b.

**Failure scenario.** 5b lands. Nothing names K1's missing body check as 5b's to add, and an NPC door closes on a
body in `src/`.

### A15. §3.1–§3.2, §8: the act names a region, has no reach check, and has no shipped caller

**Defect.**
- **Region-named.** `shift` targets a region by name, but "no client message names a region or actor"
  (`tile_and_client.md:232`). `kindle` derives its target from a point at stage 2 (DC-S7).
- **No reach.** Stage 2 has no `out_of_reach`, and §1.3 sends "who may move what" to game rules. Reach is
  physical, though, and it is checked at stage 2 for `kindle`.
- **No caller.** There is no wire message and no NPC affordance, so the only caller is spike code. That conflicts
  with CLAUDE.md's "A fix ships with a caller".

**Failure scenario.** Step 7 adds `use` and finds that a region name can't go on the wire, so `shift`'s log params
change after its first golden. Meanwhile any actor can open any door in the world from anywhere.

## NIT

### A16. §2.1, §3.3: "one box, exact" is a superset

The swept volume of a box under a diagonal translation is not its grown box. For a unit box moved by (1, 1), the
point (1.9, 0.1) is inside the grown box but is never reached (worked by hand). So the sweep is conservative, not
exact. Separately, checking `travel_m`'s corners at build (`:62-63`) doesn't prove "any pose ... allowed" is clear:
a post at the middle of a straight travel range passes.

### A17. §7: the snapshot pose has no stated consumer

The client draws the cells, which already move. A pose channel in mm needs a stated use (interpolation?) and its
owner, `client_rendering.md` §4.2. Otherwise it is a contract with no reader.

### A18. §0: the citations dangle

`plans/slice2.md` and `reviews/slice2/rulings.md` exist only on `phase1/slice2-design` (`2fa2730`). If this branch
merges first, they don't resolve.

### A19. §4.2, §4.5: the vocabulary and Phase 2 the draft builds on

- §4.5 is built on `fire:<region>` sources from `ignite`, which the same v1 retires.
- §4.2's displaced-air temperature conflicts with `world_v2.md` §2.1 ("an air cell's temperature becomes its
  zone's") once zones land. A one-line forward note would do.

## What was checked

`topology.py` (request kinds, `reads=None`), `writers.py` (per-field grants), `fields.py` (temperature writers,
`INPUTS`), `grid.py` (`paint`, `_take_cells`, `destroy`, `Region`), `applier.py` (`_ignite`, `_centroid_m`,
`_check_region`, `_on_region`), `scene.py` (`_check_no_solid_overlaps` on named solids only, the cell-centre
`Box.mask`), `intents.py` (`KIND_RANK`, vocabulary v0). The contract markers in `tile_and_client.md` §3.2–§3.4 and
`boundaries.md` §6.1–§6.2 were read against `contracts.md`. The float round trip was run in `python3`. Layering
holds: everything new is core, the `use`→`shift` mapping is game code, and no import goes upward.
