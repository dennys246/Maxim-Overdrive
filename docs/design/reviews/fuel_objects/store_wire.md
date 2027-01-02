# Wire integrity, round 1: 6.0b PR (2), the fuel store (c3b4b4f0)

## What I checked

Read: BRIEF, the diff (47 files), commits.txt; fire_solid §1.1–§1.4, §5.2, §5.3, §7's owners table; plan
`6_0b_fuel_objects.md` items 5–7, "Files you may touch"; `reviews/fuel_objects/measure.md` (O265's cut, which puts
`region_ids_exhausted` and the spec codes in PR (4)); O267, O280 and both known gaps; `scene.py`, `scene_fuel.py`,
`topology.py`, `fuel.py` (draft/commit), `fuel_geometry.py` (axis, placement, µm rounding), `world_limits.py`,
`limits.py`, `inputs.py`, `simulation.py::from_scene/from_documents`, `scripts/gate_rows.py` (+ `GATE_MODULES`),
`scripts/lint_gates.py`'s rule, `pyproject.toml` import contracts, `tests/test_tooling_config.py` surfaces.

Greps, every root (`src tests scripts docs data content client`): every producer/consumer of `WorldLimits`/`world_limits`
(22 sites), `core.limits`/`limits.py` (31), `REQUEST_KINDS` (3), `InsertFuel`/`topology.apply` (6),
`WorldInputs(`/`.catalogue` (1 producer, 1 consumer, a test), `Scene.build` callers (4), scene files on disk (1 scene
fixture + 4 format goldens; no scene under `data/`, `content/` or `client/`), "scene v1/v2/version" in docs (7), every
new refusal code's producer (9) and its other mentions in docs, `TYPE_CHECKING` in topology and the diff.

Ran (`<venv>`, from my copy, resolving `simcore` inside it):
- `tests/test_scene_fuel.py test_scene_v1.py test_formats.py test_inputs.py test_refusals.py test_fuel_objects.py
  test_fields.py`: 4133 passed, 2 xfailed.
- Golden diffs parsed as JSON: `replay/v2/alley.log` changes one line (the header), only `scene` differs (v2 `ff4b0a77…`
  → v3 `f80b2f3a…`), 106 lines (header + 105 ticks) — the commit's claim holds. `formats/v2/intent_log_header.json`:
  only `scene` differs — holds.
- Probe `<scratchpad>/review_store/wire_probe/p1.py`: the alley documents with the fire fixture's chemistry and recipes
  and one valid rod entry → `inputs.build` accepts; `Simulation.from_documents` raises `TypeError` (W1).
- Mutation: dropping `2: _V2_REFUSED` from `SCENE.refused` turns 3 tests red
  (`test_the_committed_older_scenes_are_refused_by_version_not_migrated[2]`, two in `test_formats.py`). Restored;
  `diff -r src`/`tests` against the export clean.

### Contract table

