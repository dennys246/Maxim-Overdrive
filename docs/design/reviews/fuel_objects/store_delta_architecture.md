# Architecture, delta round 1: 6.0b PR (2)'s fold (f35a6c7b)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| A1 (BLOCKER) shipped path crashes, store has no caller | deferred (owner's ruling (c)): reason, the PR is not whole until Simulation owns the store; trigger, that commit; held by a strict red gate | `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store`, `xfail(strict=True, raises=TypeError)`, reason names O265, (c) and the flipping commit; ran: XFAIL. `Simulation.from_documents`/`from_scene` still call `scene.build` without a catalogue or draft, as (c) allows. No new refusal code (checked `refusals.py` diff: none). The half claim "the header never names a scene the build refuses" is false: see Ad1 |
| A2 (BLOCKER) no declared or enforced writer for the fuel tables; `fuel_pending` not retired | deferred: reason, lands with the digest commit inside the same PR (owner's (c)); trigger, that commit; held by plan `6_0b_fuel_objects.md` scope item 1 (Topology the one writer, retire `fuel_pending`) and the fold row | `fields.py` still `reserved=True`, writers `()`, `fuel_pending` present; `FuelDraft.append` takes no token. Residual not folded: the `fields.py` module docstring (lines 10–11) still says "no storage and no writer until 6.0b builds `FuelStore`", false at this head; and nothing mechanical holds A2 to the PR (Ad3) |
| A3 (SHOULD-FIX) two owners of the 1 mm tolerance | fixed | One `OVERLAP_TOLERANCE_UM` in `fuel_geometry.py:55`; `fuel.py`, `scene_fuel.py`, `fuel_catalogue.py` import it; grep of `fuel*.py scene*.py overlap*.py` for another `1000` literal finds none. Residual NIT (not re-raised): the three messages still spell "1 mm" (`fuel.py:172`, `scene_fuel.py:91`) instead of formatting from the constant, which round 1's fix asked for. The owner choice is sound: `fuel_geometry` is below the catalogue, `scene_fuel` and `fuel`, so no cycle; `overlap.py` stays parameterised |
| A4 (SHOULD-FIX) fire_solid states replaced rules | fixed | Status line names O267, O280; §1.3 now "a scene's solid primitives as authored (O280)"; §5.2 says v3 and "along x, y or z: O267"; §7 names `core/world_limits.py`. `wc -w` = 5,903, flat as claimed. §1.3's new "Admitted sizes exceed 2 mm, so overlap sees containment" matches `fuel_catalogue._seen_by_overlap` |
| A5 (NIT) Topology doesn't hold end-of-batch | fixed | `topology.apply` refuses a non-insert after an insert; `test_a_cell_edit_after_a_fuel_insert_in_one_batch_is_refused` (passes; the window rolls the region back). Layer is right: Topology owns O216's order. See Ad4 for its exception type |
| A6 (NIT) two overstated claims | open (half fixed) | Ambient half fixed: `Scene._fuel_requests` checks the cap whenever the catalogue is given, test passes. The second half is neither folded nor listed in `store_fold.md`: `fuel.judge`'s docstring still says "before anything is allocated" though `FuelDraft.admit` has already built the rows; §1.3's "checked before allocation" likewise |
| A7 (NIT) limits and components have two holders | deferred: reason and trigger given in `store_fold.md` (the store is built from the catalogue when Simulation owns it) | `FuelStore.__init__` unchanged. Only the fold record carries the deferral (Ad3) |

Other lenses' findings whose fold touches mine (my read, not a status override): D2/E4 share A5's fix (fixed as above); W3/P5 share A3's (fixed). T1's second half, "the header never names a scene the build refuses", is not achieved (Ad1).

## What I checked

- Read: `BRIEF.md`, `commit.txt`, `store_fold.md`, my round-1 report, all 22 code/config/script hunks of `diff.patch`, the 4 doc hunks (fire_solid, the known gap, checklists, B94), plan `6_0b_fuel_objects.md` scope item 1, `fields.py` docstring and fuel rows, `grid.name_region`/`name_object`, `tests/test_ownership.py`'s world-edit and applier scans, `tests/test_lint_gates.py`'s uncoded-ValueError rule, boundaries §5.4.
- Confirmed `simcore.__file__` resolves inside my copy.
- Ran 7 modules (`test_inputs test_scene_fuel test_fuel_objects test_overlap test_fuel_catalogue test_fields test_lint_gates`): 304 passed, 3 xfailed (the A1 red gate and the two known-gap gates), 0 failed.
- Probes and mutations, 3, each restored; `diff -r` of `src`, `tests`, `scripts` against `<R>/tree` clean:
  1. Two coincident rods in one v3 scene: `inputs.build` accepts them (Ad1). The build refuses the same scene `space_taken` (the store's own check, `test_scene_fuel.py:204`).
  2. A `grid.name_object(...)` call appended to `applier.py`: `test_ownership.py` 108 passed (Ad2).
  3. Ad2's fix plus mutation 2: `test_only_topology_edits_the_world` and `test_the_applier_writes_no_outcome_field` go red (2 failed); fix alone: 108 passed.
- The five ValueError to TypeError changes: each read against its reachability. `Placement` arity is fixed by the `Tagged` schema (`AXES`/`SIZES` per kind); `node_thicknesses_m`'s two checks are bounded by the catalogue's ranges and node reach; stale rows and density width are caller order and construction. All five are programming errors, and `test_lint_gates.py:224` states the house rule ("TypeError stays for programming errors"), so they are root-cause reclassifications, not a dodge of the lint.

## New findings

### Ad1 SHOULD-FIX: `inputs.build` judges only part of what the build refuses, so "the header never names a scene the build refuses" is false
`src/simcore/core/inputs.py::build`, `src/simcore/core/fuel.py::FuelDraft.admit`, `::FuelDraft.refuse_past_objects`.

The fold added `requests(...)` to `inputs.build` and the commit and fold table say this means the header never names a scene the build refuses. It covers recipe, kind and range only. Fuel against fuel overlap, the object limit (`max_objects` 2,000 against `MAX_FUEL_ENTRIES` 4,096), and the segment, node and padded-node limits are judged only in `FuelDraft` during `Scene.build`. Scenario (probe 1, run): a scene with two coincident `stick_like` rods passes `inputs.build`, so a header names it; once Simulation owns the store, `from_documents` refuses it `space_taken`. The same holds for 2,001 entries. Architecturally this is the same judgement in two lists that already disagree, the "repeated at each call site" shape: each future build-time check has to be remembered here too.
Fix (unverified): one owner. Either `inputs.build` runs the fuel half of construction (admit and append each entry into a throwaway `FuelStore` draft built from the catalogue, which needs no grid if region ids are taken from a counter), or both call one `scene_fuel` function that does every catalogue and store judgement. Until then correct the claim in `store_fold.md` and the commit's successor message.

### Ad2 SHOULD-FIX: `grid.name_object` is a new world edit that the ownership scans don't know
`src/simcore/core/grid.py::MaterialGrid.name_object`, `tests/test_ownership.py::WORLD_EDITS`, `::OUTCOME_CALLS`.

The fold replaced `grid.name_region(..., zeros mask)` with a new verb, `name_object`, that writes the regions table. B43's static scans list edits by name (`{"destroy", "paint", "name_region"}`), so the new verb falls outside both: a `grid.name_object` call from `applier.py` leaves `test_ownership.py` at 108 passed (mutation 2). The runtime window (`_require_edit("a region", "regions")`) still refuses a caller without Topology's or construction's claim, so this is a regressed static guard, not an open write path; but the scan exists so that no requester even spells an edit, and the applier's "no outcome call" rule (B43) now has a hole.
Fix (verified, mutation 3): add `"name_object"` to `WORLD_EDITS` and `OUTCOME_CALLS`. Both scans then go red on the stray call, and pass on the tree.

### Ad3 NIT: A2's and A7's deferrals have no mechanical holder
`tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store`, `src/simcore/core/fields.py` (module docstring, fuel rows).

The red gate flips when a fuel scene builds through `from_documents` and its region exists. A commit that wires the store into Simulation flips it without declaring `TOPOLOGY` as the tables' writer, retiring `fuel_pending`, giving `FuelDraft` a token (A2), or building the store from the catalogue (A7). Those are held only by the plan's scope prose, `store_fold.md` and "#200 stays draft", none of which a test reads. Meanwhile `fields.py`'s docstring is false now (a store exists with no declared writer).
Fix (unverified): fix the docstring now ("reserved until the commit in which Simulation owns the store"); and either a second strict red gate asserting the registry declares Topology as the fuel tables' writer (`raises=AssertionError`), or put A2's and A7's items on the plan's PR (2) checklist so the hand-off review reads them.

### Ad4 NIT: Topology's order refusal raises `ValueError`, against the convention this same fold applied five times
`src/simcore/core/topology.py::apply`.

"A cell edit after a fuel insert" is a programming error (no document reaches it: `Scene.build` chains paints then inserts). The fold reclassified five such guards to `TypeError` because a `ValueError` reads as a refusal (`Refused` subclasses `ValueError`). Scenario: PR (4)'s `imagine` path wraps its Topology call in `except ValueError` (as `intents.py:41,122` do around parsing) and reports the misordering to an agent as a refusal instead of crashing loudly. Topology is not a gate module, so the lint doesn't see it.
Fix (unverified): raise `TypeError`, and change the test's `pytest.raises`.

### Ad5 NIT: the red gate's `raises=TypeError` got wider in this fold
`tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store`.

The five reclassified guards now also raise `TypeError`, among them `FuelStore.__init__`'s density width and `FuelDraft.append`'s stale rows. Scenario: the follow-up commit wires a store whose `components` come from the wrong chemistry; `FuelStore` raises `TypeError`, the gate stays xfailed, and the author reads it as "not yet wired" rather than "wired wrong". `raises=` can't narrow below `TypeError` here.
Fix (unverified): in the gate's body, catch the `TypeError` and assert it is `Scene._fuel_requests`' message ("built with the fuel catalogue"), so any other `TypeError` fails the gate outright; or accept the width and say so in the reason.

### Ad6 NIT: `Tables.solids`' staleness test is the row count
`src/simcore/core/fuel.py::Tables.__post_init__`.

`solids` is an init field, so `dataclasses.replace(tables, objects=edited)` carries the old index over, and `__post_init__` rebuilds it only when the count differs. No caller does that today (grep: only `appended` and one test construct `Tables`). Scenario: a later step that edits an object's geometry in place of appending (a burnt-out object's row, a load path) with the count unchanged leaves the broad phase judging old boxes, and overlap answers go wrong with no error. Fix (unverified): `field(init=False, ...)` and always derive in `__post_init__`, with `appended` passing the grown index through a private constructor; or document the invariant where `Tables` is defined.

## Not findings

- **`overlap_index.py`'s layer and owner are right.** It sits beside `overlap.py` in the sealed core, imports only it and numpy, takes the tolerance as a parameter, is in both import contracts, and its docstring states the soundness argument (shrunk solid inside shrunk box) that keeps the exact test's answer. Its `ValueError` on an odd tolerance is outside any gate and caller-controlled.
- **`grid.name_object` belongs on the grid:** the grid owns the region table and `_new_region`; the method claims only `regions`, so it costs nothing per cell. Only its scan registration is missing (Ad2).
- **`OVERLAP_TOLERANCE_UM` in `fuel_geometry`:** the lowest module every user imports, so one owner without a cycle.
- **The minimum-size rule in the catalogue is the right site.** Every admitted object's sizes are held to its recipe's ranges (scene entries in `requests`, imagined ones by spec v1), so a load-time check on the ranges' lower bounds bounds every object once. The `radius_m` special case reads the diameter, as the doc line says.
- **`scripts/gate_rows_fuel.py`** follows `gate_rows_bodies.py`'s merge pattern; `gate_rows.py` doesn't grow past its table.
- **The five `TypeError`s** are programming errors (see What I checked); the reclassification is the root fix the lint asks for.
- **Lazy construction** (`itertools.chain`) and Topology's order refusal together hold O216 at the owner, not at the call site.
- **B94 and the known gap** state their numbers and what is pre-existing; the gap's `closes_at` follows the renamed tripwire.
