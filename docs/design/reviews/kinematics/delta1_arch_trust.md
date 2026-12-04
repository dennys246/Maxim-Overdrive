# Kinematic poses: delta 1, Architecture and Trust boundary

Reviewed: the staged fold of `docs/design/kinematics.md` against `4e855b8` (`git diff --cached 4e855b8`), with its
edits to `decisions/world_model.md` (D38), `roadmap.md` (K1, K2) and `plans/long_term_features.md`. Read against
`rulings.md` (KR1–KR4), round 1's `architecture.md` and `trust_boundary.md`, `sim_core.md` §5.1–§7,
`tile_and_client.md` §3.2–§3.4, `subcell_solids.md` §3.1, §4.1, §6, §8, §9 and §11.3, `boundaries.md` §6.2–§6.4, and
the code: `fields.py`, `grid.py` (`Region`, `_take_cells`), `scene.py` (`Box.mask`, `_check_no_solid_overlaps`),
`heat.py` (face caches), `intents.py` (`AFFORDANCE_OF`, `KIND_RANK`, `LogRecord`), `refusals.py` and
`adapters/sem/bridge.py`. Statuses are read from the tree, not from `fold1.md` (O25).

## Summary

The root change holds. A move of whole 0.2 m steps on a lattice-aligned box, applied as a cyclic permutation of the
swept box, removes the remap, the residual, the repaint and the healing. It conserves every per-cell sum, keeps every
region's cell count, and returns to the identity when reversed. It is grid-independent, because `Box.mask`'s
cell-centre rule never meets a face on the 0.2 m lattice at 0.2, 0.1 or 0.05 m (checked by reading `scene.py:92-95`;
nothing run). Moving values without computing any is not a resolved outcome. I accept that §4.1 meets the flow rule
in substance. Its guard is a separate matter (N6).

Some text the fold added is still wrong. One contract is unstated: once S1 lands, a cell region's craters and present
geometry are world-frame metric rows, and K1's pose never reaches them (N1). Code reuse contradicts the owner table in
`tile_and_client.md` §3.4 (N2). The log record names a region, while the wire is promised a point (N3). The membrane
rule covers one modulator out of two (N4). The refusal order leaks values that §8 lists as never perceivable (N5).

New findings: 1 BLOCKER, 8 SHOULD-FIX, 6 NIT.

## Round 1 status

