# Delta 6 review, Executor lens (fuel occupancy, delta-5 fold)

Tree: export_d6 (not a git repo). `simcore.__file__` = `<scratchpad>/export_d6/src/simcore/__init__.py`.

## Verdict: no BLOCKER

Nothing met the stop rule. I found no false claim, no broken gate and no shipped defect.

## What I ran and found

**1. `fuel.py::object_shapes` and `body/held.py::_target`**
- It is equivalent by construction. The keys are the names whose `id` is in the set of `region_id`s, which is `object_only`'s set. `first.setdefault` keeps the lowest row index, which is `flatnonzero(...)[0]`, the row `object_shape` takes. The output is in sorted name order, so it is deterministic.
- I checked it against the real scenes with a script:
  - `fuelled_sim([rod(), BOARD, DOWEL])` gives `['board','dowel','rod']`.
  - `SIX_STICKS` gives `kindling_0..5`.
  - In both, `set(shapes) == object_only`, the keys are sorted, and each shape equals `object_shape(tables, id)`.
- Two rows sharing a region id:
  - On the shipped path the store cannot hold this. `topology.py:111` appends each object with the fresh id that `grid.name_object` → `new_row` returns. `FuelStore.append` itself does not check uniqueness.
  - A raw `Tables` can hold it. I pointed the board's row at the rod's region id with `dataclasses.replace`. `object_shapes` still matched `object_only`'s set and `object_shape` per name (first row wins in both).
- `data/world` ships no fuel scene, so the test fixtures above are the only scenes to check.
- `_target` has one shape per name, so delta 5's None guard is gone for real. `shapes.keys()` is what `kindle.target`'s `object_only` receives.
- The new `TEMPORARY(phase1/torch-pilot)` marker in held.py is already listed in the roadmap (`docs/roadmap.md:131`). `check_markers` passes.

**2. `tests/test_object_only.py::test_a_shape_holds_a_micrometre_point_exactly_on_its_surface`**
I checked every number by hand, and all are right:
- Rod top face (2e6, 420k, 900k): on the axis, at hi. True. One µm past the top: False.
- `along_x` (-300k, -53k, 11k): the offsets (-3k, 4k) give 9e6 + 16e6 = 25e6 = r². x is at lo. True. x = -300,001: False.
- `along_y` (0, 50k, 0): the offsets over (x, z) are (3k, -4k), which gives 25e6. True. At x = 1: 3001² + 4000² = 25,006,001 > 25e6. False.
- Slab corner: True. One µm past it: False.
- The `object_shapes` asserts in `test_a_kindle_never_targets_an_object_only_region` are right; the rod's Cylinder matches the `rod()` fixture.

Mutations, run in my own copy (`mut_d6`, restored and checked with `cmp`). Each one turns the test red at a named assert:

| Mutation | Fails at |
|---|---|
| strict span on both ends | the top-face assert |
| strict at lo only | the `along_x` rim |
| strict at hi only | the top face |
| `point_um[2]` in the span check | `along_x` |
| axis hardcoded to 2 in the off-axis list | `along_x` |
| strict box intervals | the slab corner |

With the fixes in place, `tests/test_object_only.py` passes: 20 passed (`-n 2`).

**3. Gate rows**
- `lint_gates.check_gates` over the tree's text files gives `[]`.
- Removing the `fuel.py::object_shapes` row, or the `fuel_geometry.py::holds_um` row, makes it report "is an entry point with no row". So the row is required.
- ruff check and ruff format are clean on the 6 changed files. mypy is clean on fuel.py, fuel_geometry.py and held.py. The modules are 304, 215 and 140 lines.

**4. Docs rulings (false-claim check)**
Every quote and number below matches its source:
- torch_pilot §5: "a flaming segment pilots nothing" (line 168).
- torch_pilot §7: "lights a footprint-sized patch, which then goes out".
- fire_model §3.2: unpiloted ignition is refused.
- tile §5.4: "the model's wall stays cold".
- fire_solid line 11: scopes out radiation between objects.
- fire_solid §1.1: the `contact` key is (cell, object_id, seg).
- fire_solid §1.3: "a burning wall is out of Phase 1".
- fire_solid §3.1: "permanent for Phase 1", "preheating by hot gas would be 6.2's law", and the guard.
- fire_solid §3.2: skin coupling.
- fire_model §8.3: ~40 ns; 31 ms for 10 flames at 4 points; 243 ms (800,000 × 32); 10 ms; "Flame count is the crux"; the fire budget before R2.5; ~0.7 s per 0.5 s step on the 40×8×6 m tile.
- §3.3 says its cost "is in §8.3", but §8.3 has no such row, so the gap's "has no row" is true.
- "in Phase 2" for 6.2: roadmap line 162 says rungs 6.2–6.4 moved to Phase 2.
- subcell §5.1: no cost is stated for object-to-object contact.
- Ambient gap: 4.5 kW/m² (2.3 + 2.2) is physics.md §4:281. I derived 4.9 at h = 15 and 3.98 at h_c = 10, ε = 0.9 by hand: 2340 + 2181, 2700 + 2181 and 1800 + 2181 W/m². Tile marks "surface ε, h_c … from memory".
- No "until zones land" is left outside the reviews. The new §10.2 rows agree with fire_solid §3.1.
- `lint_records.generated` is `[]` (609 records), so the known-gaps index is current.
- `tests/test_records.py`: 111 passed, 1 failed. The failure, `test_lint_records_runs_alone_on_this_repository`, comes from running in an export that is not a git repo (`git ls-files` exits 128). It is not a defect.

## NITs (for later)

- N1 `body/held.py::M_PER_MM` / `UM_PER_MM`: both constants are 1000, and `M_PER_MM` means mm per m, so its name reads backwards (the name predates this fold). Only the duplicate is new.
- N2 `docs/design/subcell_solids.md` §7.3: the folded bullet is now one line well over the file's wrap width. I know of no lint that checks this.
- N3 `fuel.py::object_shapes`: its docstring says it matches `object_only`, but no test holds the two equal beyond the one-rod scene (`set(shapes) == objects`). A three-object scene assert would be stronger. Today they are equal by construction.

## Statuses (reviewer-set, read from the code)

- **SF1 (axis and end-face coverage): fixed.** The test has x-axis, y-axis and end-face cases. All six mutations above go red.
- **NIT 1 (unreachable None guard in `_target`): fixed.** `_target` iterates `object_shapes`, whose every key has a shape, and no `None` branch remains.

## Decisions I interpreted

- "Shipped test scenes" meant the `tests/_fuel.py` fixtures, because `data/world` has no fuel entries.
- I read "can the store hold two rows per region" as: not on the shipped path (Topology names a fresh region for each object), but yes in a raw `Tables`, which I tested.
- I ran the gate and marker lints on a file map I built from a walk of the tree, leaving out the two review `.diff` files and `spikes/specgen1b`, since there is no git here.
- I read the new ambient-gap record (not on the list) only for quote and number accuracy.
