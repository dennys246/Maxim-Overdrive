# Bio-faithful integration lens: step 6.0b PR (3) "occupancy"

Reviewed: the uncommitted diff against b0bea6ac (`occ_review_diff.patch`), in a private export. pymaxim 1.3.5 from the
fuel-occupancy venv, read through its installed package and run in probes. Maxim's repository was not read.
Probes: `<scratchpad>/bio_probe/probe_maxim.py` and `probe_empty.py`.

No BLOCKER. Two SHOULD-FIX, three NIT. Neither SHOULD-FIX is live on a shipped path: `to_maxim_entity` and
`region_parts` have no non-test caller in `src/` (grep: their only callers are in `tests/`, plus the gate rows).
Both findings are about what the change hands the first caller that arrives.

## Findings

### SHOULD-FIX 1: `src/simcore/adapters/sem/bridge.py::to_maxim_entity` turns an object-only region into a named, typed Maxim entity with nothing behind it, and Maxim tells the NPC that entity exists

**Defect.** O215's intent is that an NPC gets nothing for an object-only region. `region_parts` now returns
`({}, {})`, but `to_maxim_entity` still builds `Entity("rod", "structure", sensors={}, modulators={})`. pymaxim
accepts that without complaint (`Entity.__init__` does `sensors or {}`). `generate_tools_for_entity` makes no tools for
it. It still registers the entity in the `EntityMap`, and Maxim's `SensePresenceTool` lists every entity in that map.

**Measured** (pymaxim 1.3.5, `probe_maxim.py`). The probe builds an entity for every name in
`frames.latest.region_names`, which is the obvious way to write a builder, runs each through
`generate_tools_for_entity(..., entity_map=...)`, then runs `SensePresenceTool.execute()`:

```
  [SCENE] crate (structure)
    Observed capabilities (not callable ...) — structure: strike
    state: integrity=1.0, temperature_max=15.0, ...
  [SCENE] rod (structure)
  [SCENE] board (structure)
```

No tool names `rod` or `board`. But the NPC is told, by name, that a "rod" and a "board" are nearby, typed
`structure`, with no state and no capabilities.

**Failure scenario.** The agent line (T8/T13; sem_stimuli §6.1, D10) writes the environment-entity builder by looping
over `region_names`, the way this probe does. Every fuel object then reaches the NPC as a named, typed entity that it
never perceived and can neither sense nor act on.
- This is the existence oracle that D15 keeps out of receipts. This PR routes `object_only_region` to `accepted`
  precisely so that the target's nature is never told, and the entity map leaks the same fact.
- It widens known gap `a-region-s-authored-name-reaches-maxim-as-its-entity-s-name` in a worse form. A cell region's
  name at least comes with sensor state. Here the name is all the NPC gets.
- The type `structure` is also wrong: a stick isn't a structure.
- That gap's record names three routes by which a name reaches Maxim. This is a fourth: an empty entity listed by
  presence.

**Fix options (unverified; the choice is a contract decision for the author and owner).**
- (a) `to_maxim_entity` refuses an object-only region with `Refused(..., code=OBJECT_ONLY_REGION)`, so a builder that
  enumerates every region fails loudly instead of registering a nothing. The `RuntimeError` it already raises without
  pymaxim shows the function is allowed to refuse.
- (b) Keep the behaviour, and in this branch extend the known gap's text and its `closes_at` trigger to cover
  object-only regions, so the first builder has to filter them.

Either way, add a test that drives Maxim's own presence listing, as the probe does, rather than only
`region_parts`. Today's `test_region_parts_gives_an_object_only_region_nothing` stops one layer short of the consumer.

### SHOULD-FIX 2: `bridge.py::StructureModulator.__init__` and `bridge.py::RegionInstrument.__init__` accept an object-only region; the rule lives only in `region_parts`

**Defect.** The membrane's constructors already refuse what they can't serve: `StructureModulator` refuses an air
region (`not_solid`) and both refuse an unknown name (`no_region`). Neither refuses an object-only region, so O215's
"gives it nothing" is enforced by one call site, not by the types (AGENTS.md, "Push invariants into types").

**Measured** (`probe_maxim.py`):
- `StructureModulator(port, frames, "rod")` constructs, and `execute("strike", ...)` returns
  `success=False, error="object_only_region"`. On the bridge's TEMPORARY direct path, that string tells the caller
  exactly the target fact D15 withholds on the receipt path.
