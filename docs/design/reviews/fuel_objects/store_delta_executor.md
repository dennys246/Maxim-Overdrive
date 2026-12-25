# Executor, delta round 1: 6.0b PR (2)'s fold (f35a6c7b)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| E1 | fixed (the crash itself is deferred by the owner's (c); trigger: the commit in which Simulation owns the store) | `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store` is `xfail(strict=True, raises=TypeError)`. I ran its body without the marker: it raises `TypeError: a scene with fuel entries is built with the fuel catalogue and the fuel store's draft` from `scene.py::Scene._fuel_requests`, through `simulation.py::from_documents` line 227. That is the crash E1 named, at the site it names, not a fixture error. The tree now tracks the state. |
| E2 | fixed | The test now sets `max_padded_nodes = exact - 1` and expects `world_limit_nodes`. Mutating `judge`'s `widest = max(...)` to `rows.widest_part` turns it red (S6 below). |
| E3 | fixed | `solid.name` is gone from the scan, and the planted scenes cover the cases I named. I ran nine tripwire mutations and all nine go red (T1–T9 below), including the two whose proofs were false at c3b4b4f0 (the air test, and named-only restored). The commit message corrects its earlier proof list first. |
| E4 | fixed | `itertools.chain(inserts, paints)` is now refused by Topology's order check (ValueError) and fails `test_each_entry_becomes_a_region_...`. The spy test asserts that every fuel region id is above every primitive's. |
| E5 | fixed | `test_a_scene_cylinder_is_judged_at_its_own_centre` goes red when I swap `Cylinder.solid`'s cx and cy (C8). |
| E6 | open | The author's reason, "the reader found no input that reaches them", is false. An authored scene cylinder of radius 0.4 mm reaches `_shrunk`'s `radius > 0` branch: the scene schema allows any radius above 0 (`scene.py` line 64). I mutated it away (`if span[0] < span[1] else None`) and ran a probe: a rod through a 0.4 mm-radius post goes from accepted to refused `space_taken`, and every test stays green. So the branch decides a scene's outcome and has no test. Fix (verified by that probe): a test that a rod through a post of radius at most 0.5 mm is admitted. |
| E7 | deferred (reason: no variant with an unwritten loading exists before the variants PR; trigger: 6.0b PR (4), the variants) | Not recorded anywhere in the tree. `docs/plans/checklists.md` has no entry. For the deferral to hold, the fold should add a line to PR (4)'s list. |
| E8 | fixed | `_fuel_requests` calls `check_ambient` whenever a catalogue is given. Narrowing it to `catalogue is not None and self.fuel` turns `test_a_scene_built_with_the_catalogue_is_built_only_under_the_cap[without fuel]` red (C5). |

Where the fold touches my lens on other lenses' findings:
- **F2/F3 (Performance):** the broad phase is correct, but no test guards that it exists (Ed1).
- **D4 (Determinism):** the origin half is guarded and the size half is not (Ed2).
- **T1's second half (Trust):** the claim is overstated (Ed4).

I set no status on those findings. They are their lenses' to set.

## What I checked

