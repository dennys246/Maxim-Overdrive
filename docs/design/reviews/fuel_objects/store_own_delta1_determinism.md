# Determinism and replay, delta round on 2a46e74a

Lens: Determinism and replay (D). Copy: `<scratchpad>/review_own_d1/determinism`; interpreter `<venv>/bin/python`;
`simcore.__file__` confirmed inside the copy. Probe scripts live in `<scratchpad>/det_d1_scripts/`, outside the copy.
The copy was restored after every plant: `diff -r` of `src`, `tests` and `scripts` against `<R>/tree` is clean.

## Statuses

| id | status | evidence |
|---|---|---|
| Do1 | fixed | `tests/test_determinism.py::seeded` has a `"fuel"` case (`fuel_digest`: six sticks built from documents, each column's name, shape, dtype and bytes), and `test_runs_in_processes_with_different_hash_seeds_agree[fuel-0.2]` runs it under seeds 0, 3 and 4. I planted a set order and the test went red (below). The checklist's digest-commit item says this scenario then reads the tick digests. |
| Do2 | fixed | `src/simcore/core/simulation.py::_fuel_fits`, called from `_check_documents`, refuses a missing store, other limits or other components as `content_mismatch`. `tests/test_inputs.py::test_a_restore_refuses_a_fuel_store_its_documents_do_not_build` has one case per branch, and dropping each conjunct turns exactly its own case red (3 of 3). The tables and version stay unchecked until the digest commit; the checklist item says so. |
| Do3 | fixed | `docs/plans/checklists.md`, digest-commit item: "`StateDigest.rest` and `update` take the store, keyed on `FuelStore.version` (Do3)". `Simulation.checkpoint` compares fresh members with live ones, so it covers the store once `rest` takes it. The item names no test of its own for a between-tick commit that `checkpoint()` should refuse. Since O290, such a commit needs `World._fuel`, and the members close it, so I accept the item as written. |

## Findings

### Dd1 NIT: the built-twice test catches an `id` order by chance, not by construction

`tests/test_inputs.py::test_a_world_built_twice_holds_the_same_fuel_tables` (docstring), and the commit message's
"sorted by id(entry): red in 5 of 5".

Both the docstring and the commit say that six sticks make an order that varies "all but sure to differ" between two
builds. That holds for an unseeded draw (1 chance in 720 of escaping). It does not hold for an `id` order: two builds
in one process often reuse the same allocator slots in the same order. Here is what I measured with the plant
`out.sort(key=id)` (the `InsertFuel` objects) at the end of `scene_fuel.requests`. Over 30 builds in one warmed
process (`fuel_digest`), 17 gave the same digest, and 16 of 29 adjacent pairs agreed. So in that state the two
builds of the test agree about half the time, and the test passes. In practice it went red in all 11 runs I made: 5
with the test alone, and 6 with the fuel, scene, inputs and determinism modules together. The pytest stream between
the two builds seems to break the reuse, but nothing in the test makes it do so.

Failure scenario: a later change orders fuel by `id`. The test's two builds land on reused slots, the order comes out
the same twice, and the gate is green. A third build in a later process then disagrees with the recorded one. The
hash-seed test is no backstop: it caught this plant too, but only through the same chance in each child process.

Proposed fix (unverified): word the docstring as "an `id` order usually differs; an unseeded draw all but surely".
Building a third time, with throwaway allocations in between, would make reuse less likely but would still be chance.
No shipped code orders by `id`, so this is about the claim, not about current behaviour.

## What I checked

- The fold's diff (12 files) and the commit message's determinism claims; `World.fuel`, `FuelStore.snapshot` and
  `restored`, `Tables.solids` (its lazy `_built` cache), `Checkpoint.take`, `_check_documents`, `_fuel_fits`,
  `scene_fuel.requests` and `tests/_fuel.py` (`SIX_STICKS`, `fuelled_documents`).
- **Unplanted, across hash seeds:** 12 subprocesses (`env -i` with an explicit `HOME`, `PATH`, `PYTHONPATH` and
  `PYTHONHASHSEED`, seeds 0 to 11) gave one fuel digest, `3bfb335c…`.
- **Set-of-regions plant** (`by = {r.region: r for r in out}; return [by[n] for n in {r.region for r in out}]`): 12
  seeds gave 12 different digests, no two alike, so the commit's claim reproduces. The hash-seed fuel case was red
  under a parent `PYTHONHASHSEED` of 0 and of 7. The commit says it is red "at its first seed", which holds only when
  the parent's order differs from seed 0's: under a parent seed of 0 it failed at seed 3. For this plant, seeds 0, 3
  and 4 give three different digests, so at most one can match the parent and the case is red whatever the parent
  seed. For a general set-order defect, escaping needs all three children to land on the parent's order, so the
  claim of strength by construction holds for set orders. Under a parent seed of 0, every other test in the fuel,
  scene and inputs modules stayed green (160 passed), and under seed 2 only the entry-order test went red. The
  hash-seed case is therefore the guard that counts.
- **In-process plants against the built-twice test:** an unseeded `random.shuffle` was red 5 of 5. `out.sort(key=id)`
  was red 5 of 5 alone and 6 of 6 in the four-module run (each run also red the hash-seed fuel case). A sort by
  `id(entries[i])` was red 5 of 5. The 30-build count in Dd1 shows the `id` result is luck.
- **The snapshot changes no state and no digest:** in a probe I read `World.fuel` 50 times on a six-stick world,
  forced `tables.solids` (which sets the shared cache) and drafted a store restored from the snapshot each time. The
  store's `tables` stayed the same object, its version stayed 1, and `_state_members()` stayed equal. Against a twin
  that never reads, the tick digests over 3 physics steps were equal, and so were the members after 3 more ticks with
  reads interleaved. Each read gives a new, equal `FuelSnapshot`.
- **Guards in `_fuel_fits`:** I dropped each of the limits, components and presence conjuncts in turn, and each made
  only its own case red (3 of 3).
- **Suite, unplanted:** `test_replay.py test_inputs.py test_fuel_objects.py test_scene_fuel.py test_determinism.py -k
  "not cross"`: 320 passed, 2 xfailed, nothing skipped. That includes
  `test_the_committed_golden_replays_digest_for_digest_where_its_bits_match` (the raw-3 golden) and the raw-2
  refusal test.

## Not findings

- **`fuel_digest` leaves out the version, limits and components.** It guards construction order, and those three
  values don't depend on order: the version is 1 for any build, and the limits and components come from the
  catalogue.
- **The lazy `_built` cache.** A reader that forces `solids` on a snapshot sets the cache on the world's `Tables`.
  The cache is derived from the read-only geometry column and is checked by identity, so it cannot change an
  outcome. The probe above shows no member moved.
- **Restore without documents skips the fuel shape check.** Materials and limits are skipped the same way ("trusted
  until step 9", sim_core §2). This is not new in the fold.
- **`Checkpoint.take` reads `world.fuel`.** It returns the same value as the old `snapshot()` call, and the
  checkpoint's tables are the world's `Tables` object.
