# Trust boundary, delta round 2: 6.0b PR (2)'s fold (c4b58c4a)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| T1 (crash half, round 1) | deferred (owner's ruling (c), 2026-12-24; trigger: the commit in which `Simulation` owns the fuel store) | `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store` is still `xfail(strict=True, raises=TypeError)`, its reason now dated 2026-12-24; it xfails in my copy. No new refusal code |
| Td1 (SHOULD-FIX): "the header never names a scene the build refuses" | fixed | `inputs.build`'s comment and the test's docstring now say "each entry against its recipe, before any grid"; overlap, extent and limits are construction's. The new claim holds: `recorder.header_of` takes a built `Simulation` and its world part is `Simulation.identity` (`log_header.world_of`), so a header can't name a scene that failed to build. The commit message corrects f35a6c7b's claim first |
| Td2 (NIT): three `meets` rows with no reachable refusal | fixed | `gate_rows_fuel.py`: `FuelDraft.append`, `FuelStore` and `node_thicknesses_m` are `no input`; `Tables.solids` has a row. `tests/test_lint_gates.py` passes. Their move back to `meets` is on `checklists.md` (the stored-table loader item; PR (4)'s range-check item) |
| Td3 (NIT): the red gate's `raises=TypeError` shared with invariant TypeErrors | fixed | The gate re-raises only a TypeError carrying its precondition's text; any other becomes an `AssertionError`, which a strict `raises=TypeError` xfail reports as a failure. The "assert the store holds the object" half is on `checklists.md` ("Simulation owns the store … also asserts the store holds the object", Wd6) |
| Ed5 (a) (Executor's; touches my lens) | fixed, from the trust side | `scene_fuel._seen_by_overlap` refuses `too_small`, `field="primitives"`, at read, with or without fuel, air exempt; 100% branch coverage of `scene_fuel` under `test_scene_fuel.py`+`test_inputs.py`; my sweep and mutations below |
| Fd1 (Performance's; touches my lens, a hostile scene) | deferred (author's, on the owner's ruling, confirmed) | B94 now gives the worst case (16,773,120 exact tests, 94.8 s) and its `lands_with` names "the first scene or `imagine` batch from outside the repository (6.0b PR (4)'s `imagine`)", as ruled. Scenes are repository-only today (`scene.py`'s version message says so) |

## What I checked

- Ran `tests/test_scene_fuel.py`, `tests/test_inputs.py`, `tests/test_lint_gates.py` in my copy (`simcore.__file__` inside it): **107 passed, 3 xfailed**; `simcore.core.scene_fuel` at **100% branch coverage**.
- **The thin-solid refusal's one raise and both `_extents_um` branches** (box, cylinder) are each covered: five shapes at 2 mm refused (box x, y, z, cylinder diameter, cylinder height), the same a micrometre over read, the 0.4 mm slat, an unnamed cylinder named by its kind, thin air read. Field and code are asserted.
- **Gate registration:** the check runs inside `scene_fuel.check_entries`, which has a `meets` row held by `tests/test_scene_fuel.py`; `Scene` (whose `__post_init__` reaches it) keeps its row in `gate_rows.py`. No new public callable, so no new row is needed.
- **Hostile sweep, 30,000 scenes through `Scene.from_dict`** (seeded `random`), 1–3 extra primitives each: boxes and cylinders with extents and radii from {0, -0.0, 1e-300, 1e-7, 4e-7, 5e-7, 6e-7, 0.0009995, 0.001, 0.0010004, 0.0010005, 0.0019995, 0.002, 0.0020004, 0.0020005, 0.002001, NaN, inf, -1, 1e300, 2000} and uniform draws, materials concrete/air/wood/unknown/empty, clashing names, with and without a rod.
  - Outcomes: `out_of_range` 15,364, `bad_name` 5,426, `not_finite` 4,534, `too_small` 3,145, `space_taken` 2, read 1,529.
  - **Every exception was a `Refused`.** **No scene that read held a non-air primitive with any µm extent ≤ 2,000** (checked on each read scene's `solid()`).
- **Rounding to micrometres:** the floor is judged on the integer solid overlap itself uses (`_um` per coordinate, a cylinder's diameter as `2 * _um(r)`), so a primitive the check passes is exactly one overlap sees inside of. A 2.0005 mm box can be 2,000 or 2,001 µm depending on where it sits; that is the same rounding overlap applies, so the two never disagree.
- **Air and other non-solids:** `data/materials/core.yaml` has one non-solid material, `air`, which is the exemption; unknown materials are judged by the same rule at read and refused `unknown_material` at build.
- **Imagined primitives:** they don't pass through `check_entries`. Not a bypass: fire_solid §1.3 judges fuel against "a scene's solid primitives as authored (O280)", and against imagined regions only by the box-footprint refusal on cell regions. B67's body says the floor holds scenes only.
- **Order:** in `Scene.__post_init__` alignment, spawns, items, then `_check_fuel`, whose first step is the thin check, before names, extent and overlap. So the Ed5 scenario (a rod through a 0.4 mm slat) is refused by the slat, `too_small`, deterministically.
- **Mutations** (restored; `diff -r` of `src`, `tests`, `scripts` against the tree is clean), on the thin-check tests (15 selected):
  - `field="primitives"` dropped: 5 failed;
  - a cylinder's extents ignored: 3 failed;
  - the check skipped for a primitive named `slat`: 4 failed.
- **Td1's new wording** traced to `recorder.header_of` and `log_header.world_of`.
- **Docs:** B67's reworded trigger and body, B94's new bullet and trigger, `checklists.md`'s four new items, fire_solid §1.3's sentence.

## New findings

**Te1, NIT. `src/simcore/core/scene_fuel.py::_seen_by_overlap` points to a backlog row that doesn't exist.**
The docstring ends "The two-cell rule at read is B95." The fold record says B95 "went back to the pool", and the two-cell rule at read is B67 (whose body now cites this check). Failure scenario: the next session that takes B95 from the pool gives it to an unrelated rule, and this trust-boundary check then points a reader at it. `lint_ids`/`lint_guards` don't scan docstrings for B-ids, which is why the gate passed. Fix: "is B67". Unverified (a text change; I didn't rerun the lint).

## Not findings

- **A primitive extent of exactly 2.0004 mm, or a cylinder of radius 1.0004 mm, is refused though its metres exceed 2 mm.** It rounds to 2,000 µm, which is what overlap sees, so the refusal is right for the reason the rule exists.
- **The thin check lives in a fuel module and refuses fuel-free scenes.** That's what Ed5 (a) asks for ("with or without fuel"); where it lives is Architecture's question.
- **`too_small` is shared with `_check_volume`** (a zero-volume primitive). Both are a primitive too small, so the code is right, and the messages tell them apart.
