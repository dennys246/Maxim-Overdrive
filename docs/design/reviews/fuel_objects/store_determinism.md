# Determinism and replay, round 1: 6.0b PR (2), the fuel store (c3b4b4f0)

## What I checked

Read in my copy (`<scratchpad>/review_store/determinism`): `CLAUDE.md`, `docs/code_review.md` (the Determinism and
replay row), `fire_solid.md` §1.1–§1.4, §5.4, §5.5, the 6.0b plan, O265, and the whole of `fuel.py`, `fuel_rows.py`,
`fuel_geometry.py`, `overlap.py`, `scene_fuel.py` and `topology.py`, plus the `scene.py` and `inputs.py` hunks and
`simulation.py`'s `from_scene` and `from_documents`.

Ran (`<venv>/bin/python`, `PYTHONPATH=src`, no bytecode):
- `test_determinism.py`, `test_replay.py`, `test_scene_fuel.py`, `test_fuel_objects.py`, `test_overlap.py`,
  `test_formats.py`: **4140 passed, 2 xfailed**.
- `test_inputs.py`, `test_validation.py`, `test_scene_v1.py`, `test_extremes.py`: 580 passed and 2 failed. Both
  failures are in `test_validation.py` and both need `git ls-files`, so I could not verify them in a non-repo export.
- **Golden header diff.** I parsed the old and new header JSON of `alley.log` and of `intent_log_header.json` and
  compared them key by key. In each file exactly two values moved: `scene/version` went from 2 to 3, and
  `scene/digest` went from `ff4b0a77…` to `f80b2f3a…`. Only the header line of `alley.log` changed, and the other 105
  lines (74 of them `tick_digest`) are byte-identical. The old digest survives only in `alley-raw2.log`, which is
  kept on purpose and whose refusal now names `scene`.
- **Proof that the PR moves no tick bits.** I rebuilt the base tree by reverse-applying `diff.patch` to a copy and
  recorded the scripted golden session (`record_golden`) on this Mac at base and at head. The 105 body lines are
  **byte-identical**. Both differ from the Linux golden at ticks 3 and 40, in the same way at base and at head. That
  difference comes from the environment, which the known gap `replay-across-environments-checks-no-outcome-class`
  covers. It does not come from this PR. That is as far as the re-recording claim can be checked off Linux, and it
  is consistent.
- **Hash seeds.** I built `tests/fixtures/formats/v3/scene.yaml` into a `FuelStore` under `PYTHONHASHSEED` 0, 1, 7
  and 123, and hashed every column's bytes plus `area_m2`. All four runs gave the same hash (`dbe55682…`), the same
  region ids (`floor 1, post 2, kindling 3, plank 4`) and `region_id` = [3, 4].
- **Grid independence.** The same build at dx 0.2, 0.1 and 0.05 gave the same table hash and the same region ids.
- **Mutations**, each restored afterwards (`diff -r` against the tree is clean for `src` and `tests`):
  - `(*inserts, *paints)` in `Scene.build`: 199 passed, so the change survives (D2).
  - `itertools.chain(paints, inserts)` in `Scene.build`: this is D1's fix. 199 passed, and paint is interleaved with
    mask creation again.

Read for sources of nondeterminism:
- Iteration order. `initial_density` iterates sorted items. `component_order` sorts by chemistry id. `taken` is a
  set used only for membership. `_refuse_overlap` walks the objects in id order. Construction applies the entries in
  list order.
- `overlap.py` is integer-only: squares, no float and no square root.
- Arithmetic. Strips and segment centres are computed in integer µm and half-µm. `node_thicknesses_m` uses repeated
  multiplication. `area_m2` uses `fsum` within an object and a sequential `+` across objects.
- No clock, RNG or builtin `hash` is added (the static scan in `test_determinism` passes).

## Findings

### D1: SHOULD-FIX. `src/simcore/core/scene.py::Scene.build` now makes every primitive's mask before the first paint

