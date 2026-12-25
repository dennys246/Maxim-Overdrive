# Executor, round 1: 6.0b PR (2), the fuel store (c3b4b4f0)

## What I checked

- Read: the brief, both commit messages, the diff's source hunks (`fuel.py`, `fuel_geometry.py`, `fuel_rows.py`,
  `overlap.py`, `scene_fuel.py`, `world_limits.py`, `topology.py`, and the `scene.py`, `inputs.py`, `limits.py`,
  `fields.py` and `refusals.py` hunks), `tests/test_scene_fuel.py`, `tests/test_fuel_objects.py`, `tests/_fuel.py`, the
  v3 scene fixture, and `simulation.py`'s two scene builds (`from_scene`, `from_documents`).
- I ran 9 modules (`test_scene_fuel`, `test_fuel_objects`, `test_overlap`, `test_scene_v1`, `test_inputs`,
  `test_fuel_catalogue`, `test_formats`, `test_refusals`, `test_extremes`): 4318 passed, 2 xfailed. Then `test_replay`,
  `test_validation`, `test_fields`, `test_ownership`, `test_laws` and `test_determinism`: 728 passed and 2 failed. Both
  failures are `test_validation` tests that need `git ls-files`, so I can't verify them in this export. ruff is clean on
  src, tests and scripts.
- I ran 41 mutations, each restored afterwards; `diff -r` against `<scratchpad>/review_store/tree` is clean for both
  src and tests:
  - fuel.py (9): the overlap call, `judge` itself, the +1 on the object count, the counter bound, the padded formula,
    the widest part, the stale-rows check, the version bump, and `>` against `>=`;
  - topology (2): admit and name swapped, and `solid=False`;
  - scene and scene_fuel (12): insert order (two ways), unnamed solids, the cylinder's x and y, both extent bounds, the
    name set, both range bounds, the ambient check at build and in `inputs.build`, and kelvin;
  - overlap (7), fuel_geometry (3) and fuel_rows (3);
  - the carve tripwire's helper (5): the growth, the air test, the named-solid test, the walk, and the `scene.yaml`
    match.
- Probes:
  - a v3 scene with fuel through `inputs.build` and then `Scene.build` as `Simulation` calls it;
  - each strict xfail body without its marker, to read the refusal code it raises;
  - the tripwire on a planted carve of an unnamed wall;
  - 4,000 random fuel entries through read and build. Every one ended in a coded `Refused` (out_of_range 3103,
    bad_axis 724, outside_extent 173), with no other exception.

Mutations the tests caught (every one I list here went red):
- dropping `_refuse_overlap` (3 red), `judge` (4), the object +1, the counter bound, the padded ×2, or the stale-rows
  check;
- the version bump; `>=` against `>`;
- name before admit (red: `test_a_refused_insert_names_no_region_and_takes_no_id`); `solid=False`;
- reversed entry order;
- dropping unnamed solids, either extent bound by 1 µm, `taken.add`, the upper range bound, or an exclusive lower
  bound;
- the ambient check at build (1) and in `inputs.build` (1); Celsius node temperatures;
- in overlap: dropping either end gap, `lhs < 0` only, `<=` in box against cylinder, and `<=` between parallel rods;
- the face-normal cyclic sign, the rod radius ×2, the whole-µm check, and the slab width and face offsets.

These confirm the commit message's listed proofs for `test_scene_fuel.py`. The exceptions are below.

## Findings

**E1, SHOULD-FIX: `simcore/core/simulation.py::Simulation.from_documents` (and `from_scene`), with `simcore/core/scene.py::Scene._fuel_requests`.**
- On the path that ships, a v3 scene with any fuel entry is accepted and then crashes.
  - `inputs.build` reads the scene, judges its ambient against the cap and names it in the identity.
  - Then `Simulation` calls `inputs.scene.build(inputs.materials, dx_m=dx_m)` without a catalogue or a draft, so the
    build raises `TypeError: a scene with fuel entries is built with the fuel catalogue and the fuel store's draft`.
  - I reproduced it with the alley documents, the fire fixture's chemistry and recipes, and one stick: `inputs.build`
    accepted it, and the build raised `TypeError`.
- No test covers `Simulation` with fuel, and no `TEMPORARY` marker, strict red gate or roadmap file entry records it.
- So once this merges, an authored fuel entry brings a host down with an uncoded programming error instead of a coded
  refusal. The commit is honest that the store "is not yet owned by Simulation", but the tree doesn't track the state.
- Fix (unverified), either of:
  - a strict red gate (`xfail(strict=True, raises=TypeError)`) on `Simulation.from_documents` with a fuel scene, whose
    reason names the store-ownership commit that waits on O275;
  - or refuse non-empty `fuel` with a coded refusal in `inputs.build` and `from_scene` under a
    `TEMPORARY(phase1/6.0b)` marker, listed in the roadmap.

**E2, SHOULD-FIX: `tests/test_fuel_objects.py::test_the_padded_count_takes_the_widest_part_in_the_world`.**
- The test can't fail when the mechanism it names is deleted. Mutating `simcore/core/fuel.py::judge` from
  `widest = max(tables.widest_part, rows.widest_part)` to `widest = rows.widest_part` leaves the whole fuel suite green.
- The test sets the limit to exactly the padded count, inserts a thick rod then a thin one, and checks that admission
  succeeds. An undercount admits it too.
- Failure scenario: a world whose widest part comes from an earlier thick object admits thin objects past
  `max_padded_nodes`, so the solid's padded layout outgrows its B5 budget.
