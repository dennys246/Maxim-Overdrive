# Kinematic poses: moving regions (design, 2026-11-25, fold 2: paper rounds closed)

The owner ruled that slice 2 tests moving and toggling regions in the engine, not in spike code (`reviews/slice2/
rulings.md` R2, on `phase1/slice2-design`). Round 1 (`reviews/kinematics/`, seven lenses) found that moves of a whole
number of cells are exact, and that moves of part of a cell are not. The owner's rulings on that round are
`reviews/kinematics/rulings.md` KR1–KR4: cell regions move in whole steps of 0.2 m; the door slides in slice 2 and the
dumpster waits for objects; K1 lands after step 5b; and moves of any distance are taken up when the object store is
available. On the delta round (`reviews/kinematics/delta1_*.md`) the owner closed the paper rounds (KR5, B33) and
ruled that a movable region runs in a declared track (KR6).

This document holds the contract: the pose, the act, what a move does to cells, its bars, its formats and the order
in which it lands beside the sub-cell object store. Reviewed before code (`docs/code_review.md`, "Design reviews"),
Bio-faithful among its lenses.

## 1. Scope

### 1.1 Kinematic, not dynamic

In a game engine, a **dynamic** body moves because forces act on it and a solver integrates them. A **kinematic**
body moves because something sets its pose: a script, an animation, a lift's path. It takes no forces and gives none
back, but it still occupies space and blocks. Games use kinematic bodies for doors and lifts because those must go
exactly where the designer says, on every machine.

This design is kinematic only. There is no mass, force, friction, pushing, carrying or toppling: those stay with
D32's research line (`decisions/world_model.md` D32). D38 records that this design answers one of D32's questions
for cell regions only (a moving cell region is a permutation of cells, §4) and leaves the rest of D32 open.

### 1.2 Two steps

- **K1, cell regions slide** (§2–§6). A named solid box translates along one axis in whole steps of 0.2 m. Every
  cell's state moves with it, verbatim.
- **K2, objects take poses** (§7.2). After the object store (`subcell_solids.md` S1), an object's pose changes by any
  distance, with rotation, and nothing about its state is resampled. That is the alternative KR4 keeps.

### 1.3 What it doesn't decide

- Dynamics (D32).
- What an NPC perceives of a move, and whether NPCs may move things (§8 gives the rules and the trigger).
- Locks and per-target authority, such as a door that needs a key card or the slice 2 AI locking its door. K1's rule
  is that any actor in reach may shift any movable region (§3.4). A lock is a later change, triggered by slice 2's
  plan needing one.
- Zones and openings. `subcell_solids.md` §6 owns how a part blocks an opening; §7.2 notes where a pose feeds it.

## 2. The movable region

### 2.1 The step quantum

**A move is a whole number of steps of 0.2 m** (`STEP_UM = 200_000`), the spacing of the coarsest verification grid
(`world_model.md` §1.1). Every verification grid's spacing divides it (1, 2 or 4 cells), and cells start at the world
origin (`geometry.py`), so a step is a whole number of cells on every grid. The rule is in metres, never "one cell of
this run", so it holds the resolution rule: every grid sees the same motion.

### 2.2 What a scene may mark movable

A scene marks a named region movable with a `movable` block (§6) on the region's one primitive, beside its `name`.
The region must be:
- **one axis-aligned box**, solid, not fuel, with every face on the 0.2 m lattice (each bound a multiple of
  `STEP_UM` in µm). On the lattice the box's cells are exactly the box on every grid, so its voxelization has no
  knife edge (B28). A door shut flush against a frame that is also on the lattice leaves no gap on any grid; a frame
  off the lattice can leave a slot that differs by grid, which K1 measures;
- **at least 0.4 m thick on every axis**, so it stays cells after S1 and meets the thin-feature rule. A thinner or a
  fuel part is an object after S1 and 6.0a, and moves only from K2 (§7.2);
- **free of carves**: no carve overlaps its track (§2.3), since a carve would cut the moving box.

The block gives:
- **`axis`**: `x`, `y` or `z`, the one axis it slides along;
- **`travel_m`**: `[min, max]`, its allowed offsets from the authored position along the axis, each a multiple of
  0.2 m, min ≤ 0 ≤ max;
