# Executor, round on 0820a521 + c9228ffe: the fuel store digested (raw-4)

Reader: Executor (E). Copy: `<scratchpad>/review_raw4/executor` (an export of 7700091a). Interpreter: `<venv>/bin/python`,
run from the copy's root with `PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1`; `simcore.__file__` and
`maxim_overdrive.__file__` confirmed inside the copy.

**Run state, first.** The owner paused box_quiet `--kind check` partway through this round. One pytest job was queued
before the pause (`tests/test_fuel_objects.py test_inputs.py test_tick_digest.py test_fields.py test_checkpoint.py
test_determinism.py test_replay.py`, `-n 4`). It ran after the report's first version was delivered: 392 passed in 42 s, none failed.
I ran no plants. **None of the three deletion proofs was re-run.** Each is assessed below by reading the code and is
marked "unverified (box paused)". Before the pause I ran two plain Python scripts directly. Neither is a pytest, mypy or
lint run, and neither edits a file (scripts in `<scratchpad>/review_raw4/executor-scratch/`). Their results are below.
The copy holds no plant, so there was nothing to restore.

## Findings

### Er1 NIT: the `_fuel → 0` deletion proof's count ("17 red") is smaller than what that plant reddens

`tests/test_tick_digest.py::test_the_digest_of_one_tick_is_its_golden_bytes`,
`tests/test_tick_digest.py::test_every_digested_registry_field_is_a_member_and_every_saved_one_a_checkpoint_slot`, and the
commit message's proof list.

Failure scenario: with `StateDigest._fuel` returning 0, no `fuel_*` member is ever refreshed. Reading the code, these
tests also go red, beyond the 14 forged-restore cases and the 3 member-10 tests:

- GOLDEN_TICK_1 goes red. Its digest combines the 23 fuel members. I verified this directly (below): dropping those
  members reproduces the old raw-3 bytes only when the scheme is raw-3, so under raw-4 the plant gives a third value.
- The registry-slot test goes red. `fuel_objects`, `fuel_segments` and `fuel_nodes` are digested in the registry, but
  they would be missing from `checkpoint.members`, so `digested <= members` fails.
- The v2 `alley.log` replay goldens go red, because they were recorded with member 10.

So the claim of "17 red" either came from a subset of modules it doesn't name, or it is undercounted. The proof's
conclusion still holds: the tests can fail. Only the stated evidence is imprecise. Fix: name the modules the plant ran
over, or give the full count. Unverified (box paused).

The 4th member-10 test, `test_the_store_record_holds_the_counter_the_surface_and_the_version`, calls `fuel_members`
directly. That plant correctly leaves it green, which agrees with "3".

### Er2 NIT: the "a tick that leaves the store" test steps no tick

`tests/test_tick_digest.py::test_a_world_with_fuel_moves_member_10_and_a_tick_that_leaves_the_store_rehashes_none_of_it`

Its name and docstring ("the ticks after, which change no fuel, reuse every one of its digests") describe the
per-tick path, `StateDigest.update`. The body only calls `StateDigest.rest` three times.

The real risk is small. `update` and `rest` both reach member 10 through one method, `_fuel`, so changing the keying
there reddens this test. A change confined to `update` would not: for example, `update` stops adding `self._fuel(...)`
and a later code path supplies fuel some other way. Fix: step one empty tick of `sim` and assert that
`work.digest_bytes_hashed` excludes member 10's bytes, or rename the test to what it checks (`rest`). Unverified.

### Observation (no finding, for the Trust lens)

