# Trust boundary, round 1: 6.0b PR (2), the fuel store (c3b4b4f0)

## What I checked

Read: `CLAUDE.md`, `docs/code_review.md` (Trust boundary row), `fire_solid.md` §1.3–§1.4, the 6.0b plan and O265's
PR split, the diff for `scene_fuel.py`, `scene.py`, `fuel.py`, `fuel_rows.py`, `fuel_geometry.py`, `overlap.py`,
`topology.py`, `world_limits.py`, `inputs.py`, `refusals.py`, `scripts/gate_rows.py`, and the matching callers
(`simulation.py::from_scene`, `from_documents`, `restore`; `regions.new_row`; `fuel_catalogue`'s per-object limits).

Ran, in my copy (`<scratchpad>/review_store/trust`, `<venv>` python):
- **Hostile YAML through `read_yaml` + `Scene.from_dict`:** a repeated key inside a fuel entry (`duplicate_key`), a v2
  scene (`bad_version`, with the v3 message), a v3 scene without `fuel:` (`missing_field`), a rod carrying `width_m`
  (`unknown_field`), `axis: x` and `axis: [yes, 0, 0]` (`not_finite`). All refused with a code, nothing crashed.
- **Three Hypothesis sweeps, 30,000 examples each, derandomized.** The first two were shallow: most examples died on
  `unknown_kind`, `bad_shape` or `out_of_range`. The third uses whole-micrometre geometry and reaches every gate:
  `bad_axis` 16,161, `outside_extent` 6,389, `out_of_range` 6,362, `space_taken` at read 327, at build
  `unknown_recipe` 221, `kind_not_admitted` 198, `out_of_range` 177, `space_taken` 143 (fuel against fuel), and 22
  built. Its inputs were 1–4 entries with NaN, ±inf, ±2 floats, ints, bools, 1e-300/zero/-0.0/tilted axes, origins
  off the µm, and primitives of none, a floor, or a floor plus a cylinder. **No exception other than `Refused` came
  from the read or the build, and every scene that built put one object per entry in the draft.**
- **The shipped path:** `Simulation.from_documents` on the alley's documents with one fuel entry (finding T1).
- **Cost of the pairwise checks at the format's and the limits' caps** (finding T2), with a cProfile of the build.
- **Branch coverage of the new modules** under `test_scene_fuel`, `test_fuel_objects`, `test_overlap`,
  `test_formats`, `test_inputs`, `test_extremes`, `test_scene_v1` and `test_validation`: `scene_fuel.py`,
  `fuel_geometry.py`, `fuel_rows.py`, `fuel.py`, `overlap.py` and `world_limits.py` are at 100%. 4,550 passed, plus
  2 failures from `git ls-files`, which can't run in a non-repo export: unverifiable, not findings.
- **Mutations, each restored, `diff -r src` clean afterwards.** These turned the suites red:
  - dropping `taken.add` (1 red);
  - making the ambient cap unreachable (3);
  - allowing an extent lower bound 1 mm short (1);
  - dropping the upper range bound (2);
  - making `_refuse_overlap` never refuse (3);
  - in `topology._insert_fuel`, naming the region before `admit` (1: a refused insert would then leave a named
    region).
  - The guards are real.
- **A fix proposal for T3,** run against `test_scene_fuel` and `test_fuel_objects`: 86 passed, 2 xfailed.

## Findings

**T1, SHOULD-FIX. A scene file with fuel passes `inputs.build`, and then the shipped build crashes with `TypeError`.**
Where: `src/simcore/core/simulation.py::Simulation.from_documents`, `::Simulation.from_scene`,
`src/simcore/core/scene.py::Scene._fuel_requests` and `src/simcore/core/inputs.py::build`.

Failure scenario, which I ran: the alley's documents with the fire fixture's chemistry and recipes, plus one entry,
`{kind: rod, recipe: stick_like, region: kindling, origin_m: [1, 1, 0.5], axis: [1,0,0], length_m: 0.3,
radius_m: 0.01}`.
- `inputs.build` accepts it and gives it an identity (`sha256/c14n-1:70e41f…`).
- `Simulation.from_documents(...)` then raises `TypeError: a scene with fuel entries is built with the fuel catalogue
  and the fuel store's draft`.
- The same happens with `recipe: nope`: `inputs.build` names a scene whose fuel the catalogue refuses.

This breaks two things:
- **The boundary rule.** Malformed input gets a coded refusal, never a crash. A `TypeError` is neither a `Refused`
  nor a `ValueError`. The callers that build a world catch `Refused` (`server.py`, `intent_log.py`), so this escapes
  as a crash.
- **`inputs.py`'s own contract**, that "the header never names content its own types would refuse". The catalogue
  rules (`unknown_recipe`, `kind_not_admitted`, sizes out of range) are judged only inside `Scene.build`.

The commit says Simulation's ownership of the store waits for O275. That may be why the shipped path is unwired, but
the tree at c3b4b4f0 has no marker, no red gate and no test for this state. No test builds a fuel scene through
`from_documents`. `test_a_scene_with_fuel_needs_the_catalogue_and_the_draft…` pins the `TypeError` at `Scene.build`
as intended.

Fix (unverified), in two parts:
- In `inputs.build`, judge the entries against the catalogue: call `scene_fuel.requests(built.fuel, catalogue,
  ambient_c=built.ambient_c)` and discard the result, or split out its checks. Then the identity never names a fuel
  scene the catalogue refuses.
- Until the O275 commit wires the store into `Simulation`, have `from_documents` and `from_scene` refuse a scene with
  fuel with a `Refused` code. Or land the O275 commit in this PR, as O265 (2) says ("fuel objects from the scene,
  digested and replayed"). Either way, add a test on `from_documents` with a fuel entry.

**T2, SHOULD-FIX. The fuel checks are quadratic in pure Python: a scene at the format's or the world's caps takes
over a minute to read or build.**
Where: `src/simcore/core/scene_fuel.py::check_entries` and `src/simcore/core/fuel.py::FuelDraft._refuse_overlap`.

Measured, single runs:
- **At read.** `Scene.from_dict` with 4,096 fuel entries (`MAX_FUEL_ENTRIES`) against 4,096 solid boxes
  (`MAX_PRIMITIVES`), none overlapping, took **64.4 s**. 1,000 × 1,000 took 2.6 s. For comparison, the existing
  pairwise primitive check (`_check_no_solid_overlaps`) took 6.7 s over 4,096 primitives. `inputs.build` runs this
  read on every `from_documents`, and `restore` runs it with documents.
- **At build.** 2,000 rods (the shipped `max_objects`) took **84.5 s**. 2,001 rods were refused
  `world_limit_objects` only after **67.7 s**. The object count is judged one insert at a time, after every earlier
  insert's O(n) overlap scan, although the number of entries is known before the window opens. 500 rods took 5.2 s.
- **The profile** (600 rods, 7.65 s): `_refuse_overlap` is 7.0 s. It decodes every stored object again on each
  insert: 180,300 calls to `placement_of`, about 1.08M to `coordinate_um`, and 180,900 to `box_um`. The overlap
  arithmetic itself is cheap.
- **Copying, not measured.** `fuel.appended` concatenates every table on each insert, so the copying is also O(n²).
  At the limits this could be a large total: an estimate, not a measurement.

These caps are this PR's own (`MAX_FUEL_ENTRIES`, `max_objects`). A hostile or merely large repo scene stalls the
host for minutes rather than being refused quickly. Imagine (PR (4)) inherits `_refuse_overlap`'s O(n) per insert:
about 40 ms per imagine at 2,000 objects, from the 40 µs per pair above.

Fix (unverified):
- Keep each stored object's `Solid` (or its µm box) in the draft instead of decoding it again.
- Prefilter by integer box before the exact test.
- In `Scene.build`, refuse `len(self.fuel) > limits.max_objects` before the window opens.

The Performance lens may want the numbers too.

**T3, SHOULD-FIX. O179 R1's ambient cap is not judged on a catalogue-backed build of a fuel-free scene, though the
commit message says it is.**
Where: `src/simcore/core/scene.py::Scene._fuel_requests`.

`check_ambient` runs only inside `scene_fuel.requests`, which `_fuel_requests` calls only when `self.fuel` is
non-empty. Failure scenario, which I ran: a v3 scene with `fuel: []` and `ambient_c` 50 °C above the fixture
chemistry's cap, built with `catalogue=CATALOGUE, fuel=draft`, builds without a refusal.

The commit message claims "refused … on every catalogue-backed scene build". `inputs.build` does refuse this scene,
so `from_documents` holds the rule. The scene-only path (`from_scene`, once it passes the catalogue) does not, and
PR (4)'s imagine can then add fuel to that warm world: the exact hazard O179 R1 names.

Fix (verified: `test_scene_fuel` and `test_fuel_objects`, 86 passed, 2 xfailed): in `_fuel_requests`, call
`check_ambient(self.ambient_c, catalogue.chemistry)` when `catalogue is not None`, before the early return for an
empty list. Add a test that a fuel-free scene above the cap, built with a catalogue, is refused.

**T4, SHOULD-FIX. The new file-input validators have no gate-registry row.**
Where: `scripts/gate_rows.py::GATES`.

Missing rows:
- `scene_fuel.py::FuelEntry.from_document`, `::check_entries`, `::requests` and `::check_ambient`;
- `fuel_geometry.py::axis_of`, `::Placement` and `::coordinate_um`;
- `fuel.py::judge` and `fuel.py::FuelDraft.admit`.

Every one of them sits on scene YAML's path to the store. Their siblings have rows: `scene.py::Spawn`,
`Spawn.from_document`, `SceneItem`, `SceneItem.from_document`, `Box`, `Cylinder`, and the stage-2 analogue
`imagination.py::requests`.

`lint_gates` stays green only because none of these modules is in `GATE_MODULES`. So the 100% branch floor that
gate modules carry does not hold them either. They are at 100% today by the author's tests, not by a check: a rule
kept by luck. CLAUDE.md asks every trust boundary for a row.

Fix (unverified): add the rows, with `tests/test_scene_fuel.py` and `tests/test_fuel_objects.py` as their test
modules. Consider adding `scene_fuel.py` and `fuel_geometry.py` to `GATE_MODULES`.

**T5, NIT. A stale module path in a data file's comment.**
Where: `data/world/limits.yaml`, the comment on `version:`.

It still says the format is `simcore.core.limits.WORLD_LIMITS`, which this PR moved to `simcore.core.world_limits`.
A reader following it lands on a module that no longer holds it.

## Not findings

- **No partial state on a refusal.** On a refusal mid-construction the grid is discarded, and the draft is never
  committed (`test_a_refused_entry_leaves_the_store_unchanged`). `_insert_fuel` admits before it names the region,
  and the M6 mutation proves the ordering is guarded.
  - `FuelDraft` has no "poisoned" state: a caller that committed after a raise would publish a half batch. That
    discipline is the pending `Simulation` wiring's to hold. Check it when O275 lands.
- **Judged before allocation.** `admit` builds one object's rows before `judge`. Allocation per object is bounded by
  `fuel_catalogue`'s per-recipe check against `max_segments` and `max_padded_nodes`, so it can't blow up memory.
- **Numeric extremes.** NaN, inf, bools, sizes or coordinates off the micrometre, giant coordinates, zero and tilted
  axes all refuse with a code (`not_finite`, `out_of_range`, `bad_axis`). Overlap arithmetic is on Python ints, so
  nothing overflows. `region_id` (u2) can't overflow, since `regions.new_row` refuses past 65,535 first.
- **Names.** Region names go through `REGION_NAME`, which reserves Maxim's aliases. Clashes under `entity_key`
  against primitives, spawns and earlier entries are refused at read. Items have no names, so there is nothing to
  clash with.
- **`world_limit_contact`** has no producer yet: it is declared for PR (6), as the class table says.