| Finding | Status | Read from the tree |
|---|---|---|
| A1 | open (narrowed) | The remap is gone. Topology permutes and computes nothing (§4.1), so the outcome part is fixed. The failure scenario survives: the gate grants per field per token, so a Topology `temperature` grant covers every Topology batch (N6) |
| A2 | fixed | §4.1 moves every cell verbatim, and destroyed cells stay the region's; §5 bar 4 |
| A3 | fixed | §3.3 judges cells. Unnamed solids and other regions' cells are not free; air labels move with their cells (§4.1) |
| A4 | fixed | §3.4 makes `shift` vocabulary v2 and bumps the header; K1 lands after 5b (§7.1) |
| A5 | fixed | §2.3: `pose_um` is the one state, and the present footprint is derived from integers; sources don't move and pilots refuse (§4.2) |
| A6 | open | §10 exists, but owners are missing (N8), including `subcell_solids.md`'s cell-region rows (N1) |
| A7 | fixed | Codes go to tile §3.4, the snapshot to `client_rendering.md` §4.1–§4.2, the limits to `actions.yaml`, and the pose into the region member. The reuse semantics are wrong (N2), which is a new defect |
| A8 | fixed | D38 records the ruling and refines D32 |
| A9 | deferred | Trigger: K2's design review (§7.2). The object list is reasonable. The cell-region half is not deferred, because it bites at S1 (N1) |
| A10 | fixed | §2.2 refuses anything under 0.4 m loudly at build, at every time. NIT: §7.2 files the §2.3 row as K2's, but its interval starts at S1 (N13) |
| A11 | fixed | No cell-count change, so there is no residual |
| A12 | fixed | Lattice-aligned faces (§2.2) |
| A13 | fixed | Objects' present geometry is in §3.3 from S1 and 6.0b |
| A14 | fixed | K1 lands after 5b, so bodies are in §3.3 |
| A15 | open | Reach is fixed (§3.2.2) and the caller is the slice (§9). The act still names a region, so the log form conflicts with the wire (N3) |
| A16 | fixed | One box along one axis is exact; build checks the whole range |
| A17 | fixed | Its consumer is client interpolation (§6). The carrier owner is missing from §10 (N8) |
| A18 | fixed | The citation names its branch (§0) |
| A19 | fixed | `ignite` is out (§4.2); zones are out of scope (§1.3) |
| T1 | fixed | Verbatim permutation; §5 bar 4 |
| T2 | fixed | The runtime sweep reads cells, and there is no paint. The build check still reads named footprints (N7) |
| T3 | fixed | §8 checks declared affordances before `parse_action`, and K1 tests it. It covers only `StructureModulator` (N4) |
| T4 | fixed | `to` follows `REGION_NAME`, matches exactly and is unique; `unknown_pose`; both or neither gives `bad_shape` |
| T5 | fixed | `steps` is a non-zero integer; checks are on integers; a `to` at the current pose is no motion |
| T6 | fixed | The refusals and caps are in §2.2 (8 poses, `movable_max`, `movable_max_m3`), and the whole range is one box. The build judge misses unnamed solids (N7) |
| T7 | fixed | One shift per region per tick; the cost is the swept box. The cache rebuild is not counted (N10). Refused-shift log growth has no client path in K1 |
| T8 | open (narrowed) | `steps` is quantized to 0.2 m and gated by reach, and NPC refusals become receipts (§8). For a client, a refused `space_taken` still says that something is within `max_step_m` behind a door it can't see. The doc never says whether that is accepted as haptic |
| T9 | fixed | §1.3 and §3.4: any actor with a body in reach; locks have a trigger |
| T10 | fixed | No client message in K1; codes go to tile §3.4 and classes to §11.3. The record shape conflicts with that promise (N3) |
| T11 | fixed | Labels move (§4.1); bar 3 |
| T12 | fixed | No tolerance in K1 (§3.3) |
| T13 | fixed | The save row holds the whole step, the travel and agreement with the cells. "Agrees" is undefined (N11) |
| T14 | fixed | `actions.yaml` gets a version bump (§6) |
| T15 | deferred | Trigger: K2's design review (§7.2's last bullet) |
| T16 | fixed | Scene migration through `schema.py` (§6) |
| T17 | fixed | `to` steps min(`max_step_m`, remaining), so it can't exceed |
| T18 | fixed | Walls are authored as separate boxes (§2.2); the sweep is on cells at every phase |
| T19 | fixed | As A18 |
| T20 | fixed | Moot: K1 lands after 5b |

## New findings

### BLOCKER

#### N1. §7.2, §10: from S1, a cell region's craters and present geometry ignore its pose

**Defect.** At S1, a cell region's damage becomes metric world-frame rows:
- `subcell_solids.md` §3.1 (`:102`): `craters` keyed (`region_id`, `seq`), "a µm sphere (centre, radius)";
- §4.1 (`:148`): present geometry "is its `region_geometry` minus its `craters`, in µm";
- §8 (statics) uses cell regions as loads and supports;
- §6 (zone topology) decides openings from present geometry.

None of these carries a pose. Kinematics §2.3 derives the present footprint from `pose_um` but never says that
`region_geometry` or a crater row is translated by it. §10 lists `torch_pilot.md` §3, `fire_solid.md` §1.3 and
`imagine` for present geometry, but no `subcell_solids.md` section except §9. §7.2's list is for objects only. The cell
half of round 1's A6 (§3.1, §4.1, §11.4 for cell regions at S1) is still not addressed.

**Failure scenario.** Whichever of K1 and S1 lands second, it goes like this. A strike craters the door at
x = 2.0 m, and the door slides 1.0 m. The cells carry the crater to x = 3.0 (§4.1). The `craters` row still says
x = 2.0. Present geometry then puts a hole in air where the door was, and none where the door is. "Gone" is judged by
metric geometry, statics, zone openings and the mass truth ("minus crater volumes", `:109`), so all of them disagree
with the cells. That is round 1's heal, moved into the metric layer. A strike on the moved crater reads as hitting
intact material.

**What the contract must say.** The frame in which a cell region's `region_geometry` and `craters` are held under a
pose, and the owner section that says it, listed in §10 at K1 or at S1, whichever lands second. No fix proposed.

### SHOULD-FIX

#### N2. §3.2, §6 (refusal codes): reused codes contradict their owner's rows

**Defect.**
- **`busy`.** `tile_and_client.md` §3.4 makes it a decode-stage code that replies `error` and is not logged. §3.2.3
  reuses it at stage 2, replying `intent_result` and logged.
- **`out_of_range`.** Tile lists it at stage 1, not logged. §3.2.4 uses it at stage 2 (`max_step_m`) and at scene
  build.
- **`space_taken`.** It is not in tile §3.4's `refusal.codes` marker or table at all (it lives in `refusals.py` from
  `subcell_solids.md` §11.3).
