# Determinism and replay, delta round 1: 6.0b PR (2)'s fold (f35a6c7b)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| D1 (SHOULD-FIX): every mask made before the first paint | **fixed** | `scene.py::Scene.build` passes `itertools.chain(paints, inserts)`. When I put back `(*paints, *inserts)`, `test_each_primitive_is_masked_as_it_is_painted_and_fuel_inserts_last` went red (1 failed, 210 passed). Region ids and every tick bit are unchanged (see below). |
| D2 (SHOULD-FIX): nothing holds the inserts after every paint | **fixed** | Two guards now hold it. (a) `topology.apply` refuses a cell edit after an insert. With `chain(inserts, paints)`, 5 tests went red. (b) With `chain(inserts, paints)` and Topology's order check also disabled, the spy test's region-id assertion still went red, together with `test_a_cell_edit_after_a_fuel_insert_in_one_batch_is_refused` (2 failed). The id ordering that the digest will see is therefore held on its own, without relying on the order check. |
| D3 (SHOULD-FIX): undigested tables are safe only because nothing reaches a Simulation | **deferred** (owner's ruling (c), 2026-12-25). Trigger: the commit in which Simulation owns the store, then the raw-4 digest commit after O275. Condition: #200 stays draft until both land. | The unreachability is now pinned. `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store` is `xfail(strict=True, raises=TypeError)`, and it xfails in my run. Wiring the catalogue and the draft into `from_documents` flips it. The replay break itself (O265) is still open by design until the digest commit, and the owner ruled it so. The TypeError-not-Refused half was ruled as no new refusal code. Nothing in `docs/plans` or `docs/known_gaps` records the interim state. It lives only in the fold table and the gate's reason. That is acceptable for a draft PR. |
| D4 (NIT): geometry stored as authored floats | **fixed** | `fuel_rows.py::_geometry` stores `coordinate_um(c)/UM_PER_M` and `whole_micrometres(s)/UM_PER_M`. When I restored the raw floats, `test_two_spellings_of_one_placement_store_the_same_geometry_bytes` went red (1 failed). The table bytes are unchanged for the v3 fixture (hash below). |
| D5 (NIT): "105 tick lines" | **fixed** | The fold's commit message says "alley.log has 105 lines after its header, 74 of them tick digests". |

I set no status on another lens's finding.

## What I checked

- **simcore resolves in my copy:** `<scratchpad>/review_delta1/determinism/src/simcore/__init__.py`.
- **Test suites.** I ran `test_determinism`, `test_replay`, `test_scene_fuel`, `test_fuel_objects`, `test_overlap` and `test_inputs`: **325 passed, 3 xfailed**. One of the xfails is the new strict red gate.
- **Broad phase against the exact pairwise scan.** I wrote a differential probe, `<scratchpad>/review_delta1/det_probe/diff.py`, and ran it twice (seeds 1 and 2, the second under `PYTHONHASHSEED=5`).
  - Each run was 4,000 trials, with mixed boxes and cylinders on all three axes and 0–40 placed solids per trial.
  - Scales were 3, 10, 1.5 mm, 5 mm and 200 mm, at tolerances 0, 2, 1000 and 2000 µm. Production uses 1000 µm, which the Hypothesis test (0–6 µm) never reaches.
  - Each trial compared `OverlapIndex(placed).first_overlap` and the index grown with `with_solid` one solid at a time against `next(i for i, s in enumerate(placed) if overlaps(...))`.
  - Result: 2,348 and 2,355 trials with a hit, and **0 disagreements**.
- **Why the broad phase is order-independent** (read):
  - `np.flatnonzero` returns ascending positions, and the exact test runs over them in that order. So the answer is the lowest overlapping position, which is what the old scan returned.
  - Everything is int64. Coordinates are bounded by `MAX_LENGTH_M`, which is 1e9 µm, so nothing overflows.
  - The prefilter is sound. A solid shrunk by half the tolerance lies inside its box shrunk by the same amount, because a cylinder's radius and ends shrink by `half`. Strict open-interval tests on the shrunk boxes are therefore necessary for the exact test's interior-point test. A degenerate shrunk solid can pass the prefilter, but the exact test then returns False.
- **Tables.solids rebuild** (probe `det_probe/rebuild.py`). I built the v3 fixture at 0.1 m, then constructed `Tables` from the columns alone. The result: `_boxes` is `np.array_equal`, both are int64, and the `_solids` tuples are equal. The incremental path (`appended`) and the rebuild both derive from the stored `geometry` column through `placement_of`/`solid_of`, so they cannot diverge. `compare=False` keeps the index out of `Tables` equality.
- **Hash seeds and grid spacings.** I built `tests/fixtures/formats/v3/scene.yaml` into a store under `PYTHONHASHSEED` 0, 1, 7 and 123, at dx 0.2, 0.1 and 0.05 (12 runs). Each run hashed every column's bytes plus `area_m2`.
  - All 12 runs at f35a6c7b gave `dbe55682d876d590`, region ids `floor 1, post 2, kindling 3, plank 4` and `region_id` [3, 4].
  - The round-1 tree (c3b4b4f0) gave the identical hash.
  - So the geometry normalisation changed no byte for the authored literals, and lazy construction moved no region id.
- **Tick bits.** I recorded the scripted golden session (`record_golden`, header included) on this Mac at c3b4b4f0 and at f35a6c7b. The two outputs are **byte-identical**: 106 lines each, compared with `cmp`.
- **Fixtures.** `diff -rq` of `tests/fixtures` between the c3b4b4f0 and f35a6c7b exports is clean. The fold's diff touches no fixture, so the replay golden and the intent-log header fixture did not move.
  - The one data-file change, in `limits.yaml`, is a comment. `inputs._entry` digests the parsed document, so the comment does not move the header's digest. That agrees with the clean `test_replay`.
- **Mutations: 5 runs**, each restored. Afterwards `diff -r` against the tree was clean for `src`, `tests` and `scripts`.
  1. The tuple put back in place of `chain`: 1 red.
  2. Inserts first: 5 red.
  3. Inserts first with the order check disabled: 2 red, the id assertion among them.
  4. The order check alone disabled: 1 red.
  5. Raw floats in `_geometry`: 1 red.
- **Read:** the whole of `overlap_index.py`, and the fold's hunks in `fuel.py`, `fuel_rows.py`, `scene.py`, `scene_fuel.py`, `topology.py`, `grid.py::name_object`, `regions.py` and `inputs.py`.

## New findings

### Dd1: NIT. `src/simcore/core/fuel.py::Tables.__post_init__` decides staleness by count alone

The index is rebuilt only when `len(self.solids) != self.objects_count`.

- **Why it is safe today:** `Tables` is constructed only by `empty`, by `appended` (which extends `solids` in step with the objects) and by a caller passing columns alone.
- **Failure scenario:** a later change constructs `Tables` with changed `objects` and the old `solids` at the same count, for example by `dataclasses.replace(tables, objects=...)` (all init fields carry over) when an object is consumed and another added in one step. The broad phase then judges overlap against stale shapes. A run restored from a checkpoint rebuilds `solids` from the geometry, so the live run and the restored run would refuse different `imagine`s. That is a replay divergence that the digest cannot see, because `solids` is not digested.
- **Trigger:** the first code path that removes or moves a fuel object, or that `replace`s a `Tables`.
- **Fix (unverified):** make `solids` non-init (`field(init=False)`) and always derive it in `__post_init__`, with `appended` passing the grown index through a private constructor. Alternatively, have raw-4's rebuild test assert `solids` equal to a fresh rebuild after every tick.

No other new defect in my lens.

## Not findings

- **The red gate flips when Simulation owns the store, not when the digest lands.** On the branch there can be a window, between the "Simulation owns the store" commit and the raw-4 commit, in which fuel reaches ticks undigested. That window is inside a draft PR under the owner's (c). The plan's item 7 tests (the `FuelStore` members' tick-digest break, the rebuild digest equal to the running digest) are what close it. They are not a gap in this fold.
- **`check_ambient` now runs in both `inputs.build` and `Scene.build`.** It is pure and only refuses, so it has no ordering or bit effect.
- **`grid.name_object` versus `name_region` with a zero mask.** Both go through `_new_region`, and the region ids are identical, as measured above.
- **`OverlapIndex` holds no set or dict.** Its answer is independent of hash seed by construction, and the PYTHONHASHSEED=5 differential run confirmed it.
- **Unverifiable in an export:** the Linux bits of the golden (CI only), and tests that need `git ls-files`. I did not run the latter.