- **`poses`** (optional): up to 8 named offsets along the axis, each a multiple of 0.2 m within `travel_m`. A door
  authors `closed: 0` and `open: 1.0`. Pose names follow the region-name rule (`grid.REGION_NAME`), match exactly and
  are unique within the region;
- **`max_step_m`**: the most it moves in one act, a multiple of 0.2 m, at least 0.2 m. `shift_max_m` bounds every
  act as well, at stage 1 for `steps` and at stage 2 for `to` (§3.1), so the scene never needs the action limits to
  build.

Scene build refuses:
- `not_movable`: a block on an unnamed primitive or an air region, a non-box, a box off the lattice, a part thinner than
  0.4 m, a fuel part, or a carve in its track;
- `out_of_range`: a bound not a multiple of 0.2 m, min above max, a pose outside the travel, a pose name off the
  rule or repeated, more than 8 poses, more than 16 movable regions in a scene, or a region larger than 8 m³. These
  caps are the scene format's own, like its list caps, so a scene's legality doesn't depend on another file;
- `outside_extent`: any travel that leaves the world;
- `space_taken`: any solid primitive other than the region itself, named or not, whose authored shape overlaps the
  region's track (§2.3), judged in µm, and any **two tracks that overlap**. Two movable regions never share space, so
  one can't move into the other's path.

Walls around a sliding door are authored as separate boxes around the opening and the pocket the door slides into,
not as a wall with a carve: a carved wall's footprint is its bounding box, which contains the door
(`scene._check_no_solid_overlaps`).

### 2.3 The track

A movable region's **track** is the box it can ever occupy: its authored box swept along its axis over the whole of
`travel_m`, in µm, on the lattice. The track is reserved space, decided in metres, never in cells (KR6):
- scene build refuses any other solid, and any other track, in it (§2.2);
- `imagine`, `place` and the admin material edit (`boundaries.md` §6.1) refuse anything solid that overlaps any
  track (`space_taken`). Every world edit that can make a cell solid checks the tracks;
- the cells in a track are, at every grid and every tick, the region's own or air no solid region owns.

So whether a path is clear never depends on how an obstacle's edge falls on the cells. A track reserves space: a
player can't jam a door with an imagined crate. K2's review revisits that with the step (§7.2).

### 2.4 The pose and where it lives

**`pose_um`** is one int64 per movable region: its offset along its axis from the authored position, a multiple of
`STEP_UM`, zero at construction. It is the region's one position state:
- It lives in the **region table** (`grid.Region`), beside the cells, so a window that rolls back rolls the pose back
  with the cells, and the `regions` field's registry entry (writers Topology and construction) covers it.
- The region's **present footprint** is derived from the authored footprint plus `pose_um`, by one accessor that
  recomputes it from integers each time. Nothing adds a translation to a float, so moving there and back returns the
  exact authored footprint. The authored footprint stays as it is (`sim_core.md` §7).
- Every reader that asks where a region is (the applier's target and reach checks, strike points, `imagine`'s world
  rules, the torch pilot's candidates, fire_solid's contact) reads the present footprint. §10 lists those revisions.

The movable block itself (axis, travel, poses, max step) is authored data: it is carried from the scene into the
region table at construction, never changes, and is the scene's to save and digest (§6).

## 3. The act: `shift`

### 3.1 Parameters

`shift` targets a movable region and takes exactly one of:
- **`steps`**: a non-zero integer, the signed number of 0.2 m steps along the region's axis;
- **`to`**: a pose name. The region moves toward that pose by the smallest of `max_step_m`, `shift_max_m` and the
  distance left, so a door opens over several acts and each act is one bounded step.

Stage 1 (`intents.parse_action`) checks the shape: exactly one of the two, `steps` a whole number with
`|steps| × STEP_UM ≤ shift_max_um` (the limit is converted to whole µm once, at load, by
`geometry.whole_micrometres`; no float product is compared), and `to` under the region-name rule. A zero, a float, both or neither are refused at
stage 1 (`out_of_range`, `not_int`, `bad_shape`). All arithmetic is on integers; there is no quantization to disagree
about.

A `to` naming the pose the region is already at is applied as no motion: no batch, no version change.

### 3.2 Stage 2: every refusal is decided before any write

