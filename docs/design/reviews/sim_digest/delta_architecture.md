# Step 6a, delta round: Architecture

**Scope.** The fold's diff only, `git diff 53f351e 9d614ef`, read against my round-1 report
(`round1_architecture.md`), the author's fold notes in this folder's README, O119
(`docs/design/decisions/boundaries/O119-the-protocol-names-snapshot-channels.md`), `sim_core.md` §2, §6, §7, §9 and
CLAUDE.md. I read every changed `src/` hunk, the window code in `grid.py` that the region cache depends on
(`_open_window`, `_prepare_commit`, `_roll_back`, `as_writer`, `_set_cells`, `field_version`), and the new tests. I
ran each check in an archive copy of `9d614ef` (`/tmp/claude-501/dlt-arch`), never in the worktree. The scratch tests
are `tests_dlt/` there. Per the stop rule this is the last round. Counts: 0 BLOCKER, 1 SHOULD-FIX, 5 NIT.

## Round-1 findings: status from the tree at 9d614ef

| Id | Status | What I checked |
|---|---|---|
| A1 (BLOCKER) | **fixed** | I reran the round-1 reproduction: a law running as `heat` in `w.writing(cells=True)` does `grid.regions["crate"].ids[...] = id`. It now raises `ValueError: assignment destination is read-only`, the window rolls back (`field_version` goes from `(0, 2)` to `(1, 2)`), and the crate keeps 27 cells. `CellStore.regions` builds over `_frozen("region_id")`, which is the owner at rest (a `readonly.frozen` array) and the window's frozen copy inside a window. `Region.__post_init__` refuses a writable `ids`. `test_a_region_reads_only_a_read_only_region_id` covers it. One residual is a NIT (DA4). |
| A2 (BLOCKER) | **fixed** | I reran the round-1 reproduction: `Simulation(cp.world(), config=cp.config)` after three steps now raises `ValueError: these cells are not a new world's…`. `authored=True` is passed only in `MaterialGrid.empty` (I grepped `src/`, `tests/` and `scripts/`). `Checkpoint.world()` and the tests that build a `MaterialGrid` from channels leave it False. A stepped authored grid can't start a second simulation, because `adopt` raises. `test_a_mid_run_state_is_refused_as_an_authored_world` covers it. See "The `authored` guard" below. |
| A3 (SHOULD-FIX) | **fixed, by the owner's ruling (O119)**, with a residual raised as DA1 | The registry's `snapshot` column is gone (`fields.py`, `docs/generated/fields.md`). `sim_core.md` §6 now points to the protocol. The duplication A3 named has moved rather than closed: see DA1. |
| A4 (SHOULD-FIX) | **fixed** | The README now lists `frames.py`, `checkpoint.py`, `config.py`, `pyproject.toml` and `tests/_imports.py`, with reasons, for the owner. |
| A5 (SHOULD-FIX) | **fixed** | `SimConfig` and `T3` live in `simcore.core.config`, and `checkpoint.py` imports `SimConfig` at runtime. `typing.get_type_hints(Checkpoint)` resolves `config` and `frame` (ran). `typing.TYPE_CHECKING` has left the core's allowlist. `lint-imports` reports 11 kept, 0 broken. `config` is in `CORE_PUBLIC_SURFACE`, is subtracted in `MEMBRANE_SURFACE`, and is on the membrane contract's forbidden list. The re-export is a NIT (DA5). |
| A6 (NIT) | **deferred**; trigger accepted: 6c's log reader, the first caller that needs the byte scheme alone | Unchanged in the tree, as the README records. |
| A7 (NIT) | **fixed** | `take` keeps the members it is given. `Simulation.checkpoint` passes `fresh.members()` from a `StateDigest.rest()`, which never refreshes `records` or `pilots`. `PER_TICK` is now applied only in `_state_members`. |
| A8 (NIT) | **fixed** | `Region.ids` has no default, and a writable `ids` is refused. `compare=False` stays. Two regions with different cells still compare equal, which is harmless now that the store hands out one cached table. |
| A9 (NIT) | **fixed in part**; residual deferred, trigger accepted: step 9's loader, the first producer other than `take` | `Checkpoint.check` refuses a frame later than the tick, an exposure start after the tick, sources that disagree with the live values, and region ids that aren't 1..n. My round-1 reproduction (`replace(cp, tick=500, exposure_start=1)`, with the frame's tick at 0) still restores at tick 500. `check` doesn't tie `exposure_start` to the physics cadence (with `physics_every=5`, tick 500 implies 496), and doesn't tie the frame's contents to the cells. In my scene this changed nothing, because it has no sources. A file loader has to check both. |
| A10 (NIT) | **deferred**; trigger accepted | The README says where the numbers went (`reviews/sim_tick/`, B5). The new §9 cost bullet carries the step-6a figures. |
| A11 (NIT) | **rejected by the author, reason accepted** | `empty` takes the scene's ambient by design, and the registry's docstring now says that temperature's default is the scene's. The trigger I gave (the first such field, 6.0a) stands as a note. |
| A12 (NIT) | **deferred**; trigger accepted: a third constructor | Unchanged. |

## New findings

### DA1, SHOULD-FIX: `encoding.CHANNELS` is a third list of channel names, and it disagrees with the registered owner

`src/simcore/protocol/encoding.py::CHANNELS`, O119's record, and
`tests/test_snapshot.py::test_the_snapshots_channels_are_the_v0_display_set_in_order_and_name_only_registry_fields`.

The registered contract vocabulary `snapshot.channels` (`docs/design/contracts.md`) is owned by
`client_rendering.md` §4.2 (`<!-- contract: snapshot.channels: material region crack temperature_c -->`), and
`protocol/catalogue.py::V0` implements it: `material`, `region`, `crack`, `temperature_c`. The fold adds
`encoding.CHANNELS`, and O119's record and the module comment say it is where "the protocol names channels". It
yields `material`, `crack`, `glow`, `temperature_c`: it has `glow`, which the owner doesn't have, and it maps
`region_id` to nothing where the owner has `region`. The test's name says "the v0 display set", but the test pins a
hard-coded list that is not V0 and never reads V0. The legacy snapshot's set predates this step (main's `snapshot`
returned the same keys), so behaviour hasn't changed. What changed is that a test-only legacy list is now recorded as
the owner of channel names, beside the contract's actual owner, and nothing ties the two together.
`lint_contracts.py` reads code spans in documents, not Python, so it can't see the mismatch.