| Contract | Producers before → after | Consumers before → after | What each consumer gets |
|---|---|---|---|
| Scene format v3, v0–v2 refused (`scene.py::SCENE`; owner: tile §1.3 for the scene, fire_solid §5.2 for `fuel:`) | `SCENE` v2 → v3; `alley_box.yaml` v2 → v3 with `fuel: []`; new golden `formats/v3/scene.yaml` | `Scene.from_dict` (inputs.build, tests, scripts/client_fixtures via objects); `schemas.txt`; header `scene` entry | v2 now `bad_version` with `_V2_REFUSED`'s reason; schemas.txt matches; header records v3 |
| `fuel:` field (`scene_fuel.FUEL_ENTRIES`) | none → `FuelEntry.from_document`, `check_entries` (read), `requests` (build) | `Scene.build` → `topology.apply`; on the shipped path `Simulation.from_documents`/`from_scene` | from_dict judges names, extent, solids; **shipped build raises TypeError for any entry (W1)** |
| `Scene.build(…, catalogue=, fuel=)` | new optional keywords | `Simulation.from_scene`, `from_documents`, `client_fixtures`: none pass them | fine with `fuel: []`; TypeError otherwise |
| `WorldLimits`/`WORLD_LIMITS` moved to `world_limits.py` | `limits.py` → `world_limits.py`, byte-identical body | loaders, data.py, inputs, fuel_catalogue, fuel, 6 test modules, gate_rows (2 keys), import contracts, CORE/MEMBRANE surface | all repointed; **fire_solid §7 still says `core/limits.py` (W4)** |
| Refusal codes (9 new; `refusals.py`, generated/refusals.md §1) | enum + CLASSES (stage `load`) | generated table + contract marker regenerated; producers: scene_fuel (2), fuel_geometry (1), fuel (6); `world_limit_contact` reserved for PR (6) | consistent; `region_ids_exhausted` absent, correctly (PR (4) per O265) |
| `fields.REQUEST_KINDS` + `topology.KINDS` (`insert_fuel`) | 3 → 4 kinds | `test_fields` (1:1 with KINDS), `physics` (REQUESTS unchanged: no law may request it) | a law's `insert_fuel` is refused by the orchestrator; physics calls `apply` without `fuel=` |
| `topology.InsertFuel` / `apply(…, fuel=)` | new | `Scene.build` only | admit → name_region (empty mask, solid) → append; refused object names nothing |
| `WorldInputs.catalogue` | new field, one constructor | `tests/test_inputs.py` only | no shipped reader (part of W1) |
| Ambient cap (O179 R1, `scene_fuel.check_ambient`) | new; `inputs.build` always, `Scene.build` only with fuel | `_other_ambient` edit in test_replay (+30 → −5) | `out_of_range`, field `ambient_c`; not on `from_scene` (W5) |
| Replay golden / header fixture | re-recorded in place | `test_replay` (raw-2 golden now also names `scene`), `test_intent_log` | verified above |
| gate_rows keys | `limits.py::WorldLimits*` → `world_limits.py::WorldLimits*` | `lint_gates` | renamed; **no rows for the scene's new fuel gates (W2)** |

## Findings

**W1 — SHOULD-FIX — `src/simcore/core/simulation.py::Simulation.from_documents` (with `scene.py::Scene._fuel_requests`, `inputs.py::WorldInputs.catalogue`).**
Scene v3 admits `fuel:` entries that no shipped builder can build. Scenario (run, probe p1): the alley documents with one
valid rod entry and the fire fixture's recipes. `inputs.build` accepts it, judges the ambient and records a v3 identity;
`Simulation.from_documents` (the host's path, and replay's) then calls `inputs.scene.build(materials, dx_m=…)` with no
catalogue or draft, and the build raises `TypeError: a scene with fuel entries is built with the fuel catalogue and
the fuel store's draft`. That is an uncaught programming error, not a `Refused`, on a document the format's own reader
accepted. `WorldInputs.catalogue` is built and carried but nothing on the shipped path reads it (one test does). The
commit names the deferral ("not yet owned by Simulation… waits for O275"), but nothing in the tree marks it: no
`TEMPORARY(phase1/…)` marker, no roadmap file entry, no test holding the shipped path's behaviour. Exposure is narrow
(scenes are repo-only, and no committed scene has fuel, `test_no_committed_scene_lays_fuel_in_a_carve…` walks them),
but the first author who adds an entry before the next commit gets a crash at host start, and the "a fix ships with a
caller" rule is met only by tests. Fix (unverified): until the store is owned by `Simulation`, either refuse a
non-empty `fuel:` in `inputs.build` with a `Refused` under a `TEMPORARY(phase1/fuel-objects): …` marker listed in the
roadmap, or pass `inputs.catalogue` and a draft from `from_documents` and drop the result explicitly. Add a test on
`from_documents` with one entry either way.

**W2 — SHOULD-FIX — `scripts/gate_rows.py::GATES` (missing rows for `scene_fuel.py::FuelEntry.from_document`, `::check_entries`, `::requests`, `::check_ambient`, `fuel_geometry.py::axis_of`, `::Placement`).**
Plan item 6 asks for each refusal code "at its gate with a test and a gate-registry row", and CLAUDE.md asks the same of
every trust boundary. Scene files are the strictest-gate input in boundaries' table. The scene's existing sub-gates
have rows (`Spawn`, `Spawn.from_document`, `SceneItem`, `SceneItem.from_document`, `Scene`, `Scene.from_dict`), but the
new fuel half, which produces `unknown_recipe`, `kind_not_admitted`, `bad_axis`, `name_taken`, `outside_extent`,
`space_taken` and `out_of_range` from a scene file, has none. `lint_gates` stays green only because neither `scene.py`
nor `scene_fuel.py` is in `GATE_MODULES`. Scenario: a later edit drops a branch of `check_entries`; no registry row
names `tests/test_scene_fuel.py` as its rejection-path holder, and `scene_fuel.py` isn't held at gate-module coverage.
Fix (unverified): add rows for those six callables pointing at `tests/test_scene_fuel.py` (the lint then requires the
test module to use each name), and consider listing `scene_fuel.py` in `GATE_MODULES`.

