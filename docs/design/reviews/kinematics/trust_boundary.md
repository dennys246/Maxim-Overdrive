# Kinematic poses: Trust boundary lens (round 1, on b5cf8e0)

Reviewer: Trust boundary lens, pre-code design review. Read against `docs/design/kinematics.md` at b5cf8e0 and the
code on that commit. Question: can untrusted input (a client, an NPC's tool call through the membrane, an
LLM-authored scene, a save or log from a stranger's machine) make a shift crash, half-apply, exceed a budget, change
the world in a way no physics explains, or reveal hidden state?

## Summary

The act's shape is sound: one typed act, two stages, a refusal changes nothing, the log carries integers. But three
defects let untrusted input change the world in ways the contract doesn't allow, and they sit in the contract, not
the mechanism:

- the repaint "from its authored primitives" (§4.1) turns a shift into a repair: destroyed and charred cells come
  back whole;
- the swept-volume check (§3.3) and the build check (§2.1) look at named regions only, and Topology's paint takes
  any cell it covers, so a shift can erase an unnamed wall;
- §8 says NPCs get no `shift` in K1, but the membrane parses any name in the stage-1 vocabulary, so adding `shift` to
  `parse_action` gives it to every NPC.

Below those: most stage-1 and scene-block rejection paths are unnamed, an O(cells) act has no cap, refusals measure
what is behind a closed door, and §1.3's authority table has no per-target rule. Registry rows are at the end.

Counts: 3 BLOCKER, 12 SHOULD-FIX, 5 NIT.

## BLOCKER

### T1. A shift repairs what it moves (§4.1)

- **Defect.** §4.1 (kinematics.md:117-119): "its cells at the new pose are painted from its authored primitives
  translated by the pose". A `Paint` sets `material` and `original_material` to the authored material and
  `integrity` to 1.0 (`grid.py:400-402`). §4.2 remaps temperature and integrity, but nothing in §4 carries
  **material**: a cell a strike destroyed (air inside the region's authored shape) or a char cell is repainted as
  authored wood or steel. The destroyed volume and the char are lost, and the "new" solid cells get energy by §4.3's
  proportional spread, so §5's conservation bar can pass while mass appears from nothing.
- **Failure scenario.** A guard breaches the sliding door with strikes. A player sends `shift {by_m: [0, 0.2, 0]}`
  then `[0, -0.2, 0]`. The door is whole again, at full mass, with the breach gone. With T5's zero shift, one act
  does it. An NPC (T3) can heal any movable cover it stands behind. No bar in §5 catches it: the energy test holds,
  and "there and back is bit-identical to never moving" is only tested on an undamaged door.
- **What the contract must say.** What a shift carries for material, original material and destroyed cells, and a
  bar that a damaged region shifted there and back keeps its damage. (Unverified: no fix proposed; the remap's
  shape is the author's.)

### T2. The sweep and the build check miss unnamed solids, and the paint takes their cells (§2.1, §3.3)

- **Defect.** §3.3 (kinematics.md:102-107) checks the sweep against "any other solid region's present geometry
  ... until S1, its authored footprint, as `scene._check_no_solid_overlaps` judges today". Only named primitives are
  regions. `_check_no_solid_overlaps` skips an earlier primitive with no name (`scene.py:178`, `if earlier.name and
  ...`), so the build already lets a named door overlap an earlier unnamed wall, and an unnamed solid has no
  footprint for the runtime sweep to test. Topology's paint "takes cells from any earlier region"
  (`grid.py:266-267`) and writes every masked cell regardless of what is there (`grid.py:402`); `place`, by
  contrast, checks occupancy of every solid cell (`imagination.py:150-152`).
- **Failure scenario.** A scene (LLM-authored, or from a stranger's save) has an unnamed concrete wall. A client
  drags the dumpster into it with `by_m`. The sweep sees no region, so the shift applies; the paint overwrites the
  wall's cells with steel; the next shift destroys them to air. Two acts cut a hole in a wall that no strike or fire
  made, and energy and mass are not conserved. The same holds for any solid cell left unowned when a later unnamed
  solid painted over part of a region.
- **What the contract must say.** Which solid geometry a sweep and a pose are judged against (every solid, named or
  not), and that a shift's paint never takes a solid cell from anything else, with a stage-2 refusal path that is a
  function of authored geometry (the resolution rule forbids judging by cells). Unverified.

### T3. The membrane would let every NPC shift in K1 (§8)

- **Defect.** §8 (kinematics.md:246-249): "No new affordance in K1. NPCs act through `strike`, `ignite` and
  `extinguish` (`bridge.py`'s pinned affordances)." But `StructureModulator.execute` never consults its
  `affordances` (`bridge.py:137-155`); it hands any affordance name straight to `parse_action`
  (`bridge.py:178`), which accepts every key of `_ALLOWED_PARAMS` (`intents.py:96-102, 127`), then submits it
  (`bridge.py:199`). §3.1 adds `shift` to `parse_action`.
- **Failure scenario.** K1 lands. An NPC's LLM emits `structure.execute("shift", {"to": "open"})` on the door's
  modulator (Maxim's tool layer passes the name through; nothing in this repo pins it). The door opens. The doc's
  claim that NPC shifting waits for a Bio-faithful review is false on the shipped path, and no test says so.
- **What the contract must say.** That the membrane's allowlist is its own closed set, separate from stage 1's
  vocabulary, and the refusal (code and test) for a `shift` through it in K1. Verified by reading only; not run.

## SHOULD-FIX

### T4. `to` has no stage-1 rule and no stage-2 code (§3.1)

- **Defect.** `to` is the first string parameter in the action vocabulary; `parse_action` today reads only numbers
  (`intents.py:105-114`). §3.1 (kinematics.md:76-85) names no type, length, character rule or normalisation for it,
  no code for an unknown pose (stage 1 can't know pose names, and `out_of_travel` is defined for a translation), and
  no code for both `to` and `by_m` or neither. The record's `params` are "the typed canonical form after stage 1"
  (`boundaries.md` §6.2), and stage-2 refusals are logged (tile §3.4), so whatever string survives stage 1 is
  written to the log and echoed in `Outcome.params` (`applier.py:72`).
- **Failure scenario.** An LLM sends `to: "Open"`, `to: " open"`, a 60 KB string or one with control characters.
  Unbounded, it reaches the log of every replay; normalised in one place and not another, `"Open"` opens the door in
  a live run and is refused in a reader that compares exactly. A pose named `self` or the same as a region name is
  allowed by nothing and refused by nothing.
- **What the contract must say.** The pose-name rule (one of the existing ones: `REGION_NAME`, `Identity`), whether
  matching is exact or under `entity_key`, uniqueness of a region's pose names under that rule, and the codes for
  unknown pose, both, and neither.

### T5. A zero, tiny or boundary `by_m` is unspecified (§3.1, §7)

- **Defect.** `by_m` of `[-0.0, 0, 0]` or `[4e-7, 0, 0]` quantizes to (0, 0, 0) µm (rint; checked: `round(4e-7 * 1e6)
  == 0`). The doc doesn't say whether a zero shift is refused or applied. Applied, it is a full Topology batch, a
  `topology_version` bump that rebuilds contact rows and deposit caches (§4.5, §6.2), and with T1 a repair. "Length"
  is not defined (Euclidean, per axis), nor whether the ceiling is judged on the floats or on `by_um`; the applier
  re-runs `action.check` at stage 2 (`applier.py:74`) on the logged integers, so a float check at stage 1 and an
  integer one at stage 2 can disagree at the ceiling. Bounding before quantizing is `subcell_solids.md` §2.1's rule
  but the doc doesn't cite it.
- **Failure scenario.** A client sends a thousand zero shifts per second: each costs a repaint of the region and a
  cache rebuild, and none is refused. A `by_m` a fraction of a micrometre past `shift_max_m` passes stage 1 and is
  refused `out_of_range` at stage 2, logged.
- **What the contract must say.** The zero case, the norm, and that every check runs on the quantized integers in
  exact arithmetic.

### T6. The `movable` block's rejection paths and budgets are unnamed (§2.1, §7)

- **Defect.** §2.1 (kinematics.md:50-63) and §7's scene row name the fields but none of the refusals a scene gate
  needs: a travel box with min above max on an axis; `max_step_m` zero, negative or above `shift_max_m`; a named pose
  or a travel corner that puts the region outside the world (§2.1 checks only overlap with other solids); a count
  limit on `poses` and a length limit on pose names (the scene's lists are capped before allocation,
  `scene.py:49-50`; `boundaries.md` §5.4); a `movable` entry naming no region, an air region, or a region only under
  `entity_key`. "A union of axis-aligned boxes" can't be expressed: one primitive per name (`grid.py:393-394`).
  Checking "the box's corners for `travel_m`" doesn't hold the stated rule "not overlap any other solid ... in any
  pose `travel_m` allows": a pillar in the middle of the travel box overlaps no corner pose.
- **Failure scenario.** A scene with 10⁶ named poses builds with no budget refusal; a dumpster whose travel box
  passes through a pillar builds, and the rule the doc states as a build-time guarantee is false.
- **What the contract must say.** Each refusal and its code, the caps, and that `scene.py` is not in `GATE_MODULES`
  (`scripts/lint_gates.py:56-73`), so the lint will not force rows for a new movable type there; the doc must name
  them (see the rows below).

### T7. An O(cells) act with no cap, rate limit or meter (§3, §4.1)

- **Defect.** Each primitive's mask is a full-grid comparison (`scene.py:92-95`); a shift is a destroy, a paint,
  and an overlap remap of temperature and integrity, so its cost is O(grid cells), about 5×10⁶ at the max profile,
  whatever `max_step_m` is. The doc sets no per-tick or per-actor limit on shifts, adds no `rate_limited` guard
  (tile §3.4 has them for `kindle` and `move_to` only), and no B5 meter. Stage-2 refusals are logged (tile §3.4), so
  refused shifts grow the log too.
- **Failure scenario.** Four guests and twelve NPCs each send a shift per tick at the max profile: sixteen full-grid
  batches per tick, past the turn budget, and a log that grows by one record per refusal with no bound.
- **What the contract must say.** The bound (per tick, per actor or per region) and where it is enforced; what a
  refused shift costs the actor.

### T8. The refusals measure what is behind a closed door (§3.3)

- **Defect.** A refused shift changes nothing and costs nothing, and `by_m` is continuous to the micrometre. The
  same `space_taken` for a body and a region (good: it doesn't reveal which) still tells the actor that something is
  within d of the door's far face. `boundaries.md` §4.4 (B-13) says percepts come only through physical channels at
  the perceiver. The code for leaving the world isn't named (§3.3 lists the bounds, §3.1 gives only `space_taken`);
  if it is `outside_extent`, the two codes tell a wall from the world's edge.
- **Failure scenario.** An NPC behind a door it cannot see through binary-searches `by_m` over twenty refused acts
  and learns a hidden body's distance to a micrometre, with no percept.
- **What the contract must say.** Whether that is accepted (a push that meets resistance is haptic) and through
  which channel, or how refused shifts are metered (T7) and what code a world-bound sweep gives.

### T9. Authority is deferred to a table that has no per-target rule (§1.3)

- **Defect.** §1.3 (kinematics.md:43-44): who may move what is "carried by actor authority (`boundaries.md`
  §6.1)". §6.1 authorises by record kind only: an `intent` is "any actor". There is no per-target or per-owner
  rule, and slice 2's AI is to "open or lock the door".
- **Failure scenario.** A guest opens the host's door, or closes the door the AI locked, and stage 2 accepts it: no
  mechanism in either design can refuse it.
- **What the contract must say.** That K1's rule is "any actor may shift any movable region", explicitly, or the
  authorisation gate and its code.

### T10. The wire form and the codes' classes are missing (§3.2, §7)

- **Defect.** tile §3.3's contract: "No client message names a region or actor", and its positions are integer mm
  (`point_mm`, `target_mm`). The doc's act takes a region target and `by_m` in floats, and §3.2 maps `use` to `shift`
  without saying how a client names the door. §7 says the codes are appended in `refusals.py`, but the code list and
  its stage, reply and logged columns belong to tile §3.4 (`refusals.py:6-7`), and the spec-fault / world-outcome
  class to `subcell_solids.md` §11.3. `not_movable` and `out_of_travel` have neither.
- **Failure scenario.** The slice's server sends `use {region: "door"}`, contradicting a contract, or converts mm to
  metres and back, rounding twice; a generator is fed `out_of_travel` because nothing classes it a world outcome.
- **What the contract must say.** The wire message (or "no wire message in K1", as for `strike`), and each new code's
  row in tile §3.4 and class in §11.3.

### T11. Air regions lose cells to every shift (§4.2)

- **Defect.** `_take_cells` takes cells from any region, air included (`grid.py:266-278`). §4.2: "the cells the
  region leaves become air", but not which region they return to. An air region authored before the door (a room, a
  zone NPC readings integrate over, `frames.Frame.reading`) loses the cells the door paints and doesn't get them
  back.
- **Failure scenario.** A door slides back and forth across a room's edge; each move moves cells from the room
  region to no region. The room's volume, and every reading over it, drifts with play.
- **What the contract must say.** Region membership of vacated cells.

### T12. `contact_tolerance_um` lets a sweep steal a cell (§3.3)

- **Defect.** The sweep may overlap "beyond `contact_tolerance_um`" (1,000 µm, `subcell_solids.md` §2.2, a
  6.0a/S1 datum not on main). Cells are painted by cell centre (`scene.py:95`); an authored face lying within 1 mm of
  a cell centre lets an accepted overlap cover that centre, and the paint takes the cell (T2's mechanism).
- **Failure scenario.** Repeated shifts tuned to the tolerance take a neighbour's cell each time and destroy it on
  the way back.
- **What the contract must say.** Whether the tolerance applies before S1 at all, and the invariant that no
  accepted overlap reaches another region's cells.

### T13. Saved poses and logged translations are not held to the region's rules (§7)

- **Defect.** §7: the save carries `pose_um`, the log `by_um`, both "strangers' machines" input
  (`boundaries.md` §5.3, the strictest gate). The doc gives no validation: whole numbers, int64 bounds before
  arithmetic, three components, a saved pose inside `travel_m` or on a named pose and clear of every solid.
- **Failure scenario.** A save with `pose_um = [2**62, 0, 0]`, or one that parks the door inside a wall, loads a
  world the engine could never reach, or overflows the first remap.
- **What the contract must say.** The refusals at load, and the rows.

### T14. The action-limits format changes without a version (§7)

- **Defect.** `ACTION_LIMITS` is version 0 with a closed key set (`limits.py:24`). §7 adds `shift_max_m` with no
  bump. Required, it breaks the shipped v0 file; optional, it is a key slipped in without a version, which
  CLAUDE.md forbids. tile §3.2 already plans `actions.yaml` v1 for 5b.
- **What the contract must say.** Which version carries it.

### T15. K2's rotation refusal would reveal representation (§4.4, §6.1)

- **Defect.** Cell regions refuse rotation; objects (under 0.4 m thick) rotate. `subcell_solids.md` §11.3: "A code
  is a function of authored geometry ... never of representation: it reads the same for a 0.39 m part and a 0.41 m
  part" (D36 (3)).
- **Failure scenario.** At K2 a rotation on a 0.39 m door applies and on a 0.41 m door is refused: the refusal tells
  any actor which representation the door has.
- **What the contract must say.** How K2's refusals stay representation-free, or the recorded exception.

## NIT

- **T16.** §7's scene row says "older scenes read unchanged"; scenes are repo-only and an old version is refused,
  never migrated (`scene.py:269-272`), and S1 plans its own bump (`subcell_solids.md` §11.2).
- **T17.** `out_of_range` for `max_step_m` on a `to` act depends on the current pose (a world outcome), while
  `out_of_range` is classed a spec fault (`subcell_solids.md` §11.3); the field it names for `to` isn't given.
- **T18.** Footprints are bounding boxes: a door in a doorway carved through a named wall overlaps the wall's
  footprint and is refused at build (`scene.py:178`). At S1 the judge switches to present geometry (§3.3), so one
  log can apply before S1 and be refused after: a replay break to record at S1.
- **T19.** `plans/slice2.md` and `reviews/slice2/rulings.md` (kinematics.md:5-6) are not on this branch.
- **T20.** Until 5b every caller but the slice accepts a shift through a body (§3.3, §9); say so.

## Gate-registry rows the doc must name

The registry is `scripts/lint_gates.py::GATES`. `intents.py` is a gate module, so its new types are forced;
`scene.py`, `applier.py` and `topology.py` are not, so their rows are forced only by the doc.

| Row | Kind | Status the doc should promise |
|---|---|---|
| `src/simcore/core/intents.py::Shift` and `Shift.check` | validation | meets: shape, both/neither, `to`'s rule, finiteness, zero, ceiling on integers |
| `src/simcore/core/intents.py::parse_action` (existing) | validation | its `shift` paths added to `tests/test_act_validation.py` |
| `src/simcore/core/intents.py::LogRecord` (existing) | validation | a `shift` record's `to` and `by_um` refused out of rule |
| `src/simcore/core/scene.py::<the movable type>` and its `from_document` | validation | meets: every T6 refusal, before allocation |
| `src/simcore/core/limits.py::ActionLimits` (existing) | validation | `shift_max_m` positive, at its version |
| `src/simcore/core/applier.py::Applier.apply` (existing, authorization) | authorization | every stage-2 path: not movable, unknown pose, out of travel, over step, swept into a solid (named or not), a body, the world's edge |
| `src/simcore/adapters/sem/bridge.py::StructureModulator.execute` (existing) | authorization | refuses `shift` in K1 (T3) |
| `src/simcore/protocol/messages.py::read_message` (existing) | validation | the wire message, when one exists (T10) |
| step 9's save reader | validation | `pose_um` held to the region's rules (T13) |
