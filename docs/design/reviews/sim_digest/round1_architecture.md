# Step 6a, round 1: Architecture

**Scope.** `git diff origin/main...bbe21d3` (origin/main `ff025a9`), read against the brief
(`docs/plans/next_steps/6a_digest_and_load.md`), `rules.md`, this folder's README, `sim_core.md` §2, §5.1, §6, §7, §9,
`world_v2.md` §2.4, `world_model.md` §5, `boundaries.md` §2.2 and CLAUDE.md's standards. I read every changed `src/`
module whole (`tick_digest.py`, `checkpoint.py`, `grid.py`, `simulation.py`, `fields.py`, `frames.py`, `exposure.py`,
`work.py`, `protocol/encoding.py`), the import contracts and `tests/_imports.py`, and the doc edits. Each hypothesis
was run in an archive copy of `bbe21d3` (`/tmp/claude-501/rev-arch`), never in the worktree; the scratch tests are
`tests_rev/test_rev_arch.py` there. Counts: 2 BLOCKER, 3 SHOULD-FIX, 7 NIT.

## Findings

### A1, BLOCKER: a region's `ids` hands out the writable `region_id` array inside the window, past the gate

`src/simcore/core/grid.py::CellStore.regions` builds each `Region` over `self._channels["region_id"]` directly, not
through `_channel`. Inside a window `_channels` holds the window's *writable* copies, so `region.ids` is the live,
writable `region_id` array, handed to anyone allowed to read `"regions"`. That bypasses all three rules that hold
the field: the gate (a non-writer gets a writable array), `_EDITED_ONLY` (region_id is meant to change only through
Topology's edits), and the version bump (no `as_writer` revocation sees it, so `field_version("region_id")` doesn't
move). It breaks `sim_core.md` §5.1 (every write declared, through its writer's token) and boundaries §5.1 ("frozen
means deep"). The class docstring says "a read-only mask, so no holder can repaint the region through it", which is
true of `cells` but not of the `ids` it is built from. A narrowed reader also reads `region_id`'s values without
declaring `region_id`, because only `"regions"` is checked.

**Failure scenario (ran):** in the archive copy, a law running as `heat` (not a writer of `region_id`) inside
`w.writing(cells=True)` does `grid.regions["crate"].ids[...] = crate_id`. Output: `ids writeable inside the window:
True`; `field_version("region_id")` stays `(0, 2) -> (0, 2)`; after commit the crate owns `2250 of 2250` cells. So
the write commits and every consumer keyed on `field_version` reuses stale results: digest member 1's `region_id`
digest is reused (the tick digest is wrong for a changed state, so replay checks against a wrong reference), and any
§7 cache keyed on it keeps serving the old ownership. On the shipped path the applier
(`applier.py::Applier._check_region`, `_reach`) reads `grid.regions` inside the tick's window and holds these
writable arrays today. It doesn't write them, but the guard that is supposed to stop a mistaken write isn't there.

**Proposed fix (verified):** `ids = self._channel("region_id")` in `CellStore.regions`. That gives the gate's
read-only view (re-made after Topology's edits) and adds `require_read("region_id")` for narrowed readers. With
that one-line change the repro raises `ValueError: assignment destination is read-only`, and `test_ownership`,
`test_checkpoint`, `test_tick_digest`, `test_simulation`, `test_imagination`, `test_damage`, `test_act_validation`,
`test_sem_bridge`, `test_determinism`, `test_laws`, `test_exposure` and `test_frames` pass (636 passed, 1 skipped,
6 xfailed). A test planting the write (as above) should ship with it. Performance should check what the view adds to
`cells_copied`.

### A2, BLOCKER: the `TEMPORARY(phase1/sim-clock)` marker is gone but the defect it named still happens

`src/simcore/core/simulation.py::Simulation.__init__`. The removed marker said "any built grid is taken at tick 0
and published as frame 0, so a grid rebuilt from a stepped state's arrays shows as the authored world". The new
docstring and `sim_core.md` §2 say `Simulation(world)` "adopts an authored world" and that a later state "enters
only through `restore`". Nothing enforces either. `__init__` still takes any `World`, and the diff makes it easier
to get one: `Checkpoint.world()` is public, and `MaterialGrid(..., channels=, regions=, topology_version=)` now takes
a whole stepped state.

**Failure scenario (ran):** step a simulation three ticks, take `cp = sim.checkpoint()`, and call
`Simulation(cp.world(), config=cp.config)`. Output: `twin frame: 0 0 checkpoint tick 4`. The mid-run state is
published as frame 0 at tick 0, and its next step runs tick 1. That is the brief's "one job" ("a world loaded
mid-run starts at its own tick, not at frame 0") broken on a public path. It is also CLAUDE.md's band-aid rule
broken: an open band-aid is no longer marked, and the roadmap bullet that listed it is deleted. No test claims
otherwise, so nothing goes red.

**Proposed fix (unverified):** the root fix makes the wrong call impossible to write, rather than restating the rule
in a docstring. For example, a world built from a checkpoint (or from caller-supplied channels) carries a "loaded"
provenance that `__init__` refuses, or `Checkpoint.world()` becomes private to `restore`. If the author judges that
bigger than the brief, the honest alternatives are to keep the marker and its roadmap bullet with a new trigger, or
to ask the owner. Removing the marker isn't one of them.

### A3, SHOULD-FIX: two lists say which channels a cell field has, and they already disagree

`src/simcore/core/fields.py::FIELDS` (the new `snapshot` column) versus `src/simcore/protocol/catalogue.py::V0`. The
registry now names `material`, `crack`, `glow` and `temperature_c`, and gives `region_id` no channel. Protocol v0's
catalogue, the one that ships on the wire, has `material`, `region` (u16, from region ownership), `crack` and
`temperature_c`, and no `glow`. `encoding.snapshot`, the only reader of the registry column, has no caller under
`src/` or `scripts/` (only `tests/test_snapshot.py` and `tests/test_tick_digest.py` call it). So brief item 4's
"the snapshot reads the registry" holds on a path nothing ships, while the wire's channel list doesn't read the
registry. §6 makes the registry the owner of "its snapshot channel and quantization", so the catalogue is a second
copy (CLAUDE.md "One owner per contract"; "A fix ships with a caller"). Also, nothing checks that each registry
channel is either its own field's name or a key of `encoding.QUANTIZATIONS`.

**Failure scenario:** 6.0a or 6c adds a field with a snapshot channel. The test-only `snapshot` gains it, but the
wire's `V0` (and `welcome`'s catalogue hash) doesn't, so the client never draws it, and no test notices. The other
direction: a field with a channel name that's a typo raises `KeyError` in `snapshot`, not at import, because
nothing checks the names up front.

**Proposed fix (unverified):** record the duplication as an open item with an owner and a trigger (the wire
catalogue reading the registry, or the registry's column being dropped in favour of the catalogue), and add a test
tying registry channel names to `QUANTIZATIONS` and field names. Wire integrity should judge which of the two is
the owner.

### A4, SHOULD-FIX: files outside the brief's list, not recorded

`rules.md` ("Scope: touch only the files your brief lists … anything else … becomes an open item"). The brief's
`src/simcore/core/` list names `digest.py` *or* one new tick-digest module, plus `simulation.py`, `exposure.py`,
`work.py`, `fields.py`, `grid.py`, `world.py` and `topology.py`. The diff also touches `src/simcore/core/frames.py`
(the frame becomes a registry mapping), adds a second new module (`src/simcore/core/checkpoint.py`) and edits
`pyproject.toml` (the import contracts). Each change is defensible: `test_tooling_config` forces new core modules
to be classified, and a frame is a registry reader. But the review README's author flags don't name any of them,
so the owner can't see the scope grew. The same goes for `sim_core.md` §7 losing its "Cost on the T3 tile" cache
bullet (see A10).

**Failure scenario:** 6b and 6.0a, running alongside, plan their merges from the brief's file list. A merge
conflict in `frames.py` or `pyproject.toml` nobody planned for lands on whichever merges second.

**Fix:** list the extra files, and why, in the README's author flags (or have the owner accept them).

### A5, SHOULD-FIX: `Checkpoint.config` is typed through a `TYPE_CHECKING` import that creates a cycle

`src/simcore/core/checkpoint.py` imports `SimConfig` only under `TYPE_CHECKING`, because `simulation.py` imports
`checkpoint`. At runtime the annotation can't be resolved. `typing.get_type_hints(Checkpoint)` raises
`NameError: name 'SimConfig' is not defined`, even after `simcore.core.simulation` has been imported (ran). The
cycle is real: `Checkpoint` is a frozen value that holds a type its consumer owns. Today nothing reflects on it, but
step 9's save serializes this exact value, and a reflective serializer or schema derivation will fail there. The
cause is where `SimConfig` lives. `sim_core.md` §2 puts it "with the simulation", and a type both the checkpoint and
the simulation need belongs beneath both.

**Failure scenario:** step 9 derives its save schema from `dataclasses.fields(Checkpoint)` plus `get_type_hints`.
It hits `NameError` and works around it with a special case.

**Proposed fix (unverified):** move `SimConfig` (and `T3`) to a module both import, and update §2's "Where the new
types live" in place. Or record the cycle as an open item with step 9 as its trigger.

### A6, NIT: `tick_digest.py` mixes the byte scheme with knowledge of the simulation's state

`src/simcore/core/tick_digest.py`. The top half (`_u64`, `row_bytes`, `array_member`, `record_member`, `combine`,
`MemberDigests`) is the `sha256/raw-1` scheme that 6c's log header and the host's replay reader name. The bottom
half (`StateDigest`, `source_row`, `outcome_row`, `REFUSAL_NUMBER`, `footprint_digest`) knows `MaterialGrid`,
`SourceExposure`, `applier.Outcome` and `RefusalCode`. Those are two reasons to change: the scheme's version, and the
state's members as fire's tables join. At 200 lines it isn't urgent. Trigger: when 6.0a or the pilots add members,
split the members into their own module.

### A7, NIT: the per-tick members are filtered out in three places

`PER_TICK` is applied in `tick_digest`, `checkpoint.take` (`members=tuple(m for m in members if m.name not in
PER_TICK)`) and `Simulation._state_members`. `take` receives `_state_members()` and filters it again. One owner
(`StateDigest.state_members()`) would remove the repeat.

### A8, NIT: `Region.ids` has a default, so a `Region` can exist with no cells array

`src/simcore/core/grid.py::Region`. `ids` defaults to `np.zeros(0, "uint16")`, but `RegionEntry` has no defaulted
fields, so `ids` could be required. As written, `Region(1, fp, True).cells` is a 1-D empty mask that a reduction
would index wrongly, and no error is raised ("push invariants into types"). `compare=False` also means two `Region`s
with different cells compare equal; `test_ownership::_same_regions` already works around that by comparing cells
by hand.

### A9, NIT: nothing checks a checkpoint's tick fields against each other

`src/simcore/core/simulation.py::Simulation.restore`. The digest check covers members 1–4. `tick`, `frame_tick`,
`frame_sequence` and `exposure_start` are not members and aren't checked against each other. Ran:
`dataclasses.replace(cp, tick=500, frame_tick=2, exposure_start=1)` restores at tick 500. That's harmless while
`take` is the only producer. Trigger: step 9's loader, when these come from a file. Also, the docstring's "the
cells' arrays are read-only, so a checkpoint … copies nothing" is half true: `Checkpoint.world()` goes through
`_checked_channels`, and `frozen()` copies every field.

### A10, NIT: `sim_core.md` §7's measured cache cost is deleted

The "Cost on the T3 tile … 0.32–0.35× and 0.72–0.98× …" bullet was cut, apparently to keep the document from
growing. The 0.2 m figure now lives only in review files. §7 was opened for region ids, not for this. Either keep
the numbers or say in the README where they moved.

### A11, NIT: `MaterialGrid.empty` special-cases `temperature` by name

`values = {f.name: ambient_c if f.name == "temperature" else f.default ...}`. The registry's `default` (20.0) and
`ambient_c` are two sources for one value, and the next field with a scene-set value adds another `if`. Trigger:
the first such field (fire's 6.0a).

### A12, NIT: `restore` builds the object with `cls.__new__` and `cls._adopt`

`Simulation.restore`. `cls.__new__(cls)` followed by `cls._adopt(sim, ...)` is sound today: `_adopt` sets every
attribute `__init__` sets, and both paths go through it. It skips any `__init__` a subclass adds, though, and the
call shape reads oddly (`sim._adopt(...)` would do). Not a defect today.

## Claims checked true

- `region_id` is one u16 array in the registry, with writers Topology, construction and the loader. It is in
  `_EDITED_ONLY`, so even construction gets it only through Topology's `_set_cells`.
  `test_region_id_changes_only_through_topologys_edits` and the ownership tests pass in the copy.
- Ids are given from 1 in naming order and never reused. A window's rollback restores both the id array (it is one
  of the saved channels) and the table (`_open_window` copies `_regions`, `_saved` keeps the old dict).
  `test_a_window_that_raises_changes_nothing` passes.
- Moving `name_region` to "takes cells from earlier regions" changes no shipped behaviour. Its only caller in
  `src/` (`imagination._voxelize`) paints the union unnamed first, which already took the cells.
- The registry's readers do read one registry. `cell_fields()` is read on every call, and storage
  (`_checked_channels`, `empty`), `CellFrame.of`/`__post_init__`, `snapshot` and `StateDigest.rest` all go through
  it. The planted-field test covers storage, frame, snapshot and digest.
- Import contracts: `lint-imports` reports 11 kept, 0 broken. `checkpoint` and `tick_digest` are in
  `CORE_PUBLIC_SURFACE` and out of `MEMBRANE_SURFACE`, and they are in the membrane's forbidden list, so the SEM
  membrane can't reach a checkpoint's cells. The new allowlist entries (`struct`, `functools`,
  `typing.TYPE_CHECKING`, protocol's `typing.Any`) match the imports. `test_tooling_config` passes in the worktree
  (38 passed). In the archive copy, two tests that shell out to `git ls-files` fail only because the copy isn't a
  repository.
- The `sim_core.md` edits are in place: 3,764 words before and 3,760 after. §9's member list matches
  `StateDigest`'s order and row forms. The new `default`/`snapshot` columns are within §6's existing per-field list
  ("the default for older saves", "its snapshot channel and quantization"), so §6 didn't need to change.
- The `LOADER` writer is declared in the registry, and no code holds a token for it, which is what the brief asked
  for. The README's "restore writes nothing" is true: `restore` builds a new grid at rest.
- The destroyed-region gap's file says honestly that `region_id` doesn't close it, and names Phase 6's CSG
  footprints (D26) as its step.