Stage 2 reads the world as it stands and refuses, in this order:
1. the actor has no body (`no_body`); its body is farther than reach from the target region's present footprint, or
   the target is no region (`out_of_reach`; reach is `tile_and_client.md` §2.1's). Reach comes first, so an actor
   out of reach learns nothing about the region, not even whether its name exists;
2. the target isn't movable (`not_movable`); `to` names no pose of it (`unknown_pose`);
3. the region has already moved this tick (`moved_this_tick`): at most one shift per region per tick;
4. the new pose is outside `travel_m` (`out_of_travel`), or the step exceeds `max_step_m` (`over_max_step`);
5. a live pilot targets the region (`pilot_on_target`): a torch held to a door doesn't move with it, so the door
   can't move from under it;
6. a body is in the way (`space_taken`, §3.3). This tells the actor that the door met something, as pushing a real
   door would, and never what or where. For an NPC it is a receipt under §8's rule.

Every refusal is decided before the first write, so a refusal changes nothing, and the batch that follows cannot
refuse: an inconsistency inside it is a programming error that fails loudly, never a refusal. That keeps one actor's
bad shift from rolling back the rest of the tick.

### 3.3 The swept box

The swept box is the hull of the region's box before and after the move: one box along the axis, from the lowest
face to the highest, so a gap between the two boxes is checked too. It lies inside the track, so no solid, crater or
object can be in it (§2.3). What stage 2 checks is **bodies** (from 5b), in µm against their authored shapes, never in
cells: a body inside the swept box, or standing on the region's top face, refuses the move. Bodies are never pushed or
carried.

The cell invariant (every cell in the swept box is the region's own or air no solid owns) is asserted by the batch.
A breach is a programming error that fails loudly, never a refusal, because the track rule makes it unreachable.

### 3.4 Its place in the vocabulary

- **Vocabulary:** `shift` is the first kind after v1, so it lands as **action vocabulary v2**, with the log header's
  vocabulary version bumped. A log recorded before K1 is refused by a K1 build: its header's action-limits digest no
  longer matches (§6, "What K1 breaks"), and the limits format is repo-only, so nothing migrates it. A build before K1 refuses a v2 log by its version, never as an
  `unknown_kind` (`tile_and_client.md` §3.2 owns the list, `boundaries.md` §6.3 the header).
- **Rank:** `kind_rank` 30, with the world actions. A strike and a shift on one door in one tick resolve in log order
  (`boundaries.md` §6.2 owns the ranks).
- **Authority:** any actor with a body in reach may shift any movable region.
- **Name:** `shift`, because `move` is a body's walking. A client's or the game's `use` maps to `shift` for a movable
  region: that mapping is game code.
- **Target:** the record names the region, as `strike`'s does. K1 adds no client message. A client names no region
  (`tile_and_client.md` §3.3), so when `use` reaches the wire at step 7, step 7's contract states how a point becomes a
  record; if that adds a point-targeted form, it is a new vocabulary version, not an edit of v2.

## 4. What a move does

### 4.1 A move is a permutation of the swept box

The applier's stage 2 decides (§3.2) and appends one input, a **shift** (region, steps), as `loads` are appended
for a strike. Its one resolver is a new law, **`kinematics`**, which runs per record, as `damage.loads` does, so the
next record's stage 2 sees the moved door (`sim_core.md` §5.1, "Strikes resolve on their own tick"). The law returns
one world-edit request, `Shift(region, steps)`, in its `Changes`, as damage returns `Destroy`, and Topology applies it
as that law's batch. The applier never touches Topology. Topology applies it:
- Along the axis, the swept box's cells are **rotated cyclically** by the move's length in cells. The region's cells
  advance by the move, and the air cells it displaces fill, as a block in their own order, the cells it vacates.
- **Every per-cell value moves with its cell, verbatim:** `material`, `original_material`, `integrity`,
  `temperature` and region membership. A cell field a later step adds moves too when its registry entry says so. Nothing is
  averaged, repainted or computed.
- The region's `pose_um` changes by the move. `topology_version` bumps once.

So:
- **A crater moves with its door.** A destroyed cell stays the region's, with its air material and solid original,
  so a breached door slid open still reads breached to every sensor and in the client.
- **Every region keeps its cell count.** The air a door displaces keeps its region labels, so a room's cells stay a
  room's. A room's mean is over the same number of cells after a move, but some of them now sit elsewhere in the
  track: the labels move with the air. K1 measures how far that parts an air region's cells from its footprint.
- **Energy and every other per-cell total is conserved exactly,** because a permutation conserves every sum. No
  remap, no residual, no energy reference.
- **There and back is the identity:** the return move rotates the same box back.
- **No outcome is computed outside a law.** Topology moves values; the laws compute what follows from them on the
  next substep.

Topology becomes a writer of `temperature`, for permutation only. The registry gains the `shifts` input (appended by
the applier, resolved by `kinematics`) and `kinematics` in the law tuple; §10 lists the revisions.

### 4.2 What the move doesn't model

- **The air doesn't flow around the door.** The displaced air arrives in the vacated cells at once, in one tick. A
  0.2 m step of a 1.0 × 2.2 m door moves 0.44 m³ of air from its leading face to its trailing one. Phase 1 has no
  air flow, so this is the honest limit. It enters `docs/known_gaps.md` at K1 with that number.
- **Motion is stepped.** The server's door moves 0.2 m per act. Smoothing on screen is the client's (§6, snapshot).
- **Sources don't move.** After 5b the only heat sources on regions are pilots, and a pilot refuses the move (§3.2).
  Before 6.0b no fire is attached to a region otherwise. A burning part that moves is an object, from K2.

### 4.3 Caches and cost

A move changes `material`'s version, so face conductances, deposit weights and region reductions rebuild, keyed as
`sim_core.md` §7 says. The move itself costs the swept box's cells, at most a track's worth (8 m³ plus its travel), never
the whole grid. Shifts per tick are bounded by the scene's 16 movable regions (one per region per tick, §3.2). `work.py` gains a
`cells_shifted` counter, so a B5 budget can be set from measurement (`sim_core.md` §10 owns the counters).

## 5. Bars

Every bar is verification or determinism: there is no new physical law.

| Bar | Kind | How it can fail |
|---|---|---|
| A shift by k steps leaves every cell field in the swept box equal, bit for bit, to an independent reference (`numpy.roll` of the box along the axis), at 0.2, 0.1 and 0.05 m | verification | any remap, repaint or average |
| Any sequence of shifts and its reverse leaves every cell field and the region table bit-identical to never moving (Hypothesis over sequences) | determinism | a float footprint, a lost label |
| Every region's cell count is invariant under any sequence of shifts (Hypothesis) | verification | an air region losing cells |
| Strike a door, slide it open: `region_breached` reads 1, and the crater's cells are their pre-image moved | verification | a heal |
| The same scene and shift sequence give the same outcome and refusal sequence, and the same present footprint, at the three grids | cross-grid | a grid-dependent sweep |
| Any solid primitive, named or not, overlapping a track refuses the scene, and any imagined object overlapping one is refused, at the three grids alike (Hypothesis over placements, including edges off the lattice) | trust boundary, cross-grid | a check in cells |
| A body in the swept box refuses the move and changes nothing | trust boundary | a check that misses bodies |
| A refused shift leaves the tick's other records applied | determinism | a refusal raised inside the batch |
| A log with shifts replays bit-identically | determinism | `tests/test_determinism.py`'s pattern |
| Every stage-1, stage-2, scene and save refusal path | trust boundary | a row in the gate registry (`scripts/lint_gates.py`) |

The second bar compares cell fields, the region table and the sources, not the tick digest's header: a there-and-back
move bumps `topology_version` twice by design. Each bar is proved by deleting what it guards before it counts.

## 6. Formats

| Format | Change | Owner |
|---|---|---|
| Scene | version bump; the `movable` block (§2.2), its caps and refusals. The scene format is repo-only, so there is no migration: K1's commit rewrites every scene in the repository at the new version. The `movable` block is in the scene's digest, which the replay header names; the tick digest carries only the pose | `scene.py`'s schema (`schema.py`) |
| Action limits (`actions.yaml`) | version bump; `shift_max_m`, a multiple of 0.2 m and at least 0.2 m, refused at load (`out_of_range`) as `max_step_m` is (§2.2), so a `to` act sized by it is whole steps (§3.1) | `limits.py` |
| Action vocabulary and log | v2 adds `shift {steps}` or `shift {to}`; the record holds the parameters as parsed, integers or a name | `tile_and_client.md` §3.2, `boundaries.md` §6.2–§6.3 |
| Refusal codes | stage 2, `intent_result`, logged: `not_movable`, `unknown_pose`, `out_of_travel`, `over_max_step`, `moved_this_tick`, `pilot_on_target` appended; `out_of_reach` widened to a target that is no region (§3.2 item 1), so a name can't be probed from afar; `space_taken` gains a row (it is `place`'s today). At scene build `not_movable`, `out_of_range`, `outside_extent` and `space_taken` are scene refusals | `tile_and_client.md` §3.4 |
| Tick digest | each movable region's entry in the region member carries `pose_um`, a signed integer (§9 gains a signed encoding); a scene with no movable region digests as before | `sim_core.md` §9 |
| Save | `pose_um` per movable region, required when the scene has one. The loader refuses a pose that isn't a whole step, lies outside the travel, or disagrees with the saved cells | step 9's save v0 |
| Published frame and snapshot | the frame carries each movable region's `pose_um`, so the client can draw a step as a slide. The carrier and version are the snapshot owner's, decided at K1. Until it lands, a move shows as a jump | `client_rendering.md` §4.1–§4.2 |

**What K1 breaks:** the action-limits digest and the law tuple (every replay header names both; `kinematics` joins
the tuple), the scene version, and the vocabulary version. K1's commit
regenerates the replay goldens that 5a's PR 4b and 5b record, and says so, as `sim_core.md` §12 asks.

## 7. Landing order, and the object store

### 7.1 K1

K1 lands **after step 5b**, which brings bodies to collide with and vocabulary v1 to follow. 5b is open and not
started, and planning assigns it (`roadmap.md`, step 5b). So K1 has no date yet, and slice 2's door can't be promised
until planning schedules 5b.

### 7.2 K2: when the object store is available

The object store (`subcell_solids.md`) keeps a part's state in the part's own frame. Moving a part then changes its
pose and nothing else: no cell is resampled, so a move of any distance is honest at every grid. That is the
alternative the owner kept (KR4). It becomes available when **S1** lands, on the Phase 2 line after `fire_solid.md`
6.0b. **K2** then takes it up:
- objects take poses in µm, of any distance, with rotation about any axis;
- fuel parts move, so the burning dumpster can be pulled off the wall: K2's showcase in the slice;
- thin parts move, so a hinged door is possible.

**At K2, KR1 is revisited.** The question for the owner then: whether a part marked `movable` becomes an object at
any thickness, as fuel is (`subcell_solids.md` §2.2), so that every moving part moves by pose and the 0.2 m step goes
away. The trigger is K2's design review. Until then K1's step stays.

K2 needs revisions that K1 doesn't, each the owner section's to make:
- `subcell_solids.md` §3.1 ("`pose` fixed at identity until D32") and §11.4 (the save refuses a non-identity pose)
  become "until K2"; S2's tiles and S4's statics are reviewed for identity poses;
- `subcell_solids.md` §2.3 gains a row: between S1 and K2, a part under 0.4 m is an object and can't be movable,
  while a 0.4 m part can. Scene build refuses `movable` on an object part (`not_movable`), with text that names the
  thickness. A strict red gate holds the row and flips at K2;
- `subcell_solids.md` §6: an object's pose decides whether it blocks an opening, recomputed in the shift's batch;
- `torch_pilot.md` §2: a pilot's `centre_m` on a moving object is held in the object's frame;
- K2's refusals stay free of representation (`subcell_solids.md` §11.3): a rotation is refused or applied the same
  way for a 0.39 m and a 0.41 m part.

## 8. NPCs and the membrane

- **Readings keep their meaning.** A reading over a region reduces over its cells (`frames.Frame.reading`). A move
  keeps every region's cell count and carries each cell's state, so a door's integrity and breach read the same
  after it slides, and a room's mean is over the same number of cells, some relocated within the track (§4.1).
- **NPCs can't shift in K1.** From 5b an NPC acts through its per-actor body modulator and the agent adapter
  (`tile_and_client.md` §3.2, DC-S7; `boundaries.md` §7.2), and every entry an NPC act can take refuses a kind its
  actor's affordances don't declare, before `parse_action`. `shift` is declared for no NPC in K1. K1's test drives
  each of those entries, `StructureModulator.execute` included, with a `shift` and sees it refused.
- **Never perceivable** (in the class of `subcell_solids.md` §9): `pose_um`, pose names, `travel_m`, `axis` and
  `max_step_m`. A door's state reaches an NPC only through a stimulus at a receptor: seeing the opening, or heat
  through the doorway. Maxim's archetype mapping (a `mechanism_state` sensor, `activate`, `open`) is an analog we
  don't adopt: such a sensor reads the door's state from anywhere.
- **Refusals are receipts.** Every stage-2 shift refusal after `no_body` depends on its target, so it goes through
  `sem_stimuli.md` §6.2's receipt rule and joins T11's sweep before any NPC can send one. `space_taken` never says
  what is in the way.
- **The NPC `shift`'s trigger:** the first perception row that can carry a door's change (vision or contact),
  target-independent receipts, and an outcome valence that is neutral when nothing was sensed (`npcs_and_sem.md`,
  "Valence per D53"). Not D32: kinematics is perceivable without dynamics. An AI opening a door through its own
  wiring acts through its effector (Maxim's body-part path), a separate affordance from a person sliding it.
- **A trigger fires.** K1 lets a body stand next to, or be refused by, a moving part, which is `subcell_solids.md`
  §9's trigger for a contact or motion row. It is recorded there as a deferral owned by `sem_stimuli.md`, with K1 as
  the trigger.

## 9. Slice 2

- **The door slides; the dumpster stays** (KR2). Slice 2's door is a movable box at least 0.4 m thick, on the
  0.2 m lattice, sliding into a pocket between separately authored wall boxes. The dumpster is fuel, fixed until K2.
- **Its `use` is a `shift`** through the slice's server, and the slice's tests replay it: the engine path, played.
  The slice handles a refused shift as an outcome it shows, never as a crash.
- **What it still lacks:** slice 2's door affects heat only through cells: the room and the alley exchange heat by
  conduction through the opening, with no air flow (§4.2). A lock for the AI is out of K1 (§1.3).
- **Its date** is K1's (§7.1).

## 10. Revisions this design requires

Each is made in its owner section, in K1's branch unless marked K2 (§7.2 lists K2's):
- `sim_core.md` §5.1: the `Shift` request; Topology writes `temperature`, and existing cells' `integrity` (today
  "a new cell's value" only), by permutation only. Whether Topology moves every future cell field is §6's to state
  for each field as it joins. §6: the registry row.
  §7: the present footprint beside the authored one. §9: the pose in the region member. §14: vocabulary v2.