- **`not_movable`.** It is classed "a world outcome" (§6), yet §2.2 raises it at scene build for authoring faults (an
  air region, a thin part, a carve). §7.2 calls the same refusal "a spec fault whose text names the thickness".
  §11.3's rule is that world outcomes are never fed back to a generator, so an LLM scene author gets no signal.

§10 asks tile §3.4 only for "the three new codes' rows".

**Failure scenario.** The client's error table follows tile §3.4 and treats `busy` as a decode error with no record.
Meanwhile the server logs a `busy` stage-2 refusal with `intent_result`. Replay tooling that classes logged codes by
tile's table misreads it. The generation harness withholds `not_movable` from a scene generator that put `movable` on
a 0.3 m door, and the generator loops.

#### N3. §3.1, §3.4, §6 (log): the record names a region, but the wire is promised a point

**Defect.** §3.1: "`shift` targets a movable region". The record's `target` is the region (`intents.LogRecord.target`,
`identity_key`), and §6 logs only `{steps}` or `{to}`. §3.4 then promises that "when `use` reaches the wire it targets
a point in integer millimetres, and stage 2 resolves the region, as for every other act". The act that does this
today, `kindle`, logs `target: null` with the derived region in the receipt (`tile_and_client.md` §3.2, DC-S7).

**Failure scenario.** Step 7 wires `use`. Either the game resolves the point to a region before stage 2, which
contradicts §3.4 and puts a region-name resolver outside stage 2, or the record gains a `point_mm` with
`target: null`. The second is a params change after K1's first golden, so it needs a v3 or a legacy reader. Round 1's
A15 scenario still stands.

#### N4. §8: the declared-affordance gate is stated for one modulator only

**Defect.** "`StructureModulator.execute` checks the affordance against its declared list before `parse_action`."
K1 lands after 5b, and 5b brings the per-actor body modulator (`boundaries.md` §7.2) that `kindle` goes through. That
modulator also hands names to `parse_action` (tile §3.2, DC-S7). §8 states no rule for it, and §5's bars name no test
for it.

**Failure scenario.** K1 adds `shift` to `_ALLOWED_PARAMS`. An NPC's body tool call `shift {steps: 1}` with a region
`target` parses at stage 1 and reaches stage 2 through the body modulator. The NPC opens a door, which §8 says can't
happen in K1. The `StructureModulator` test stays green throughout.

#### N5. §3.2: identity checks run before reach, which leaks values that §8 says are never perceivable

**Defect.** Stage 2 refuses `not_movable` and `unknown_pose` (step 1) before `out_of_reach` (step 2). §8 lists pose
names, `travel_m` and `axis` as never perceivable. In the same spirit, whether a region is movable is not something an
actor across the map can perceive. There is also no refusal for an actor with no body, although authority is "with a
body in reach" (§3.4). `no_body` exists (tile §3.4) but is not in §3.2.

**Failure scenario.** An actor anywhere in the world tries `shift {to: "open"}` on every region name. `not_movable`
versus `out_of_reach` maps which regions are movable. `unknown_pose` versus `out_of_reach` confirms pose names. None of
this needs a percept, and it violates `boundaries.md` §4.4 (B-13) for every non-NPC caller. NPCs are covered only
once §8's receipts land. A bodiless actor, such as the slice's AI through "its own wiring" (§8), gets an unnamed code.

#### N6. §4.1, §10: "Topology writes `temperature` for permutation only" is held by nothing

**Defect.** The write gate grants per field per token (`writers.py`, `fields.py:58`). Once `TOPOLOGY` is listed in
`temperature`'s writers, every Topology batch holds the handle: `imagine`'s paint, `damage.loads`' destroy and the
admin `set_material`. "Only" is prose. The fold also leaves two related gaps:
- **Integrity.** `sim_core.md` §5.1 limits Topology's `integrity` writes to "a new cell's value", and a permutation
  writes existing cells. §10 doesn't list that sentence.
- **Future fields.** §4.1 says "any cell field a later step adds" is permuted, which makes Topology a writer of every
  cells-container field from now on. The rule is stated only here, not in its owner (`sim_core.md` §6), and no check
  holds a new cells field to it.

**Failure scenario.**
- **A stray write.** A later `Paint` change sets new cells' temperature to ambient. It passes the gate, because
  Topology may write temperature, and no test sees an imagined object arrive at the wrong temperature.
- **A field left behind.** 6.1 adds a per-cell char-depth field and doesn't list Topology as its writer. The
  permutation leaves the char behind when the door slides: a partial heal, with every §5 bar green because they
  enumerate today's fields. The fix needs a named guard. Unverified: no fix proposed.