- `RegionInstrument(frames, "rod", "integrity")` constructs, and `.read()` raises `Refused(object_only_region)` into
  whatever Maxim code calls it. Maxim 1.3.5's `SensePresenceTool` wraps `read_all_sensors` in `except Exception:
  pass` (`tools/discovery.py`, around line 237), so in presence the state line silently disappears. Other Maxim
  readers (`EntitySenseTool`, `SensorReadTool`) would propagate it.

**Failure scenario.** A lab builder, or the D10 split's modulator-only builder, builds a `StructureModulator` per solid
region without going through `region_parts`. `is_solid("rod")` is True, because the object's region is solid by
`grid.name_object`. That builder hands the NPC a `rod_strike` tool that always fails, or, on the bridge path, tells it
`object_only_region`.

subcell_solids §7.3 already plans, for S3, that a built instrument "reports it as unavailable, never raising into
Maxim". In 6.0b no region becomes object-only after it is named, so refusing at construction covers every case now.

**Fix (unverified).** Both constructors refuse `frame.object_only` regions with `OBJECT_ONLY_REGION`, next to the
existing `no_region` and `not_solid` checks. `region_parts` then no longer needs its own check, or keeps it as the
earlier, quieter path. Add a rejection-path test for each constructor. The gate-registry rows for those two symbols
would need the new path.

### NIT 1: `src/simcore/core/applier.py::Applier._on_region` (O299): an object the NPC can't perceive blocks a strike, and the outcome can't be told apart from a miss

**Measured.** A strike on `wall_south` at `IN_ROD` returns `not_on_region (point_m)`; at `CORNER` it succeeds
(`probe_maxim.py`; `test_a_rod_owns_strike_points_by_its_cylinder_not_its_box`). On the agent path that is receipt
`accepted` with no effect, which is the same as any miss. The physics is sound: the blow meets the stick, which takes
no damage before 6.2, and the target's own footprint still wins (point 3). So the NPC's experience is not false.

It is, though, a regularity caused by something that has no percept at all:
- no entity (finding 1 aside);
- no vision or touch row;
- not on the wire (§5.6), so a player sees no stick either.

Nothing records that when a contact or touch row arrives, a blow that meets an object should be felt as contact. The
6.1 checklist item this PR adds covers ownership as shapes change, not the percept.

**Suggested (unverified).** One line in that same checklist item, or the affordance-lifecycle row OD-C19, naming the
percept owed. No code change.

### NIT 2: `src/simcore/core/frames.py::Observation.object_only`: "not a perceivable" is stated on `Frame` but not on the protocol that says it is what percepts read

`Observation`'s docstring reads "What a percept or an instrument may read". The new property joins it, with the
"not digested and not a perceivable" comment only on `Frame`'s field. Today nothing NPC-facing reads `Observation`:
the stimuli models read registry fields (sem_stimuli §7.4, `perceivable`), and `core/stimuli/` doesn't import frames
(grep). So this is documentation drift, not a leak.

**Suggested (unverified).** Move or copy the "not a perceivable; the membrane's and the lab's" note onto the protocol
property. This is the same status `region_names` and `is_solid` already have.

### NIT 3: Maxim-side evidence to attach to existing Phase 3 items, not new asks

Searched `docs/roadmap.md` and `docs/maxim_upstream/` for `sense_presence`, `SensePresence`, `discovery.py` and
`swallow`. Nothing new to propose to Maxim. Two data points for existing items:
- **Presence lists an entity with no sensors and no modulators as "sensed".** That is a further case for the
  affordance-lifecycle pushback (OD-C19, Maxim #1970; `affordance_lifecycle_DRAFT.md`: "Discovery shows everything").
  An entity that has nothing to sense can't have been sensed.
- **`SensePresenceTool` silently drops a sensor failure** (`except Exception: pass`). That is a Maxim-side silent
  swallow that would hide subcell_solids §7.3's unavailable-instrument case.

Both belong at the next upstream-lane run as evidence on OD-C19, not a new item. The fix for finding 1 is ours
regardless.

## What I checked and found sound

- **O215's refusals are faithful.** Before this change an intact plank read integrity 0.0 and a strike on it cratered
  the floor. Now every act on an object-only region is refused at stage 2 with no change to the world (test), and every
  reading refuses instead of reporting 0.0 or NaN. An NPC can no longer be fed a false measurement.
- **The receipt mapping is right.** `object_only_region` maps to `accepted`, with `region_gone` and `not_on_region`
  (`tests/test_stimuli_rows.py`). That matches sem_stimuli §6.2 D15: the target's nature isn't told, and the effect
  (none) arrives as stimuli. `_check_region`'s order puts `object_only_region` before `region_gone`, so a live object
  is never called gone, and a gone cell region stays `region_gone` (test).
- **The instrument pin and the lab-instrument rule hold.** `QUANTITIES` and the structure's affordances are unchanged
  and pinned. No object quantity exists on any NPC-facing surface, and `object_holds` is a core geometry predicate,
  not a quantity. The rule that an object quantity is only a lab instrument under `tests/` is respected.
- **Mutation proofs** (in the export with `PYTHONDONTWRITEBYTECODE=1`; files restored and checked with `cmp`):
  - removing `region_parts`' object-only check turns `test_region_parts_gives_an_object_only_region_nothing` red;
  - adding `object_temperature` to `QUANTITIES` turns `test_the_instruments_and_affordances_keep_their_cell_meaning`
    red;
  - reverting `owns` to footprint boxes turns `test_a_rod_owns_strike_points_by_its_cylinder_not_its_box` red.
- **O299's shape ownership is physically more faithful than box ownership.** A strike in the empty corner of a rod's
  box lands on the wall behind it. The target's own footprint still wins, and the point is judged in metres with no
  cell involved, so the outcome doesn't depend on the grid spacing.
- **Burnt-out objects keep their placed shape (point 6).** No law moves an object's heat in 6.0b, so no object can
  burn out in play yet. The question is tracked for 6.1 in `checklists.md`.
- **Regions don't become object-only mid-play.** In 6.0b an object-only region is object-only from the moment it is
  named (object rows never attach to an existing cell region), so an entity built once doesn't go stale.
- **Tests pass.** `tests/test_object_only.py`, `test_sem_bridge.py`, `test_frames.py` and `test_stimuli_rows.py`:
  118 passed.

## What I didn't check

- The O299 points pending the owner's ruling (1–10), as rulings. I checked only their perceptual consequences.
- The rest of the diff: the ambient known gap, the digest numbers, the gate rows' adequacy, and the physics of
  `object_holds` at the rounding boundary (the Executor's and Physics lenses).
- The full gate, the other tiers and coverage.
- Maxim's `origin/main`. Everything Maxim-side here is pymaxim 1.3.5 as installed in the fuel-occupancy venv.
