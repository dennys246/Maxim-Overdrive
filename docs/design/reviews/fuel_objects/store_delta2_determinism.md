# Determinism and replay, delta round 2: 6.0b PR (2)'s fold (c4b58c4a)

## Correction first

My delta-1 report dated the owner's ruling (c) 2026-12-25. The ruling is dated 2026-12-24, as the fold's commit
message, the red gate's reason and B94 now say. The D3 row below uses that date.

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| Dd1 (NIT): `Tables` decided whether its index was stale by count alone | **fixed** | `fuel.py::Tables.solids` keeps the index in `_Built` together with the geometry array it was built from. It rebuilds when the `objects["geometry"]` it reads is a different object. **Mutations:** with the identity check dropped, `test_tables_replaced_at_the_same_count_judge_overlap_by_their_own_objects` goes red (1 failed). With the index always rebuilt, `test_tables_that_keep_their_objects_keep_their_overlap_index` goes red (1 failed). **Why identity on the array is sound:** `readonly.frozen` copies into an immutable `bytes` buffer, so the same array is the same geometry. `frozen_columns` makes new array objects on every call, so every restore or rebuilt mapping misses the cache and rebuilds. **Residual:** `_solid` reads `kind` as well as `geometry`. I tried to keep the same geometry array while swapping the `kind` column through `frozen_columns`. The array identity breaks, so the index rebuilds, and a kind that doesn't match its geometry row is refused by `placement_of` (`bad_axis`). It is not reachable. **Rebuild equals incremental:** for the v3 fixture at dx 0.2, 0.1 and 0.05, under `PYTHONHASHSEED` 0, 1, 7 and 123, `Tables` from the bare columns gives the same `_boxes` (`np.array_equal`) and `_solids`, and repeated reads return the same index object. |
| D3 (SHOULD-FIX, round 1): fuel tables undigested | **deferred**, confirmed (owner's ruling (c), 2026-12-24). Trigger: the commit in which Simulation owns the store, then the raw-4 digest commit after O275. #200 stays draft until both land. | `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store` is still `xfail(strict=True, raises=TypeError)` with the corrected date, and it XFAILs in my run. The fold adds no path from a scene with fuel to a Simulation. |
| Pd1, Ed2 (NIT, Physics and Executor lenses; I set a status because their fold touches my lens): sizes were not normalised | **fixed** | `fuel_geometry.py::Placement.__post_init__` holds `origin_m` and `size_m` as `um / UM_PER_M`. `fuel_rows._geometry` reads them plainly. **Mutations:** with the size normalisation removed, `test_two_spellings_of_one_placement_store_the_same_bytes` goes red on `[radius]` and `[length]` (2 failed). With the origin normalisation removed, it goes red on `[origin]` (1 failed). This confirms the commit's claim. **Differential probe** (`<scratchpad>/review_delta2/det2_probe/idem.py`): 2 × 200,000 random rods and slabs, seed 1 and seed 2, the second under `PYTHONHASHSEED=9`. Origins run up to ±1e9 µm and sizes from 1 µm to 1e9 µm, each spelled as `um/1e6`, `um*1e-6`, ±1 ulp or a 17-digit round trip. Each trial checked four things: the Placement equals the canonical one; re-normalising is idempotent; `placement_of(_geometry(p))` round-trips; the geometry bytes and `solid_of` are equal. Result: **0 disagreements**. |

I set no other status. Fd1 (deferred to B94) and Ed5 belong to other lenses. Their folds change no stored byte, as I show below.

## What I checked

- **simcore resolves in my copy:** `<scratchpad>/review_delta2/determinism/src/simcore/__init__.py`.
- **Test suites:** `test_replay`, `test_scene_fuel`, `test_fuel_objects`, `test_overlap`, `test_inputs`, `test_determinism`, `test_playtest_logs`, `test_scene_v1` and `test_formats`. Result: **4,357 passed, 3 xfailed**. One of the xfails is the strict red gate, and its reason carries the corrected date.
- **Store bytes, c4b58c4a against f35a6c7b.** I hashed every column of all three tables plus `area_m2` for the v3 fixture.
  - At c4b58c4a I ran dx 0.2, 0.1 and 0.05 under hash seeds 0, 1, 7 and 123 (12 runs).
  - At f35a6c7b, from a copy of the delta-1 export, I ran the same three spacings under hash seeds 0 and 5 (6 runs).
  - All 18 runs gave `97547c1f4d68f247`.
  - So moving the normalisation from `_geometry` into `Placement` changed no stored byte, and the Ed5 check moved no region or row.
- **Tick bits.** I recorded the scripted golden session (`record_golden`, header included) at c4b58c4a. Compared with `cmp`, it is **byte-identical** to my delta-1 recordings at f35a6c7b and at c3b4b4f0 (106 lines each).
- **Fixtures and data.** `diff -rq` of `tests/fixtures` and of `data` between the f35a6c7b and c4b58c4a exports is clean. The replay goldens and the intent-log header fixtures did not move.
- **Ed5 (a)'s new refusal at read, against committed scenes.**
  - `alley_box.yaml` has 6 solids, the thinnest 400,000 µm across.
  - The v0–v2 scene fixtures are refused at their version anyway ("repo-only, never migrated"), so the floor changes acceptance only for v3 scenes.
  - Every replay log's scene still replays: `test_replay` is green.
- **Mutations: 6**, each restored.
  - Identity check dropped: 1 red.
  - Index always rebuilt: 1 red.
  - Size normalisation removed: 2 red.
  - Origin normalisation removed: 1 red.
  - Two more runs of the same size and origin mutations against the whole `test_fuel_objects` module. Both stayed green, because the spellings guard lives in `test_scene_fuel`.
  - Afterwards `diff -r` of `src`, `tests` and `scripts` against `<scratchpad>/review_delta2/tree` was clean.
- **Read:** the fold's hunks in `fuel.py`, `fuel_geometry.py`, `fuel_rows.py`, `fuel_catalogue.py`, `scene.py`, `scene_fuel.py`, `topology.py`, `overlap_index.py` and `inputs.py`, and the new tests in `test_fuel_objects.py` and `test_scene_fuel.py`.

## New findings

None in my lens.

## Not findings

- **A primitive's extent floor depends on where its ends round** (probe `<scratchpad>/review_delta2/det2_probe/thin.py`).
  - Scene primitives aren't held to whole micrometres. `scene._um` rounds each end on its own, so a box authored 2.0005 mm wide is accepted at 1,047 of 2,000 origins (0.3 µm steps) and refused at the other 953.
  - Equal input bytes still give equal acceptance on every IEEE machine, so determinism holds.
  - The floor judges the same integer solid that overlap judges, so the check agrees with what it protects.
  - Whether primitives should be whole micrometres, as fuel placements are, is a Physics and Trust question. B67 is its home.
- **`_built` is an init field,** so `dataclasses.replace` carries it forward. The identity check rejects it whenever `objects` changes, as both tests show. `compare=False` keeps it out of `Tables` equality.
- **`Placement.__post_init__` reads its inputs through generators.** Origin is consumed before sizes, so the order of refusals is unchanged: origin first, then sizes.
- **`-0.0` in an origin is stored as `0.0`.** That was already true in `_geometry`, and it now holds at `Placement` as well.
- **The insert-order check now raises `TypeError` instead of `ValueError`.** No ordering or bit effect.
- **Unverifiable in an export:** the Linux bits of the golden (CI only), and tests that need `git ls-files`. I did not run the latter.

Statuses by count: fixed 2 (Dd1; Pd1/Ed2 as one row), deferred 1 (D3), rejected 0, open 0. New findings: none.