#### N7. §2.2: build judges named footprints, runtime judges cells

**Defect.** Build's `space_taken` checks "another solid region's authored footprint" over the whole range. Unnamed
solid primitives have no region and no footprint (`scene.py:178` skips unnamed earlier primitives). §3.3 at runtime
refuses an unnamed solid's cell. The claim "an obstacle in the middle of the travel is caught" is therefore false for
unnamed solids.

**Failure scenario.** An LLM-authored scene puts an unnamed concrete post in the door's pocket. It builds. Every
`shift` toward the pocket is refused `space_taken` at runtime, so the slice's door never opens. The refusal is a world
outcome, and the generator is never told (N2).

#### N8. §10: owners missing from the revisions list

The fold uses, but §10 omits:
- `client_rendering.md` §4.2: the pose carrier, "decided at K1" (§6);
- `sim_core.md` §10: the `cells_shifted` counter (§4.3);
- `sim_core.md` §12: the break (§6 cites it);
- `tile_and_client.md` §3.2: `actions.yaml` v1 to v2, whose owner it is (`:201`);
- `subcell_solids.md` §11.3: the new codes' classes (§6);
- `sem_stimuli.md` §6.2 and T11's sweep: shift receipts (§8);
- the `subcell_solids.md` sections in N1.

**Failure scenario.** K1's branch follows §10 as its checklist. Tile §3.2's `actions.yaml` row still says v1, and
`lint_contracts.py`'s owner sections go stale on exactly the points this design is the only source for (round 1's A6).

#### N9. KR4: "note in the plan" is recorded in D38 and the roadmap, not in a plan

**Defect.**
- **The owner's words.** "Let's be sure to note in the plan when object store is available to do the alternative."
  D38, §7.2 and the roadmap's K1/K2 row record it faithfully: K2's trigger is S1 merged, and K2's review revisits
  KR1.
- **The plan files.** `plans/foundations_plan.md` has no K row, and S1 isn't on it. `plans/long_term_features.md`
  "Structure and motion" gains only a Documents link. Its Decided row lacks D38, and its Contract row still lists
  "what a body is against the grid, and how it hands back to cells" as to decide, which D38 claims to answer for cell
  regions.
- **The mapping is the author's.** `rulings.md` assigns KR4 to `roadmap.md`. Whether the roadmap is "the plan" is the
  owner's call, and the hand-off should say so rather than presume it.

**Failure scenario.** Planning works from `foundations_plan.md`, schedules S1 without seeing that it triggers K2, and
the alternative the owner kept goes unnoticed.

### NIT

- **N10. §4.3.** "Never the whole grid" covers the move only. A `material` version bump rebuilds face conductances
  over the whole grid (`heat.py:99-101`). `cells_shifted` meters the cheap part, and a door toggled ±1 step each tick
  forces a full rebuild every tick. A strike does the same today, so this is a B5 note, not a new hazard.
- **N11. §6, save row.** "Disagrees with the saved cells" is undefined. Equality with the box at the pose refuses a
  legitimate save in which `imagine` filled a crater (that cell is now another region's). A subset rule is needed to
  refuse a forged mask with door cells outside the box, which the permutation would leave behind as orphans.
- **N12. D38, §1.1.** D38 says it answers D32's "how a body hands back to cells". A cell region never leaves cells.
  The question answered is closer to "what a body is against the grid", and §1.1 names no question at all. The two
  should agree.
- **N13. §2.2, §7.2.** Scene build reads `movable_max` and `movable_max_m3` from `actions.yaml`, so whether a scene
  builds depends on the limits file. The caps use `out_of_range` where `over_budget` exists, and a pose name off the
  rule uses `out_of_range` where `bad_name` exists. §7.2's §2.3 row covers "between S1 and K2", so it belongs to S1 or
  K1, whichever lands later, not to K2.
- **N14. §6, snapshot row.** The published frame is the observer surface (`frames.py`'s `Observation`, which the bridge
  reads). Putting `pose_um` in the frame makes "never perceivable" (§8) rest on the registry's perceivable flag
  (`sim_core.md` §6). Say so, and give the row its flag.
- **N15. §8.** The membrane's refusal code for an undeclared affordance is unnamed. `execute` labels an unknown name
  `"unknown"` (`bridge.py:176`), but once `shift` is in `AFFORDANCE_OF` it is echoed as itself.

## What was checked

The code and owner sections named at the top, read at this tree. No scripts were run. Every proposed fix is
unverified, and none is designed here.