**Failure scenario:** step 7 (which wires the `region` channel) or 6.0a reads O119 and adds a channel to
`CHANNELS`. The snapshot and its test gain it, but V0, `welcome`'s catalogue hash and `client_rendering.md` §4.2
don't, so the client never receives it and no check goes red. The other way round, someone follows the contract and
edits §4.2 and V0, and `CHANNELS` keeps drawing `glow` and no `region`, under a test that says it is "the v0 display
set". That is the same split A3 named, moved from the core into the protocol.

**Proposed fix (unverified):** say in O119's record and in `CHANNELS`'s comment that the channel names' owner is
`client_rendering.md` §4.2 and `catalogue.V0`, and that `CHANNELS` is the legacy test-path snapshot's mapping. Rename
the test so it doesn't claim V0. Record the `glow` and `region` differences as an open item with step 7 as the
trigger, or add a test that states the difference from V0 explicitly. If the author reads O119 as making `encoding`
the owner over §4.2, that conflicts with the contracts registry and needs the owner's word, not a fold.

### DA2, NIT: `world_v2.md` §2.5 still lists a snapshot channel per registry field

`docs/design/world_v2.md` §2.5 is marked "Superseded by `sim_core.md` §6's code registry", but it still says that
each field declares "its snapshot channel, quantization and `required` flag". After O119 that is the opposite of the
contract. The fold edited §6 in place and didn't touch this copy. Trigger: the next edit to `world_v2.md`, or cut the
bullet now (it removes words, so the budget is safe).

### DA3, NIT: `Region.__post_init__` checks the writeable flag, not whether the array can be made writable

`src/simcore/core/grid.py::Region.__post_init__`. A plain read-only view (`a.view()` with `flags.writeable = False`)
passes the check, can be made writable again, and follows later writes to its base. The guard is sound today only
because every caller passes a `readonly.frozen` array: the store's owner at rest comes from `_checked_channels` or the
commit's `frozen`, and the window's view comes from `_frozen`. The docstring's promise ("no holder can write the ids
through it") holds because of those callers, not because of the check. Trigger: any second place that builds a
`Region`.

### DA4, NIT: a narrowed reader reads `region_id`'s values through `regions` without declaring `region_id`