- Fix (verified): set `max_padded_nodes = exact - 1` and assert that the thin rod's `admit` is refused
  `world_limit_nodes`. I ran it: unmutated it is refused `world_limit_nodes`, and with the mutation it is admitted.

**E3, SHOULD-FIX: `tests/test_scene_fuel.py::_carves_holding_fuel`, and the commit's guard-proof claim.**
- The claim: "breaking the overlap, the growth, the air test, the named-solid test or the walk each turned it red".
- Two of those deletions survive. With `a.material == "air" and` dropped, both tripwire tests stay green. With
  `solid.name and` dropped, both stay green too. Neither planted scene has a later solid primitive overlapping a named
  solid, or an unnamed wall.
- The named-only scope also misses a real case. `test_an_unnamed_solid_primitive_takes_space_too` says unnamed solids
  take space. Yet the planted "near" stick, 0.5 mm into a doorway carved in an unnamed wall, gives `[]`; the same scene
  with the wall named gives one hit. I verified both.
- Failure scenario: content commits a scene whose fuel sits within the 1 mm band at a door carved in an unnamed wall.
  The tripwire stays silent, and the gap's question 2 goes unflagged.
- Fix (unverified):
  - drop the `solid.name` restriction;
  - plant an unnamed-wall carve, and a scene where a later solid (not air) overlaps a solid next to fuel, which must
    not hit;
  - correct the commit message's proof list.

**E4, NIT: `simcore/core/scene.py::Scene.build`, construction order.**
- fire_solid §1.4 and the commit say that entries insert after every paint. Swapping to `(*inserts, *paints)` leaves
  every test green.
- What the order decides today is region ids: fuel regions get ids before the primitives'.
- Fix (unverified): in `test_each_entry_becomes_a_region_with_no_cell_and_an_object_in_entry_order`, assert that every
  fuel region's id is greater than every primitive's.

**E5, NIT: `simcore/core/scene.py::Cylinder.solid`.**
- Swapping its centre's x and y survives. The post in `test_a_rod_through_an_upright_cylinder_is_refused_and_one_beside_it_is_not`
  sits at (0.6, 0.5), and the rod crosses at y = 0.5, so the swapped post at (0.5, 0.6) still meets it. The "beside"
  and "touching" rods land clear either way.
- Fix (unverified): add one case that is admitted only with the correct x/y order.

**E6, NIT: `simcore/core/overlap.py::_shrunk` (the cylinder's `radius > 0`) and `::_crossed` (`a2 <= 0`).**
- Deleting the radius test survives, and so does `<=` → `<`. Both are boundary branches that a conditional expression
  hides from branch coverage.
- With radius ≤ 0 after shrinking, `_parallel` and `_box_cylinder` would report overlap for a solid thinner than the
  tolerance. With `a2 == 0`, `_within_sum` reports a shared point of an empty set.
- I found no reachable input today: the catalogue's radii are ≥ 2 mm.
- Fix (unverified): a cylinder of radius ≤ 0.5 mm in `test_a_solid_thinner_than_the_tolerance_overlaps_nothing`, and
  a crossed pair at exactly `ga == ra`.

**E7, NIT: `simcore/core/fuel_rows.py::initial_density`.**
- The variant-default half of `loadings` is untested: replacing it with `dict(recipe.loadings)` survives. The board
  fixture writes `wax_like: 50.0`, which equals its variant's default, and the catalogue forces the two to agree.
- No fixture has a variant whose loading isn't written.
- Fix (unverified): such a recipe in a test.

**E8, NIT: `simcore/core/scene.py::Scene._fuel_requests`, against the commit message.**
- The commit says a warm scene is refused "on every catalogue-backed scene build". In fact `_fuel_requests` returns
  `[]` before `scene_fuel.requests` (the caller of `check_ambient`) when the scene has no fuel.
- So `Scene.build(..., catalogue=...)` of a fuel-free scene above the cap builds.
- The shipped path is still covered, because `inputs.build` checks it fuel or none. Either reword the claim, or call
  `check_ambient` whenever a catalogue is passed.

## Not findings

- **The strict red gates fail for their named reasons.**
  - With its marker removed, the doorway test raises `space_taken` ("overlaps a solid primitive by more than 1 mm"),
    and the leaning test raises `bad_axis` at read.
  - `raises=Refused` is the narrowest type available; the code can't be pinned through `raises=`.
  - Dropping the scene overlap check flips the doorway gate to XPASS (red, being strict).
- **The tripwire's other proofs hold.** Growth 0 turns the planted test red; an empty walk turns both red; dropping the
  `scene.yaml` match turns the committed-scene test red. Fuel deeper than 1 mm into a carve is already refused at read,
  so the scan errors on such a scene too.
- **`FuelDraft` and `FuelStore` behave as described.**
  - A refused insert names no region and takes no id; the name-before-admit swap went red.
  - An uncommitted draft changes nothing.
  - Stale rows are refused.
  - The version only moves on a real change.
- **The overlap arithmetic is correct**, and the brute-force Hypothesis tests guard it. I checked the algebra:
  - `_crossed` picks the point's coordinate along each axis independently;
  - `_within_sum`'s squared form is exact for positive `a2` and `b2`;
  - the rectangle distance in `_box_cylinder` is correct against the open sets.
- **Topology refuses a fuel insert without a draft** (`TypeError`, tested). On the shipped path, no law requests
  `insert_fuel`.
- **Read and build never crash on bad numbers**: the 4,000 random entries above all ended in coded refusals.
