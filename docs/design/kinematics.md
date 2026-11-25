# Kinematic poses: moving and toggling regions (design, 2026-11-25, draft for review)

The owner ruled that slice 2 tests moving and toggling regions in the engine, not in spike code: "Let's do the src/
change to enable moving and toggling regions, I feel like this is a necessary game dynamic and I'd like to test it in
the slice if we're testing the world" (`reviews/slice2/rulings.md`, R2). Slice 2 needs a door that opens and closes and
a dumpster that can be pulled off a wall (`plans/slice2.md` §3.4).

This document holds the contract for that: the act, what a move changes, what it must conserve, the formats it adds,
and how it lands beside the sub-cell object store. It is reviewed before code (`docs/code_review.md`, "Design
reviews"), with Bio-faithful integration among its lenses.

## 1. Scope

### 1.1 Kinematic, not dynamic

In a game engine, a **dynamic** body moves because forces act on it, and a solver integrates them: gravity, a push,
friction, a collision's impulse. A **kinematic** body moves because something sets its pose: an animation, a script,
an elevator's path. It takes no forces and gives none back, but it still blocks and occupies space. Most games use
kinematic bodies for doors, lifts and moving platforms, because those must go exactly where the designer says, every
time, on every machine.

This design is **kinematic only**. A move sets a region's pose to a new value that the act names. There is no mass,
force, friction, toppling or throwing. Those stay with D32's research line (`decisions/world_model.md` D32;
`plans/long_term_features.md`, "Structure and motion"), which this design doesn't replace. It is D32's first step: the
part of moving bodies that can be done honestly now, and which D32's dynamics would drive later.

### 1.2 What it decides

- **A pose** for a movable region, in whole micrometres (§2).
- **One act,** `shift`, that changes a pose (§3), and its refusals.
- **What a move carries:** cells, temperature, integrity, heat sources, footprint and centroid (§4).
- **What it must conserve,** and its bars (§5).
- **How it hands over to the object store** when `subcell_solids.md` S1 lands (§6).
- **Formats:** the scene's `movable` block, the log record, the digest and the save (§7).

### 1.3 What it doesn't decide

