# Wire integrity, delta round 1: 6.0b PR (2)'s fold (f35a6c7b)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| W1 (shipped path: a v3 scene with fuel passes `inputs.build`, then `from_documents` raises TypeError) | deferred | The owner's ruling (c) (relayed): #200 stays draft until Simulation owns the store. The trigger is that commit. `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store` is `xfail(strict=True, raises=TypeError)` and goes through `Simulation.from_documents`, the shipped path. I ran it and it xfails. Its reason names the commit that flips it. My suggested `TEMPORARY` marker was overruled by (c), so I don't count its absence. Its assertion is weaker than its name (Wd6). |
| W2 (no gate rows for the scene's fuel gates) | fixed | `scripts/gate_rows_fuel.py` lists `scene_fuel.py`, `fuel_geometry.py` and `fuel.py` in `FUEL_GATE_MODULES`, merged into `GATE_MODULES`, with rows for `FuelEntry.from_document`, `check_entries`, `check_ambient`, `requests`, `Placement`, `axis_of` and the rest. I ran `lint_gates.check_gates` over src, scripts and tests and got `[]`. `test_lint_gates.py` passes, the uncoded-ValueError test included. |
| W3 (the 1 mm tolerance defined twice) | fixed | One `OVERLAP_TOLERANCE_UM`, in `fuel_geometry.py:55`. `fuel`, `scene_fuel` and `fuel_catalogue` import it, and no other definition is in src. A grep of docs finds no stale `scene_fuel.`/`fuel.OVERLAP_TOLERANCE_UM`. The same evidence fixes A3 and P5 for the Wire part. |
| W4 (fire_solid §7 file name, §5.2 version) | fixed | §7 now says `core/world_limits.py`. §5.2 says "`SCENE` is v3 (6.0b)" and that `fuel:` entered at v3 along x, y or z (O267). `wc -w` gives 5,903, and the hunk's removed and added words are 135 each. This also fixes A4 for these sections. |
| W5 (two false claims in c3b4b4f0's message) | fixed | Both are corrected first in f35a6c7b's message and in `store_fold.md`'s corrections paragraph. The ambient claim is now true: `Scene._fuel_requests` calls `check_ambient` whenever a catalogue is given. |

I also checked T1's second half, since it touches my contract table. `inputs.build` now judges each entry against its recipe, so it refuses `unknown_recipe`, `kind_not_admitted` and out-of-range sizes. It still accepts scenes that the store's admission refuses (Wd1), so I'd call T1's second half only partly met. T keeps that call.

## What I checked

Read: BRIEF, `commit.txt`, `store_fold.md`, my round-1 report, `store_trust.md` T1, the fold's src/scripts/data/pyproject hunks (14 files) and fire_solid's hunk. Also fire_solid §1.3, §1.4 and §5.1's catalogue list, the known gap file, `fuel.py`, `fuel_geometry.py`, `fuel_rows.py::_geometry/placement_of`, `scene_fuel.py`, `scene.py::build/_fuel_requests`, `inputs.py::build`, `grid.py::name_region/name_object`, `topology.apply`, `simulation.py::from_documents`, `lint_gates.check_gates` and the uncoded-error test, and the ownership scans in `tests/test_ownership.py`.

Greps over `src scripts tests docs`:
- the producers and consumers of `Tables(`, `.solids`, `OverlapIndex`, `OVERLAP_TOLERANCE_UM`, `name_object` and `refuse_past_objects` (32 sites);
- every `except ValueError`/`TypeError` in src and scripts (13, none around a scene build, `inputs.build` or the fuel store);
- every caller of `inputs.build`/`from_documents` (1 in src);
- the old and new tripwire test names (the known gap file, the generated `known_gaps.md` and the fold record all carry the new name, and nothing carries the old one);
- `range_exceeds_limits` in docs (2).

Ran, with `<venv>`, from my copy, with `simcore` resolving inside it:
- `test_scene_fuel test_fuel_objects test_inputs test_overlap test_fuel_catalogue test_lint_gates test_fields test_formats test_ownership test_refusals`: 4306 passed, 3 xfailed.
- `test_tooling_config` and `test_records` with `-k "red_gate or gap"`: 10 passed.
- Probe `<scratchpad>/review_delta1/wire_probe/p2.py` (Wd1). Two identical rods: `inputs.build` accepts, and `Scene.build` with the catalogue and a draft refuses `space_taken`. 2,050 rods clear of each other: `inputs.build` accepts, and `Scene.build` refuses `world_limit_objects`.
- Probe `p3.py` (Wd5): `replace(tables, objects=<other one-object columns>)` keeps the old index, and `admit` lets a rod into the space the objects column holds.
- Plants (Wd2): a `grid.name_object(...)` call in `applier.py` leaves the applier scan and the world-edit scan green (20 passed). The same plant with `name_region` turns both red. With `name_object` added to `OUTCOME_CALLS` and `WORLD_EDITS`, `test_ownership.py` passes (108) and the `name_object` plant turns both red.
- Afterwards, `diff -r` of src, tests and scripts against `tree` was clean.

### Contract table (fold's additions and changes)

| Contract (owner) | Producers before → after | Consumers before → after | Notes |
|---|---|---|---|
| Fuel inserts come last in a batch (fire_solid §1.4, O216) | none → `topology.apply` raises `ValueError` on a cell edit after an `InsertFuel` | `Scene.build` (chain: paints then inserts), physics (no law may request `insert_fuel`, so it can't reach this), imagination (PR (4)) | No caller catches it. Its type doesn't match the fold's TypeError rule (Wd3). |
| `grid.name_object` (new world edit; Topology is its one caller, fire_solid §1.4) | `_insert_fuel` used `name_region` with a full-grid zero mask → `name_object`, which writes `regions` only | `topology._insert_fuel` | The runtime window still requires the writer. The static ownership scans don't see it (Wd2). |
| `OVERLAP_TOLERANCE_UM` (fire_solid §1.3's 1 mm) | `fuel.py` and `scene_fuel.py` → `fuel_geometry.py` only | `fuel`, `scene_fuel`, `fuel_catalogue`, tests | One holder now. The rule is stated once, in §1.3. |
| `Tables.solids` (derived, "never stored", fuel.py's docstring) | none → `appended` (via `with_solid`), `__post_init__` rebuild when the count differs | `FuelDraft._refuse_overlap` | `compare=False` has no effect: `Tables.__eq__` already raises on its numpy columns. The rebuild is keyed on count only (Wd5). Nothing checkpoints or digests it yet, and the digest commit must leave it out. |
| Geometry column in whole µm (fire_solid §1.1 says "f64 per kind" and no unit rule) | authored floats → `coordinate_um`/`whole_micrometres` then `/ UM_PER_M` | `placement_of` → `_solid`, the future digest | It round-trips to the same µm `solid_of` uses, so the index and the exact test agree. |
| `FuelDraft.refuse_past_objects` (§1.3's object limit) | new; `Scene._fuel_requests` calls it before the window | `Scene.build` | It restates `judge`'s object check in the same module (same code and message shape). That's acceptable. `inputs.build` doesn't call it (Wd1). |
| `inputs.build` judges entries (inputs' "the header never names …") | ambient only → ambient plus `scene_fuel.requests` (recipe, kind, sizes) | `Simulation.from_documents` | Store-admission refusals are still not judged (Wd1). |
| `scene_fuel.requests` no longer judges the ambient | `requests` → its callers (`Scene._fuel_requests`, `inputs.build`) | both callers check first | Every caller in src was updated. |
| Catalogue refuses any admitted size ≤ 2 mm (fire_solid §1.3, under `range_exceeds_limits`; no new code, per (c)) | `_within_limits` → `_seen_by_overlap` | `FuelCatalogue` (`inputs.build`, tests) | No shipped recipe exists (`data/` has none). The fixtures pass. §5.1's list of what the code refuses is stale (Wd4). |
| ValueError → TypeError, five sites (`FuelDraft.append`, `FuelStore.__init__`, `node_thicknesses_m` ×2, `Placement` arity) | — | No upstream `except ValueError` wraps any of them. `Refused` subclasses ValueError, so the change only moves them out of the "refusal" family, which is right for invariants. | Step 9's save loader must refuse a density-width mismatch with a code before `FuelStore` is built. fire_solid §5's save list already makes the loader the validator, so this isn't a finding. |
| Gate registry (`gate_rows_fuel.py`) | none → 33 rows, 3 gate modules | `lint_gates` | Clean. `FuelStore` and `FuelDraft.append` are marked "meets", but their only raise is now a TypeError, so neither refuses input. T's call. |
| Tripwire's test name (known gap `closes_at`) | `…_in_a_carve…` → `test_no_committed_scene_lays_fuel_in_a_carve` | the gap file, generated `known_gaps.md` | Consistent. Nothing stale. |

## New findings

**Wd1, SHOULD-FIX: `src/simcore/core/inputs.py::build` (its comment), `tests/test_inputs.py::test_a_fuel_entry_its_catalogue_refuses_refuses_the_world` (its docstring), and the claim in f35a6c7b's message and `store_fold.md`.**
Each says the entry judgement means "a header never names a scene the build refuses". That is false. `inputs.build` runs `scene_fuel.requests` (recipe, kind, sizes) but none of the store's admission.

Scenario, run in p2:
- Two identical rods: `inputs.build` accepts and gives an identity. `Scene.build(…, catalogue=, fuel=draft)` refuses `space_taken` ("overlaps fuel object 1").
- 2,050 rods clear of each other (`MAX_FUEL_ENTRIES` is 4,096, `max_objects` 2,000): `inputs.build` accepts. The build refuses `world_limit_objects`.

The segment, padded-node and area limits are in the same position.

Today's runtime harm is nil. The only caller is `from_documents`, which builds right after, and today it fails with TypeError first. After the flip, the build refuses before any header is written. The harm today is a false claim on the record, and an `inputs.build` contract that will be wrong when PR (4) or step 9 reads it.

Fix (unverified), either of:
- narrow the comment, the docstring and the correction to "each entry against its recipe";
- have `inputs.build` admit the entries into a draft of an empty store (`refuse_past_objects`, then `admit` and `append` per entry). The broad phase makes that cheap.

Either way, the message's claim gets corrected first in the next fold commit.

**Wd2, SHOULD-FIX: `tests/test_ownership.py::WORLD_EDITS` and `::OUTCOME_CALLS`, against the new `src/simcore/core/grid.py::MaterialGrid.name_object`.**
Both scans are guards that CLAUDE.md names (`test_only_topology_edits_the_world`, `test_the_applier_writes_no_outcome_field`). They match world edits by method name: `{"destroy", "paint", "name_region"}`. Before the fold, Topology named fuel regions through `name_region`, which the scans see. The fold moved this to a new world-edit method the scans don't list.

Scenario, run: a `grid.name_object("x", fp)` call planted in `applier.py` leaves both tests green. The same plant with `name_region` turns both red. The window's writer check still refuses it at runtime, but only on a path a test happens to run.

Fix (verified): add `"name_object"` to both sets. `test_ownership.py` then passes (108), and the plant turns both red.

**Wd3, NIT: `src/simcore/core/topology.py::apply`, the order check raises `ValueError`.**
The same fold turned five invariant guards into `TypeError` because a bare ValueError reads as an uncoded refusal (`Refused` is a ValueError). This new guard is an invariant too: `Scene.build`'s chain fixes the order, and no law may request `insert_fuel`. It escapes the uncoded-error test only because `topology.py` isn't a gate module. Scenario: a later `except ValueError` around a batch (PR (4)'s imagine path) treats a programming error as a refused input. Fix (unverified): raise `TypeError`, and update the test's `pytest.raises`.

**Wd4, NIT: `docs/design/fire_solid.md` §5.1, the `FuelCatalogue` bullet.**
This bullet owns the list of what each catalogue code refuses, and it still says `range_exceeds_limits` covers "each kind's largest object, slabs ≤ 2 mm". The catalogue now also refuses any admitted size ≤ 2 mm (a rod's diameter among them) under that code. §1.3 states the rule but not the code, so a reader of §5.1 misses a refusal path. Fix: "slabs ≤ 2 mm" becomes "sizes ≤ 2 mm", which adds no words.

**Wd5, NIT: `src/simcore/core/fuel.py::Tables.__post_init__`, `solids` rebuilt only when the count differs.**
`solids` is an init field, so `dataclasses.replace(tables, objects=…)` with the same object count keeps the old index. Run (p3): one-object tables with the other store's objects column admit a rod exactly on the object the column holds. No caller does this today. The trigger is the commit where Simulation owns the store (checkpoint and restore), or any `replace` on `Tables`. Fix (unverified): make `solids` `init=False`, always derived in `__post_init__`, with `appended` passing the grown index through a private constructor; or rebuild whenever the given index doesn't match the objects' geometry.

**Wd6, NIT: `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store`.**
The red gate asserts only `"kindling" in world_of(sim).grid.regions`. Scenario: the flipping commit passes a throwaway draft to `Scene.build` and never commits it into a store Simulation owns. The region is named, the TypeError is gone, and the strict gate flips green with no fuel in any store, which its name promises. Fix (unverified): the flip commit also asserts the store Simulation holds one object with that `region_id`. Name that in the reason now so it isn't lost.

## Not findings

- `itertools.chain(paints, inserts)` keeps §1.4's order. `inserts` is a list built before the window, so `_fuel_requests`' refusals (ambient, count, recipe) all come before any paint.
- The geometry column round-trips: `placement_of` reads back the same µm that `solid_of` uses, so the index and the exact test agree with the authored placement.
- `OverlapIndex.first_overlap` raises `ValueError` on an odd or negative tolerance. Its only argument is the module constant, and `overlap_index.py` isn't a gate module.
- `requests` dropping its own ambient check: both callers in src check first. Nothing else calls it.
- No `TEMPORARY` marker or roadmap row for the crash. The owner ruled a strict red gate (c), and the gate exists on the shipped path.
- Commit claims checked and true: the five ValueError → TypeError sites (count: 5); "one OVERLAP_TOLERANCE_UM"; fire_solid stays at 5,903 words; the ambient cap whenever the catalogue is given; the tripwire's rename carried into `closes_at` and the generated index; `overlap.py`'s docstring no longer says containment is always overlap.
- Not checkable here: the memory and timing numbers (Performance's lens), and the guard proofs listed in the commit (Executor's).