`topology.apply(grid, (*paints, *inserts), fuel=fuel)` unpacks the `paints` generator into a tuple, so every
full-grid mask is built and held at once. The comment two lines above it ("a generator: each primitive's mask is made
as Topology paints it, never all at once") is now false, and so is the contract in `topology.apply`'s docstring
("construction's hundreds of full-grid masks").

- **Measured on `alley_box` at 0.2 m,** with `mask` and `paint` instrumented. Base:
  `mask paint mask paint …`. Head: `mask ×6, paint ×6`.
- **Failure scenario:** a content scene with hundreds of primitives built at 0.05 m holds hundreds of full-grid
  boolean masks at once. That is a peak-memory regression on every scene build, including fuel-free scenes on the
  shipped path, and no test catches it. Determinism is untouched: masks don't depend on what has been painted.
  Performance's lens owns the cost.
- **Fix (verified):** `itertools.chain(paints, inserts)`. I ran it: interleaving restored, and `test_scene_fuel`,
  `test_fuel_objects` and `test_scene_v1` give 199 passed, 2 xfailed. A test that counts the masks alive at the first
  paint would guard it.

### D2: SHOULD-FIX. No test holds the fuel inserts after every paint in the construction batch (`src/simcore/core/scene.py::Scene.build`, §1.4, O216)

The commit claims "Entries insert after every paint in the construction batch", and §1.4 and O216 require it.

- **What I ran:** I swapped the batch to `(*inserts, *paints)`. `test_scene_fuel`, `test_fuel_objects` and
  `test_scene_v1` all stay green (199 passed).
- **Why the order is observable:** it decides region id assignment. With the swap, the fuel regions take ids 1 and 2
  and the primitives move up. Region ids reach the cell `region_id` field, the `objects.region_id` column and, from
  raw-4 on, the tick digest. So a reorder would change every digest of a fuel scene while every test stays green.
- **Fix (unverified):** in `test_each_entry_becomes_a_region_with_no_cell_and_an_object_in_entry_order`, also assert
  that every fuel region's id is greater than every primitive region's id.

### D3: SHOULD-FIX. Undigested fuel tables are safe at this head only because no fuel scene can reach a `Simulation`, and nothing pins that (`src/simcore/core/simulation.py::Simulation.from_documents`, `scene.py::Scene._fuel_requests`)

- **What O265 says:** PR (2) is "fuel objects from the scene, digested and replayed", kept whole "because a store
  whose rows go undigested breaks replay on every tick that holds one". At c3b4b4f0 the store is neither owned by
  `Simulation` nor digested. The commit message defers both to a raw-4 commit that waits for O275, and O275 is not
  in this tree.
- **Why that is safe today:** I gave `tests._log.start` the shipped documents with one rod entry added.
  `inputs.build` accepts the scene and its identity, then `Scene.build` raises
  `TypeError: a scene with fuel entries is built with the fuel catalogue and the fuel store's draft`. No fuel scene
  reaches a tick, so nothing the digest can't see reaches replay today.
- **What is wrong with it:**
  1. That unreachability is the only thing between this head and O265's replay break. No test pins it, and it is
     stated nowhere in the tree: no plan line, no `TEMPORARY` marker. Only the commit message says so. Wiring
     `catalogue` and `fuel` into `from_documents` before the digest lands would put undigested rows into replayed
     ticks with every test green.
  2. A host handed a fuel scene fails with a `TypeError`, not a `Refused`.
- **Failure scenario:** the raw-4 commit slips, PR (2) merges at this head, and a later PR wires the draft into
  `Simulation`. Fuel objects then change the world while the tick digest stays the same, and replay reports exact on
  a run it cannot reproduce.
- **Fix (unverified):** land the digest commit before PR (2) merges, as O265 rules. Until then, either add a strict
  test that `Simulation.from_documents` refuses a fuel scene, or record the interim state in the plan. If PR (2)
  merges without the digest, this becomes a BLOCKER.

### D4: NIT. The `geometry` column stores the authored floats, not whole µm (`src/simcore/core/fuel_rows.py::_geometry`)

Centres, footprints and the overlap test all go through integer µm (F13), but `geometry` keeps `Placement.origin_m`
and `size_m` exactly as written.

- **Measured:** an `origin_m` of `0.41` and one of `0.41000000000000003` are both admitted with identical `box_um()`,
  but they store different `geometry` bytes.
- **Why it doesn't matter yet:** the scene digest differs too, so there is no replay hazard today.
- **Why it will:** once raw-4 digests `geometry`, the stored truth of one placement depends on how it was spelled. An
  `imagine` from JSON is one such spelling.
- **Fix (unverified):** store `um / UM_PER_M` for each coordinate and size, as `footprint` already does.

### D5: NIT. The commit message says "the 105 tick lines are unchanged"

The file has 105 lines after the header, and 74 of them are `tick_digest` records. The substance of the claim holds
(all 105 are unchanged). Only the wording is off.

## Not findings

- **Hash-seed and grid independence of the store:** measured above. The tables and region ids are identical across
  four seeds and three spacings.
- **The golden re-recording:** checked as far as off-Linux allows. Only `scene.version` and `scene.digest` changed, in
  both fixtures. Base and head record byte-identical tick lines on this Mac, and the environment line in the header is
  unchanged, which is consistent with the same image.
- **`FuelStore.commit`** bumps `version` only when the draft changed the tables. A refused entry raises out of
  `constructing`, the caller never commits, and `test_a_refused_entry_leaves_the_store_unchanged` covers that.
- **`Tables.area_m2`:** the sequential sum across objects is order-dependent, but the order is fixed (id order) and
  the docstring says so. A rebuild must sum in the same order, which raw-4's rebuild test should hold.
- **`_refuse_overlap`** reports the first overlapping object in id order, so the refusal message is deterministic.
- **`initial_density`'s merge of loadings with variant defaults** depends on dict insertion order, but that order is
  the recipe file's, so it is deterministic. Spec v1's variants are PR (4)'s.
- **Not verifiable in the export:** the Linux bits of the golden, and the two `git ls-files` tests in
  `test_validation.py`.