- `tile_and_client.md` §3.2: v2 and `shift` in the `intent.kinds` marker. §3.4: the new codes' rows, `space_taken`'s, and `out_of_reach`'s widened meaning; its rows are by step, and `shift`'s check order is §3.2's. §3.2 (DC-S7): the body
  modulator refuses undeclared kinds.
- `boundaries.md` §6.1: the admin material edit checks tracks. §7.2: the adapter refuses undeclared kinds.
- `boundaries.md` §6.2: `shift` among the rank-30 kinds. §6.3: the header's vocabulary version.
- `world_model.md` §5 and `world_v2.md` §2.4: a region's present footprint is derived from its pose.
- `decisions/world_model.md`: D38.
- `torch_pilot.md` §3, `fire_solid.md` §1.3 and `imagination._within_world_rules`: present geometry.
- `subcell_solids.md` §9: the contact and motion trigger (§8).
- **At S1,** `subcell_solids.md` §3.1 and §4.1: a movable cell region's `region_geometry` and its `craters` are held
  in the region's frame and posed by `pose_um`, so present geometry, statics, zone openings and mass follow the cells.
  S1's review must carry this; without it a slid door's craters stay where it was, round 1's heal in the metric
  layer.
- `imagination.py` and `subcell_solids.md` §8 (`place`): refuse overlap with a track (§2.3).
- `sim_core.md` §5: `kinematics` in the law tuple.
- `long_term_features.md`, "Structure and motion": this design exists.
- `roadmap.md`: K1 and K2 rows.
- `docs/known_gaps.md`: the displaced air (§4.2), at K1.

## 11. Open questions for the delta round

1. Is a lattice-aligned box too strict for authoring? It removes B28's knife edge for moving parts, at the cost that
   a movable part's faces sit on 0.2 m planes.
2. Should `to` toward a pose be one act per step (this draft), or should the engine hold a target and step toward
   it each tick? Holding one is engine state to save and digest, and it lets a door open with one intent.
3. Does a body standing on a cart need its own refusal code, or is `space_taken` honest enough?