**W3 — NIT — `src/simcore/core/scene_fuel.py::OVERLAP_TOLERANCE_UM` vs `src/simcore/core/fuel.py::OVERLAP_TOLERANCE_UM`.**
fire_solid §1.3's 1 mm is defined twice (1000 in each), and scene_fuel's comment says "as the store judges fuel against
fuel". If one changes, a scene's entry is judged against solids at one tolerance and against other fuel at another, and
no test compares the two. Fix (unverified): `scene_fuel` imports the store's constant (scene_fuel already imports from
`fuel_rows`; `fuel` does not import `scene_fuel`, so there's no cycle).

**W4 — NIT — `docs/design/fire_solid.md` §7 (owners table, row "Recipe, component, reaction and limit types") and §5.2's first bullet.**
§7 still says "`WorldLimits` in `core/limits.py`"; this diff moved it to `core/world_limits.py`. §5.2, the owner section
of the `fuel:` entries this PR builds, still says "`SCENE` is v1 since step 3b part (b)"; the tree is v3. Both sections
are in the plan's touch list. (Older pointers in `bodies.md` §12 "scene v2", `tile_and_client.md`'s layer table
"scene v2" and `boundaries.md`'s threat table "scene v1" were already stale before this diff; worth a sweep, not this
PR's defect.) Fix: change the file name in §7; in §5.2 drop the version restatement or point to `scene.py::SCENE`
(no word growth either way).

**W5 — NIT — commit message c3b4b4f0, two claims.**
(a) "a scene warmer than the chemistry's T∞,max is refused, in inputs.build and on every catalogue-backed scene build":
`Scene._fuel_requests` returns before `check_ambient` when `fuel` is empty, so a fuel-free scene built with a catalogue
isn't judged, and `Simulation.from_scene` never judges the cap at all. The shipped host path is covered by
`inputs.build`, so this is wording; it should read "on every scene build with fuel entries".
(b) "With the split, the TYPE_CHECKING workaround in topology.py is gone": the base topology.py at d3c58640 has no
`TYPE_CHECKING`, and the diff removes none. The workaround existed only in uncommitted work. Drop the sentence or say so.

## Not findings

- `WorldLimits` move: the body is byte-identical (removed/added hunks compared). Every importer in src, tests and
  scripts is repointed, and so are both gate-row keys. Both import contracts list `world_limits`/the new fuel modules,
  and CORE/MEMBRANE surfaces are updated. `limits.py`'s docstring now points to the new module.
- Refusal codes: 9 added to the enum, `CLASSES`, the generated table and its contract marker, in the same order. Each
  "built" code has a producer in src. `world_limit_contact` is reserved with a named producer step. `region_ids_exhausted`
  is absent from the enum, but fire_solid §5.3 lists it without claiming it exists, and O265 puts it in PR (4). §5.3's
  rewrite now points to generated/refusals.md and no longer restates the codes (B36 improved).
  subcell_solids §11.3's rows for these codes agree.
- `REQUEST_KINDS`/`KINDS` stay one-to-one (`test_fields`). `REQUESTS` gives no law `insert_fuel`, so physics' `apply`
  without `fuel=` can't reach `_insert_fuel`'s TypeError.
- `InsertFuel` order: `admit` before `name_region` before `append`, so a limits or overlap refusal names no region and
  takes no id. `region_id` is stored `<u2`, matching §1.1's table.
- µm rounding: `scene_fuel` extent and `Box.solid`/`Cylinder.solid` use `round(m*1e6)`, the same as `scene._um` and
  `fuel_geometry.coordinate_um`. No rounding mismatch between the scene and the store.
- v0/v1 refusal reasons were updated to say "set version 3". The v2 refusal is proven by mutation (3 red).
- The goldens re-recorded in place are covered: the raw-2 golden now also names `scene` in its refusal, so the v2-scene
  refusal path stays tested by a committed log.
- Not verifiable here: the CI-image re-record itself (environment), and the 5,903-word count (counter not given).