- Dynamics (D32's research).
- Rotation of cell regions (§4.4).
- What an NPC perceives of motion (§8, for `sem_stimuli.md`'s owner).
- Zones and openings: `subcell_solids.md` §6 already says how an object blocks an opening; this design only
  notes where a pose feeds it (§6.2).
- Who may move what in the game (a door that needs a key card): game rules above the engine, carried by actor
  authority (`boundaries.md` §6.1).

## 2. Poses

### 2.1 A movable region

A scene may mark a named region `movable`. The region then has:
- **`pose_um`:** its translation from its authored position, three int64 in whole micrometres
  (`subcell_solids.md` §2.1's quantum). It is (0, 0, 0) at construction. A scene authors the region where it starts.
- **`poses`** (optional): named poses, each a translation in metres, quantized once to µm at load. A door authors
  `closed: [0, 0, 0]` and `open: [0, 1.0, 0]`. A toggle is a shift between named poses.
- **`travel_m`** (optional): a box of allowed translations, (min corner, max corner) in metres, relative to the
  authored position. A dumpster authors `travel_m: [[-2, -0.5, 0], [0, 0.5, 0]]` to slide along the floor away from
  the wall. With no `travel_m`, the region moves only between its named poses.
- **`max_step_m`:** the largest translation one act may ask for, in metres. It bounds how far a region moves in one
  tick, so nothing teleports through a wall (§3.3).

A movable region must be wholly solid, a single primitive or a union of axis-aligned boxes, and not overlap any other
solid region in any pose its `poses` or `travel_m` allow at construction. Scene build checks the named poses, and the
box's corners for `travel_m`, in µm.

### 2.2 Why poses are in micrometres

Every metric decision in the engine is made on integers (`subcell_solids.md` §2.1), so a pose is integers too. Two
moves that should cancel do cancel exactly, a pose never drifts by float rounding over a long session, and the same
log replays bit-identically. The client gets the pose in millimetres, as it gets every position (`tile_and_client.md`
§3.3).

## 3. The act: `shift`

### 3.1 Parameters

`shift` targets a movable region and takes exactly one of:
- `to`: a named pose;
- `by_m`: a translation in metres, three finite numbers.

Stage 1 (`intents.parse_action`) checks the shape, finiteness, and that `by_m`'s length is at most the ceiling in
`ActionLimits` (`shift_max_m`, data). Stage 2 (the applier) checks against the world now:
- the region exists, is solid and is `movable` (`not_movable`, a new code);
- the new pose is inside `travel_m`, or is a named pose (`out_of_travel`, new);
- the translation is at most the region's `max_step_m` (`out_of_range`, with the field);
- the swept volume is clear (§3.3; `space_taken`, the existing code).

A refusal changes nothing, as every refusal does (`applier.py`, `Outcome`).

### 3.2 Its place in the vocabulary

`shift` joins vocabulary v1's closed list (`tile_and_client.md` §3.2, the `intent.kinds` contract) as a world action,
beside `strike` and `douse`. Its `kind_rank` is 30, with the world actions (`boundaries.md` §6.2 owns the values): a
door opened in the same tick as a strike on it resolves in log order, `apply_us`, then actor, then `seq`.

The name is `shift`, not `move`, because `move` is already a body's walking (step 5b). `use`, the slice's player verb,
is the client's or the game's word: it maps to `shift` for a movable region, and to other acts later. That mapping is
game code, not engine vocabulary.

### 3.3 The swept volume

A move must not pass through anything. The swept volume of an axis-aligned box translated by d is the box grown by d
along each axis: one box, exact in µm. It must not overlap, beyond `contact_tolerance_um`:
- any other solid region's present geometry (`subcell_solids.md` §4.1; until S1, its authored footprint, as
  `scene._check_no_solid_overlaps` judges today);
- any body (step 5b's actor table; until 5b, there is no body in `src/` to check, and the caller's bodies are the
  caller's, as the slice's are);
- the world's bounds.

A body in the way refuses the move. It is never pushed: pushing is dynamics (D32). `max_step_m` keeps the sweep
short, so one tick's move can't jump a thin wall that a long sweep would also have caught; the check catches it
anyway, because the sweep is the whole path.

## 4. What a move carries

### 4.1 One batch

A shift is applied as **one Topology batch** (`sim_core.md` §5.1): the region's cells at the old pose are destroyed,
its cells at the new pose are painted from its authored primitives translated by the pose, and the region's footprint
and centroid move by the same translation. `topology_version` bumps once. No step ever sees half a door.

This needs two things Topology doesn't have today:
- **A `Shift` request kind**, beside `Destroy`, `Paint` and `NameRegion` (`topology.py`). It carries the region, the
  old and new poses, and the remap of §4.2.
- **Topology as a writer of `temperature`** for the cells a shift paints. Today `temperature`'s writers are `heat` and
  construction (`fields.py`). §5.1 of `sim_core.md` and the registry gain that row.

### 4.2 Temperature and integrity: a conservative remap

A cell holds a temperature, and its material's ρc makes that an energy. A move must carry the region's energy with
it: a door heated by a fire on its alley face must arrive open with its hot face still hot. Copying temperatures cell
by cell works only for moves of whole cells. A move by 0.3 m on a 0.2 m grid lands between cells, so:

- **Each new cell takes the energy of the old cells it overlaps,** weighted by the volume of overlap between the new
  cell and the old cell translated by the move. For axis-aligned boxes the overlap is the product of three 1-D
  overlaps: exact, cheap and in a fixed order. This is the engine's own rule for depositing energy ("by exact cell
  average or volume overlap, never by whether the cell centre is inside", CLAUDE.md), applied to a move.
- **Integrity** is remapped by the same weights, as a volume-weighted mean. Whether that is right for a cracked part
  is a question for review (§10): averaging a damage state is the averaging-then-thresholding that `world_model.md` §3
  warns against.
- **The cells the region leaves** become air. They take the temperature of the air the region displaced at its new
  pose, by the same overlap weights, so the air's energy moves too. Air has no flow in Phase 1, so this is the only
  air the move touches.

### 4.3 The cell-count residual

Cells are a rendering of authored geometry (`scene.py`; `subcell_solids.md` §2.4). The same 1.2 m box translated by
0.1 m on a 0.2 m grid can cover a different number of cells, so its cell volume, and with it its mass and heat
capacity, changes with its pose. That isn't caused by moving: construction already varies with offset (the
voxelization aliasing in `subcell_solids.md` §2.4, B28). But a move makes it happen during play, while the region is
hot.

**The contract:** a shift conserves the region's energy exactly, to the rounding of one sum in fixed order. If the
cell volume changes, the remapped energy is spread over the new cells in proportion to their remapped energy, so the
profile keeps its shape and the total is held. The mass change is the voxelization's, recorded in the ledger as
`voxel_aliasing`, never hidden. Its size is measured at K1 and enters `docs/known_gaps.md` with numbers.

### 4.4 No rotation for cell regions

A cell region translates only. Rotating a voxel region by anything but 90° about an axis resamples every cell and
loses its shape at each turn, and a hinged door is thin, so it is an object (`subcell_solids.md` §2.2: under 0.4 m
thick). So:
- **Cell regions slide.** A sliding door, a shutter, a cart, a dumpster dragged across the floor.
- **Objects rotate**, from K2 (§6), through the `pose` quaternion the object store already reserves.

In a cyberpunk city the sliding door is the natural door anyway.

### 4.5 Heat sources move with their region

A fire on a region is the heat source `fire:<region>`, at the region's authored centroid (`applier._ignite`). In the
same window, the shift moves the source's `point_m` by the translation. A burning dumpster pulled away from the wall
takes its fire with it. The source table is the applier's to edit (`world.writing`), so this is the applier's half of
the act. The deposit caches miss on the new source value and rebuild, as for any re-ignite (`sim_core.md` §7).

### 4.6 Regions carved hollow

A region with air carved through it keeps its authored centroid, which may be in air (`docs/known_gaps.md`, "A
region carved hollow"). A movable region is refused at scene build if any carve overlaps it, so a door can't move a
hole with it, and this gap doesn't move. That limit is reviewed when S1's present geometry replaces footprints.

## 5. Bars

Every bar here is verification or determinism (CLAUDE.md, "Every outcome bar"); there is no new physical law, so there
is no validation bar.

| Bar | Kind | Test |
|---|---|---|
| Energy is conserved by a shift, to one rounding of a fixed-order sum | verification | the region's and the displaced air's energy before and after, at 0.2, 0.1 and 0.05 m, for whole-cell and sub-cell moves |
| A shift by whole cells copies temperatures exactly | verification | bit-identical temperatures after a translation by k·dx |
| Shift there and back by whole cells is bit-identical to never moving | determinism | the digest before and after |
| A moved fire's flux at a point in metres agrees across grids | cross-grid | the deposit's own cross-grid bar, at the new pose |
| A door's outcome class (blocks a body or not) agrees across grids | cross-grid | at the three grids and several offsets |
| A log with shifts replays bit-identically | determinism | `tests/test_determinism.py`'s pattern |
| Every refusal path, at stage 1 and stage 2 | trust boundary | a gate-registry row (`scripts/lint_gates.py`) |
| The cell-volume residual, measured | Known gap | measured at K1 (§4.3) |

The bar for the remap's sub-cell error, if any test needs one beyond conservation, is derived from the overlap
weights' exactness at K1, never a round number.

## 6. Landing order, and the object store

### 6.1 Two steps

| Step | Lands | After |
|---|---|---|
| **K1. Cell regions slide** | §2 to §5; the `shift` act; the scene's `movable` block | step 5a's intent log (PR 4b), so the log carries `shift` from its first golden |
| **K2. Objects take poses** | the object store's `pose` becomes writable through `shift`, with rotation | `subcell_solids.md` S1 |

**K1 does not wait for the object store.** The object store is the natural home for moving things, because an
object's temperature lives in its own frame: moving it changes its pose and nothing else, with no remap. But the
store lands after `fire_solid.md` 6.0b on the Phase 2 line (`subcell_solids.md` §1, §13), months away. Cell regions
are not a stopgap: anything at least 0.4 m thick stays cells for good (`subcell_solids.md` §2.2), so a thick sliding
door, a cart or a solid block needs K1 regardless.

**What K1 can't give slice 2:** a thin hinged door or a thin-walled dumpster. Both are objects under the sub-cell
rule. Slice 2 uses a sliding door 0.4 m thick and a dumpster authored as a solid block, each a cell region, and its plan
says so.

### 6.2 What K2 changes elsewhere

- `subcell_solids.md` §3.1: "`pose` ... fixed at identity until D32" becomes "until K2"; §3.1's "Geometry stays
  immutable until D32" likewise.
- `subcell_solids.md` §6: a door object's pose decides whether it blocks an opening; the blocked area is recomputed
  in the shift's batch, which already bumps `topology_version`.
- `fire_solid.md` §1.1: "Geometry is immutable in 6.0–6.1" stays true for 6.0–6.1; K2 lands after.
- Contact rows rebuild on the shift's `topology_version` bump, as on any topology change (`fire_solid.md` §1.1).

## 7. Formats

| Format | Change | Owner of the format |
|---|---|---|
| Scene | a `movable` block per region: `poses`, `travel_m`, `max_step_m`; a version bump; older scenes read unchanged | `scene.py`'s schema (`schema.py`) |
| Action limits | `shift_max_m` | `data/world/` limits |
| Log record | kind `shift`, params `to` or `by_um` (integers: the log never carries a float the replay must re-quantize) | `boundaries.md` §6.2 |
| Digest | each movable region's `pose_um`, in sorted key order | `sim_core.md` §9 |
| Save | `pose_um` per movable region; a save without it is at the authored pose | step 9's save v0 |
| Snapshot | the region's pose in mm, so the client draws the move | `client_rendering.md` §4.1, via step 7 |
| Refusal codes | `not_movable`, `out_of_travel`, appended | `refusals.py` |

The log carries `by_um`, the quantized translation, not `by_m`: stage 1 quantizes once, and the record is what was
applied. A replay never repeats the rounding.

## 8. NPCs and the membrane

- **What changes for an NPC today:** a region's footprint and centroid move, so every reading built from a region in
  metres follows it (`frames.Frame.reading`). Nothing else in the membrane changes.
- **No new affordance in K1.** NPCs act through `strike`, `ignite` and `extinguish` (`bridge.py`'s pinned
  affordances). Whether an NPC may `shift` (open a door, drag a dumpster) is a separate change to the SEM surface, with
  a Bio-faithful review: what an agent learns from a door that opens when it pushes is a real learning question
  (affordance discovery), and Maxim's `AffordanceSchema` carries it. It is listed in §10.
- **What NPCs sense of motion** (seeing a door open, hearing it) is `sem_stimuli.md`'s, with D32's research.

## 9. The slice, and what "tested in the slice" means

The slice runs on `Simulation` (`spikes/slice/`, since #68). Once K1 merges, slice 2's `use` on the door or the
dumpster becomes a `shift` record through the slice's server, and the slice's tests replay it. That is the owner's
"test it in the slice": the real engine path, played.

The slice's own spike code (its body, its vendor, its client) stays spike code. The slice's player body is not
`src/`'s, so K1's body check (§3.3) has no body to check in the slice until 5b. The slice checks its own body against
the region's swept volume, and its plan says so.

## 10. Open questions for review

1. **Integrity's remap** (§4.2): a volume-weighted mean, or the minimum over the overlapped cells, or carrying
   damage only on whole-cell moves? The mean averages a damage state; the minimum spreads a crack.
2. **The residual rule** (§4.3): spread proportionally, or refuse a shift whose cell volume changes by more than a
   stated fraction? Refusing would make a move succeed at one grid and fail at another, which the resolution rule
   forbids, so this draft spreads.
3. **Rank** (§3.2): `shift` at 30 with the world actions, or its own rank between moves (20) and the world actions,
   so a door opened and walked through in one tick resolves in that order?
4. **An NPC affordance** (§8): in K1, later, or never without D32?
5. **Speed:** `max_step_m` per act bounds a tick's travel. Should the engine also hold a region's speed (a door takes
   a second to open) as a multi-tick path, as `move_to` is for bodies, or is that the caller's job?
6. **Bodies on top** (§3.3): a body standing on a cart that slides isn't carried. Refuse the move, or allow it and let
   the body stay put (it then falls through nothing, since there is no gravity on bodies yet)?
