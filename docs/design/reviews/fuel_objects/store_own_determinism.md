# Determinism and replay, round on c5905641: the world owns the fuel store

Lens: Determinism and replay (D). Copy: `<scratchpad>/review_own/determinism`; interpreter `<venv>/bin/python`;
`simcore.__file__` confirmed inside the copy. Probe scripts live in `<scratchpad>/det_scripts/` (outside the copy).
After every plant the copy was restored; `diff -r` of `src`, `tests`, `scripts` against `<R>/tree` is clean.

## Findings

### Do1 SHOULD-FIX: no check holds fuel construction across hash seeds; the new "built twice" test runs in one process

`tests/test_inputs.py::test_a_world_built_twice_holds_the_same_fuel_tables`, with
`tests/test_determinism.py::test_runs_in_processes_with_different_hash_seeds_agree`.

The commit claims "two builds give byte-identical tables". The test builds twice in one process, so it cannot see
anything that depends on `PYTHONHASHSEED` (iterating a set of names), which is exactly what CLAUDE.md's determinism
guard exists for. The cross-process guard compares tick digests only, of the `cells` and `bodies` scenarios: neither
holds a fuel object, and no digest member covers the fuel tables yet, so it is blind to them twice over.

Failure scenario, run: I planted a set-ordered request list at the end of `scene_fuel.requests`
(`by = {r.region: r for r in out}; return [by[n] for n in {r.region for r in out}]`, no builtin `hash`, so the static
scan doesn't see it). A two-stick scene then builds different tables under different seeds (table hash `45eb…` under
seeds 0, 1, 3, 4, 5, 10, 11; `b619…` under 2, 6, 7, 8, 9; objects swapped against their region ids). With the plant,
`test_inputs.py test_fuel_objects.py test_scene_fuel.py test_replay.py test_determinism.py -k "not cross"` is **fully
green under PYTHONHASHSEED=0** (279 passed), including the new built-twice test and the hash-seed test. Under seed 2
only `test_scene_fuel.py::test_each_entry_becomes_a_region_with_no_cell_and_an_object_in_entry_order` goes red, by
the luck of the seed (5 of 12 seeds I tried). An unseeded run catches it about 40% of the time; a fixed seed may never.

Honest scope: today's shipped code is seed-independent. Four separate subprocesses with an explicit environment
(`env -i`, PYTHONHASHSEED 0, 1, 12345, random) built the fuelled world's tables to one hash, `0421028a…` (1 object,
15 segments, 210 nodes, 4 components). The defect is the missing guard, which the digest commit inherits: its fuel
members make the hash-seed test able to see fuel only if one of its scenarios holds fuel, and neither does.