`src/simcore/core/grid.py::CellStore.regions` calls `require_read("regions")` and then `_frozen("region_id")`, which
skips the gate. My round-1 fix proposed `_channel("region_id")`, which would add `require_read("region_id")`. The fold
chose `_frozen` so the cache can be shared, and that is a defensible reading if `regions` is meant to include the id
array. But `sim_core.md` §5.1's "a law reads only what it declares" then has an exception nobody wrote down. Trigger:
the first law that declares `regions` without `region_id` (fire's 6.0a reads regions). Either state the inclusion in
the registry's `regions` row or add the check.

### DA5, NIT: the `SimConfig`/`T3` re-export keeps two import paths

`src/simcore/core/simulation.py::__all__`. No module under `src/` or `scripts/` uses the re-export; only tests do
(`tests/_sim.py`, `test_simulation.py`, `test_checkpoint.py` and six others). The import contracts don't care, since
both modules are on the public surface, and `s.SimConfig is c.SimConfig` (ran). But a compatibility alias with no
shipped caller is the kind of second path the one-owner rule discourages. Moving the tests' imports to
`simcore.core.config` would let the alias go. `tests/_imports.py` also keeps a blank line inside `_NAMES_CORE` where
`typing.TYPE_CHECKING` was. That is cosmetic.

### DA6, NIT: `Checkpoint.check` partial (see A9)

Recorded under A9 above, so no separate scenario here: `exposure_start` isn't tied to the cadence, and the frame
isn't tied to the cells. Trigger: step 9's loader.

## The region cache's key, path by path

Key: `(field_version("region_id"), topology_version, len(regions))`, where `field_version` is
`(rollbacks, versions["region_id"])`.

- **At rest:** the table is built over the owner, a `frozen` array that nothing mutates in place (windows copy it at
  open). Repeated reads return the same object (`test_frames_share_their_regions_masks_while_region_id_stands`).
- **A window with no `region_id` edit:** the key is unchanged, so the rest-built table is returned, still over the
  pre-window owner, whose contents equal the window's copy. Ran: `g.regions is rest` inside the window was True.
- **An edit in a window:** `_set_cells` bumps `versions["region_id"]` whenever a value differs, and pops the view.
  A name that takes no cell grows `len(regions)` (`test_a_region_named_inside_a_block_is_in_the_table_at_once`). An
  edit that changes nothing changes nothing a Region reads. An existing row's `solid` and footprint never change, and
  rows are never removed.
- **Rollback:** `_rollbacks` only rises, so every key reached before or inside the rolled-back window is
  unreachable afterwards. Ran: after a raising window, `regions` was rebuilt and every region's cells equalled those
  before the window.
- **Commit:** if the window edited `region_id`, the version has already moved. If not, the cached table may be over
  the window's frozen copy (when it was first built inside the window), which has the same contents as the new owner.
  That is correct, and it keeps one extra u16 grid alive until the next edit, which is a memory detail, not a defect.
- `Region.cells` is computed lazily from an immutable `ids` and is itself `frozen`, so a frame that holds a shared
  Region sees the moment the table was built, however late it reads `cells`.

I found no path where a cached Region reads differently from a freshly built one. The `topology_version` term is
redundant with the other two, but harmless.

## The `authored` guard

It is a real guard against the A2 path and the obvious variants. Only `empty` sets it, a loaded world can't set it
without someone writing `authored=True` by hand, and a stepped grid can't be re-adopted. It records how the grid was
born, not that it hasn't been stepped: an authored grid that a test writes through a raw window before handing it to
`Simulation` is still accepted at tick 0. No shipped path does that, because construction is the only writer before
adoption, and the brief's one job holds on every public path I tried. I don't count it as a band-aid: it is the
provenance check I proposed in round 1, enforced at the one constructor that needs it.

## Claims checked true

- `sim_core.md` is 3,764 words at `9d614ef` (`wc -w`), the same as at `ff025a9` before the step, so it didn't grow.
  §6's bullet now defers to the protocol, and §2, §9's member 4 and the checkpoint bullet are each stated once. The
  §9 rehash-key wording ("the regions' included") matches `StateDigest.rest`, which keys regions on
  `field_version("regions")`, the topology version.
- Member 4 rows now carry `solid`, as §9 says (`tick_digest._regions`).
- `Simulation.checkpoint` hashes a fresh `StateDigest` from the state it takes, and `restore` recomputes the members
  in `_adopt` and compares them before `adopt()`, so a refused restore leaves the cells free.
- `array_member` hashes the contiguous buffer and reports `nbytes`, and `sha256` accepts a C-contiguous array.
- `lint-imports`: 11 kept, 0 broken. Archive runs of `test_tooling_config`, `test_input_allowlist`,
  `test_checkpoint`, `test_snapshot`, `test_ownership` and `test_tick_digest`: see the result line below.
- Result: 288 passed and 3 failed in the archive copy. The 3 failures are `test_tooling_config`'s tests that shell out
  to `git ls-files`, and they fail only because the copy isn't a repository (`CalledProcessError`). All 3 pass in the
  worktree at `9d614ef`, run read-only.