Without documents, `Simulation.restore` adopts `FuelSnapshot.limits` and `.components` unchecked. Member 10 hashes the
density columns' width and bytes but not the component names or the world limits. So a checkpoint with two equal-width
components swapped restores without documents. This matches what the commit and `checkpoint.py`'s comment claim
(tables, counter, surface and version are member 10's; shape is checked against documents). It is recorded here as
scope, not as a defect.

## Claims checked and found sound

- **"14 pre-6.0b members unchanged; 23 added, all `fuel_*`".** Verified by running
  `executor-scratch/golden_old.py`. It steps the GOLDEN_TICK_1 scene (determinism scene, 0.2 m, crate lit at tick 1) and
  takes the 15 non-fuel members (the 14 state members plus `records`). It recombines them under
  `SCHEME = "sha256/raw-3"`. The result equals the old golden `d73c1aa5…` exactly, and the new digest equals
  `f0d9b4cd…`. Member count is 38 = 15 + 23.

  This is stronger than the in-tree test
  `test_every_fuel_free_world_of_one_catalogue_digests_member_10_alike_and_its_other_members_ignore_the_store`, which
  compares only within the new tree. That test can still fail: if any earlier member read the store, `moved` would
  exceed `{"fuel_nodes.density"}`.
- **`from_scene` now goes through `constructed(catalogue=…)` and `check_ambient`.** Verified by running
  `executor-scratch/paths.py`. For a fuel-free scene, `make(SCENE, …)` (through `constructed`) and a direct
  `World(SCENE.build(…), fuel=no_fuel())` give identical tick-1 digests and identical member tuples, at 0.2 m and
  0.1 m.
- **Every changed caller passes the new required arguments.** Checked with an AST scan
  (`executor-scratch/calls.py`) of every `World(…)`, `from_scene(…)` and `constructed(…)` call in `src`, `tests`,
  `scripts`, `spikes/slice`, `spikes/slice2`, `spikes/specgen`, plus `spikes/llm`, `spikes/physics`,
  `spikes/person_reid_probe`, `spikes/specgen1c`, `tools` and `client`:
  - Every call passes `fuel=` or `catalogue=`, except `spikes/specgen/m5_golden_recorder.py:55`, as the commit says.
    That file's `Applier(world)` already lacks the required `tick_us` (`applier.py:90`), and earlier reviews record that
    it runs only in an old `git archive`.
  - The one `**kwargs` site, `tests/test_simulation.py::_sim`, goes through `make`, which defaults `catalogue`.
  - The only `Checkpoint(` construction is `checkpoint.take`, which passes `fuel=world.fuel`.
  - No `fuel is None` branch is left in `src` or `tests`.
- **Deletion proof 1, the token check** (unverified (box paused), by reading). `holds` requires a `WriterToken` that
  `claim` granted under the name "topology". `WriterToken` can't be built outside `claim` (`writers.py:46`). None,
  `object()`, `"topology"` and `scene._CONSTRUCTION` all fail `holds`. With the check deleted, `append` succeeds, so
  `pytest.raises(UndeclaredWriter)` fails in all 4 cases, which agrees with "4 of 4".
- **Deletion proof 3, set order in `scene_fuel.requests`** (unverified (box paused), by reading).
  - Request order sets each object's id (`append` checks `next_object_id`), so it changes `fuel_objects.object_id` and
    the per-object rows. The determinism test's `fuel_digest` now returns three tick digests that cover member 10.
  - Iterating regions through a set of str names varies with PYTHONHASHSEED. The test's own seeds are 0, 3 and 4, so
    "red at PYTHONHASHSEED=0" is consistent.
- **The forged-restore test can reach its bar.** `_fuel_fits` compares `limits` and `components` (names) only. So the
  with-documents forges of column values, counter, surface and version pass it and reach the digest check
  (`ValueError`), as the test expects.
- **The no-store restore test can fail.** With the `type(checkpoint.fuel)` check deleted, `None` or a dict reaches
  `FuelStore.restored`, which raises `AttributeError` (`s.tables`), so `pytest.raises(TypeError, match="a FuelSnapshot")`
  goes red. `Checkpoint.check()` doesn't read `fuel`.
- **Member 10 keyed on version is safe.** `FuelStore.commit` bumps `_version` whenever the draft's tables object changed
  (`fuel.py:254-257`). A fuel-free construction commits nothing, so every fuel-free world is at version 0.
- **raw-3 still reads.** `SCHEMES` keeps it. `test_the_last_raw_3_golden_reads_but_its_world_is_refused` would go red
  if raw-3 were dropped. The header test now uses raw-5 as its unknown scheme.

0 BLOCKER, 0 SHOULD-FIX, 2 NIT