Proposed fix (unverified): add a fuelled scenario to `seeded` (the `_fuelled()` documents with two sticks, its
checkpoint's fuel columns hashed, or its tick digests once raw-4 lands), and say in the built-twice test that it is
the in-process half. Either now or as a named item of the digest commit's checklist line.

### Do2 SHOULD-FIX: restore with documents checks the material table and action limits by value, but not the fuel store's limits, components, or presence

`src/simcore/core/simulation.py::_check_documents` (and `Simulation.restore`).

`_check_documents` compares the checkpoint's held material table and action limits with the documents' by value. The
fuel snapshot holds the analogous values, `limits` (the world limits) and `components`, and they are not compared
with `inputs.catalogue`. Nor is a checkpoint with `fuel=None` refused when the documents build a store (every
`from_documents` world now has one).

Failure scenario, run (`det_scripts/do2.py`): a fuelled world, one step, `cp = sim.checkpoint()`; then
`replace(cp, fuel=replace(cp.fuel, limits=replace(limits, max_objects=1)))` restores with the run's own documents and
is accepted (max_objects 1 against the documents' 2000); `replace(cp, fuel=None)` restores with the documents too,
to a world with no store, and its member digests equal the original's. Once `imagine` inserts fuel (PR (4)), the
first world would refuse an insert the live run accepted: the restored run diverges from the run it claims to be.

This is beyond the named gap. The commit names "restore adopts a checkpoint's fuel unchecked" and the checklist's
closing test is "a restore with one fuel column changed is refused". That test closes the tables; the world limits
are not state any digest member will hold (sim_core §2 trusts config, materials and limits until step 9 only where
`_check_documents` checks them against documents), so the raw-4 members will not close this.

Proposed fix (unverified): in `_check_documents`, refuse (`content_mismatch`, an existing code) when
`checkpoint.fuel is None` or its `limits` differ from `inputs.catalogue.limits` or its `components` from
`component_order(inputs.catalogue.chemistry)`; a test per branch. Or name it in the digest commit's checklist line
beside the column test.

### Do3 NIT: the digest commit's checklist line doesn't name the checkpoint's live-versus-fresh check

`src/simcore/core/simulation.py::Simulation.checkpoint`, `docs/plans/checklists.md` (the digest commit's item).

`Simulation.checkpoint` refuses a state its digest doesn't reflect (delta DD1) by comparing fresh members with live
ones. A between-tick write to the store (a test calling `world_of(sim).fuel.commit(...)`) is invisible to that check
until fuel members exist. The raw-4 members fix it automatically only if `StateDigest.rest` gets the store too (it
takes `grid, exposure, body` today). Proposed fix (unverified): the checklist line says `rest` and `update` both take
the store, keyed on `FuelStore.version`, and a test commits between ticks and expects `checkpoint()` to refuse.

## What I checked

- The diff (9 files) and the commit message's determinism claims; `checkpoint.py`, `tick_digest.py`,
  `simulation.py` (`restore`, `_adopt`, `checkpoint`, `_constructed`, `_check_documents`), `fuel.py`
  (`FuelSnapshot`, `FuelStore`, `Tables`, `appended`, `FuelDraft`), `fuel_rows.py`, `overlap_index.py`,
  `readonly.py`, `scene_fuel.requests`, `inputs.build`, `log_header.py` (`SCHEMES`, `WORLD_KEYS`), `replay._check_world`;
  sim_core §2, §9, §12, §14; O113; `test_replay.py`'s raw-2 golden test.
- Cross-seed construction: 4 subprocesses, explicit `env -i` environment, seeds 0, 1, 12345, random: one table hash.
- Plants, each restored: (1) `component_order` sorted by `hash`: seeds disagree; caught by
  `test_the_density_columns_run_in_component_id_order`. (2) requests sorted by `hash(region)`: caught by the static
  scan (both seeds) and the entry-order test (seed 0 only). (3) requests in set order: green under seed 0 across 279
  tests, red under seed 2 by one test (Do1). 12 seeds probed for (3).
- Snapshot immutability: 22 columns × 4 write attempts (item write, `setflags`, base `setflags`, mapping assignment),
  88 refused; `FuelSnapshot` and `Tables` attribute assignment raise `FrozenInstanceError`.
- Baseline unplanted: `test_inputs.py test_fuel_objects.py test_scene_fuel.py test_replay.py test_determinism.py -k
  "not cross"`: 315 passed, 2 xfailed. The tick digests are unchanged by this commit (the raw-3 golden replays green).
- Restore probes (Do2): 2 forged checkpoints accepted with the run's documents.

## Not findings

- **A snapshot can't move after `take`.** Its columns are `frozen` (bytes-backed) arrays behind `MappingProxyType`, in
  a frozen `Tables`; `commit` replaces `_tables`, never edits it. The restored and the live store share one `Tables`
  and its lazily set `_built` cache; that cache is derived from the read-only geometry column, and `OverlapIndex` is
  persistent (`with_solid` returns a new one), so sharing it is deterministic.
- **The version on restore.** Kept, so a later digest key (sim_core §9: rehash when the key moves) matches the live
  run's. A fresh `StateDigest` on load seeds every member anyway, so the key value can't make a restore hash
  different bytes.
- **Construction is one batch.** A scene with fuel commits the store once, version 1, whatever its object count;
  refused builds leave no store (the draft is discarded). Deterministic.
- **The unchecked adoption itself** is named in the commit, the checkpoint comment and the checklist, inside a draft
  PR that ruling (c) holds until the digest commit; not a hidden gap.
- **`FuelStore.commit` accepts a draft of another store that shares its tables** (a restored store and its source):
  no shipped caller can do it; only construction commits.

## Answers

**Q: A Checkpoint taken at c5905641 carries fuel no digest covers. Once the raw-4 digest commit lands, can such a
checkpoint be restored, or must it be refused by version?**

Neither question arises for real data, and no version is needed; the digest commit must still do four things.

1. **No such checkpoint can reach raw-4 code.** A `Checkpoint` is in-memory only: "It has no file format; step 9's
   save serializes it (O113)" (`checkpoint.py` docstring); sim_core §9: "A checkpoint holds … in memory … step 9's
   save serializes it (O113)"; O113: 6a builds "a loaded state … as an in-memory checkpoint with no file format".
   Nothing pickles or unpickles (CLAUDE.md, trust boundary). So a checkpoint taken by c5905641's code dies with its
   process; a process running the digest commit's code can only hold checkpoints its own code took. A format version
   belongs to step 9's save, the first thing that makes a checkpoint outlive its code; adding one now designs ahead
   of O113.
2. **If one were forged in-process (a test building a `Checkpoint` with raw-3 members), restore already refuses it,
   by digest, not by version.** `_adopt` recomputes every state member from the adopted world (`StateDigest.update`)
   and requires `self._state_members() == members`. Raw-4 adds fuel members, so a raw-3 `members` tuple is shorter
   and unequal: `ValueError("the checkpoint's state does not match its digests (sim_core.md §9)")`, nothing adopted.
   That holds only if raw-4 adds members (or changes their names or bytes); it does by construction. `Member`
   carries no scheme, so the refusal is by mismatch, which is enough while checkpoints are in-memory.
3. **What does outlive the code is the intent log, and that is versioned already.** A log recorded at c5905641 names
   `tick_digest: sha256/raw-3`, whose tick digests don't see the fuel. Tier-1 replay rebuilds from construction, never
   from a checkpoint, and refuses a log whose world part (`WORLD_KEYS`, which includes `tick_digest`) isn't the
   replaying simulation's (`content_mismatch`). The raw-2 → raw-3 precedent (O251) is
   `test_5bs_raw_2_golden_reads_but_its_world_is_refused`: the old golden is kept byte for byte, reads whole, and its
   replay is refused naming the scheme.

**What the digest commit must do:**
- Bump `tick_digest.SCHEME` to `sha256/raw-4`, keep `sha256/raw-3` in `log_header.SCHEMES` (readable, not
  replayable), keep `tests/fixtures/replay/v2/alley.log` byte for byte as the raw-3 golden with a test like the raw-2
  one (its replay refused naming `tick_digest`), and record a new golden (§12: a recorded change, named in the
  commit). Every `from_documents` world now holds a store, even the alley's empty one, so every golden's digests move.
- Add the fuel members to sim_core §9's list, its one owner (the checkpoint bullet then holds them too), seeded at
  construction, on load and after a rollback, and rehashed when `FuelStore.version` moves; `StateDigest.rest` and
  `update` both take the store, so `Simulation.checkpoint`'s live-versus-fresh check covers it (Do3).
- Close the named gap with the checklist's test (a restore with one fuel column changed is refused), and add the
  cases the members can't see: limits, components and a missing store against the documents (Do2).
- Hold fuel construction across hash seeds in a subprocess test with a fuelled scenario (Do1).