- **Read:** the brief, the commit message, the fold record, my round-1 report, and every `src/`, `tests/` and `scripts/` hunk of `c3b4b4f0..f35a6c7b`.
- **Confirmed** that `simcore.__file__` resolves inside my copy.
- **Baseline:** `test_scene_fuel`, `test_fuel_objects`, `test_overlap`, `test_inputs` and `test_fuel_catalogue` gave 267 passed and 3 xfailed. `test_lint_gates` gave 24 passed.
- **Branch coverage** over those five modules, for `simcore.core`: 100% on `overlap_index.py`, `fuel.py`, `fuel_rows.py`, `fuel_geometry.py`, `scene_fuel.py`, `inputs.py` and `fuel_catalogue.py`. The lines left uncovered in `topology.py` and `grid.py` were already there before this diff.
- **40 mutations**, each restored by the harness. `diff -r` of src, tests and scripts against `<scratchpad>/review_delta1/tree` is clean.
  - **Tripwire (9), all red:**
    - T1: the air test dropped.
    - T2: named-only restored.
    - T3: the solid test dropped.
    - T4: the bounds-overlap test dropped.
    - T5: growth 0.
    - T6: the walk over every primitive, not just later ones.
    - T7: the walk's recursion.
    - T8: half the growth.
    - T9: the ungrown carve.
  - **Broad phase in `overlap_index.py` (10):**
    - Red: B1 (the full tolerance for half), B2 (no candidates), B6 (the cylinder's centre order swapped in `bounds_of`), B9 (odd tolerance allowed), B10 (half the radius in `bounds_of`).
    - Green: B3 (every solid a candidate, which deletes the broad phase), B4 (`<=`), B5 (`| True`), B7 (`half = 0`), B8 (one side unshrunk). All five only add candidates, so they are correct and green by design, except that B3 shows the mechanism itself is unguarded (Ed1).
  - **Store in `fuel.py` (6):**
    - Red: S2 (no rebuild in `__post_init__`), S3 (`>=` in `refuse_past_objects`), S4 (count without the held objects), S6 (E2's mutation).
    - Green: S1 (`appended` without `with_solid`, so each append rebuilds the whole index; see Ed1) and S5 (the refusal names row 0's object; see Ed3).
  - **Construction (10):**
    - Red: C1 (the tuple: the spy test), C2 (inserts first), C3 (Topology's order flag never set), C4 (the count call dropped), C5 (ambient only with fuel), C6 (raw origins in the geometry column), C7 (`inputs.build`'s `requests` dropped), C8 (E5's swap), C9 (`name_object` without `_edited`).
    - Green: C6b (raw sizes in the geometry column; see Ed2).
  - **Catalogue minimum (3), all red:** K1 (`<` for `<=`), K2 (the radius for the diameter; the fixture catalogue itself is then refused at collection), K3 (the call dropped).
  - **E6 (1):** the `radius > 0` branch dropped. All tests stay green, and the probe flips.
- **Probes:**
  - The red gate's body, unmarked.
  - Two coincident fuel entries through `inputs.build`, then `Scene.build` with a draft.
  - Rods through posts of radius 0.4, 0.6, 1.0 and 1.1 mm, and a 0.4 mm slat.
- **Fix verifications** (each in a temporary test, deleted afterwards):
  - The Ed1 test goes red under B3 and under S1.
  - The Ed2 test goes red under C6b.
- **Not run:** tests that need `git ls-files` (`lint_standards`, the gate lint against the tree). I can't verify them in an export.

## New findings

**Ed1, SHOULD-FIX: `src/simcore/core/overlap_index.py::OverlapIndex.first_overlap` and `src/simcore/core/fuel.py::appended`, the broad phase that has no guard.**
- The fold's reason to exist is F2/F3: quadratic overlap checks, about 65 s for 2,000 objects. Yet deleting the broad phase leaves every test green:
  - B3 sends every solid to the exact test.
  - S1 drops `appended`'s `with_solid`. `Tables.__post_init__` then sees a length mismatch and rebuilds the whole index on every append, which is quadratic again.
- The commit's proof list covers correctness only ("the full tolerance for half, no candidates, no rebuild"). Both of those directions are caught by the exact test or the bare-tables test, but neither proves the speed-up survives.
- Failure scenario: a later refactor writes `appended` without `solids=` (natural, since `__post_init__` silently repairs it), or widens the prefilter. The suite stays green, and the 4,096-entry scene goes back to about a minute to read, with no B5 check to catch it.
- Fix (verified): spy `overlap_index.overlaps` and `fuel._solid`, insert 20 rods spaced 5 cm apart, and assert that the exact test ran 0 times and `_solid` ran 20 times. It passes as committed, goes red under B3 (line 14) and goes red under S1 (line 15).

**Ed2, NIT: `src/simcore/core/fuel_rows.py::_geometry`, the size half of D4.**
- Replacing `sizes = (whole_micrometres(s, "size") / UM_PER_M for s in p.size_m)` with `p.size_m` (C6b) leaves the suite green. `test_two_spellings_of_one_placement_store_the_same_geometry_bytes` varies only the origin.
- Failure scenario: a scene spelled `length_m: 0.30000000000000004` stores bytes that differ from `0.3`, so the coming raw-4 digest differs between two spellings of one world.
- Fix (verified): the same test with `length_m` at 0.3 and `nextafter(0.3, 1)`. It passes as committed and goes red under C6b.

**Ed3, NIT: `src/simcore/core/fuel.py::FuelDraft._refuse_overlap`, the object its refusal names.**
- `oid = ...["object_id"][hit]` mutated to `[0]` (S5) survives. No test reads the id in the message.
- The broad phase made `hit` a row position, not a loop variable, so this is new code.
- Failure scenario: a refusal names the wrong fuel object to the author, or later to an NPC's imagined-object feedback.
- Fix (unverified): insert two objects and overlap the second; assert that the message names object 2.

**Ed4, NIT: `src/simcore/core/inputs.py::build` (its comment) and the commit's "a header never names a scene the build refuses".**
- `requests` judges each entry against its recipe only. Fuel against fuel is judged at `FuelDraft.admit`, during the build, and so are the store's limits.
- Probe: the alley with two coincident sticks ("kindling", "kindling2") passes `inputs.build` and gets a full `Identity`. `Scene.build` with a draft then refuses it `space_taken` ("overlaps fuel object 1").
- Impact today is the claim only. `from_documents` refuses, coded once the store is owned, before any header is written.
- Fix (unverified): reword the comment and the T1 fold row to say which judgements stay at the build. Or, if T1 wants the claim, move the fuel-against-fuel and limit checks ahead of the identity.

**Ed5, NIT: `src/simcore/core/overlap.py` module docstring and `fire_solid` §1.3's new sentence, against authored primitives.**
- P1's fold bounds only catalogue sizes: "the fuel catalogue admits no thinner one". Authored primitives have no such bound: the schema has radius > 0 and no thin-feature check at read.
- Probe:
  - A 0.4 mm-thick concrete slat crossing a stick: accepted.
  - A post of radius 0.4 mm: accepted.
  - A post of radius 0.6 mm: refused.
- So "overlap sees containment" does not hold for primitive against fuel. This is the input that makes E6's branch live.
- Fix (unverified): one of
  - state the scope in the docstring and §1.3;
  - refuse sub-2 mm solid primitives at scene read;
  - route it to the Physics lens as P1's other half.

## Not findings

- The planted "stacked" scene really tests the air test (T1 red), and "aired" really tests the solid test (T3 red). The fold's new proofs are not decorative.
- The red gate is narrow. `raises=TypeError` is hit at `_fuel_requests`, not by a fixture or import error, and it flips the day `from_documents` passes a draft.
- Topology's order check rolls the window back: the region named before the late paint is gone. The test asserts this.
- `Tables.solids` cannot go stale through `dataclasses.replace`. No code replaces a `Tables`. `appended` and the bare constructor are the only makers, and the bare one rebuilds.
- The B4, B5, B7 and B8 survivors are by design. A prefilter that only adds candidates returns the exact test's answer.
- The new ValueErrors-to-TypeErrors conversions are each asserted by the updated tests (`match=` on each message).
