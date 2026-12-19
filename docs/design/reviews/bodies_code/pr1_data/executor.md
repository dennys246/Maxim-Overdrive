# Executor review: step 5b PR (1), data and loaders

Diff read: `pr1.diff` (base dc460e1, branch phase1/bodies-data, frozen `tree/`). Plants run in my own copy
(`executor-copy/`, restored to `tree/` after each plant; `diff -r` confirmed), with `PYTHONDONTWRITEBYTECODE=1`.
Harness and plant lists: `executor-tools/plant.py`, `plants.json`, `plants2.json`.

**Counts: 1 BLOCKER, 4 SHOULD-FIX, 4 NIT.**

## What I ran

- `pytest tests/test_body_spec.py tests/test_needs.py tests/test_items.py tests/test_human_archetype.py
  tests/test_fields.py tests/test_formats.py tests/test_tooling_config.py`: 3363 passed, 4 failed. Three failures need a
  git checkout (`git ls-files` in an export); they are artefacts of the export. **The fourth is real** (B1 below).
- 50 deletion or boundary plants across `body/spec.py`, `items.py`, the new loader code and `scripts/human_archetype.py`,
  each run against the five test modules that cover them (plus the recipe tests for the shared `_yaml_files` budget).
  41 went red; 9 stayed green (listed under the findings).
- The commit messages' and test comments' claimed guards, re-planted:
  - "grams" added to `fields.UNITS`: `test_needs.py` red. Holds.
  - a field's unit moved out of the vocabulary (I renamed `degC` so `temperature`'s unit is not in it):
    `test_every_field_takes_its_units_from_the_one_vocabulary` red. Holds.
  - `lamp` inserted mid-list in `type_index.yaml`: `test_the_type_index_only_ever_grows_at_its_end` red. Holds. Appending
    `lamp` without the golden is also red (the second assert). Holds.
  - `import simcore.core.body.spec` appended to `simcore/core/scene.py`: lint-imports breaks `body-protected` (12 kept,
    1 broken, names `scene -> body.spec`). Holds. Also: `import simcore.core.items` in the SEM bridge breaks the membrane
    contract. Holds.
- Branch coverage of the new hunks under those tests: the new loader lines are all hit (the shared budget branch,
  loaders.py line 326, by `test_validation.py` / `test_fuel_catalogue.py`); `items.py` and `body/spec.py` report full.
- Derived numbers checked independently: DuBois at 84.6 kg / 175.5 cm is 2.00724 m² (test asserts 2.007 ± 0.001);
  1.4 m/s × 0.1 s = 140 mm; 1.4 × 0.18 s = 252 mm ≥ 250 mm radius; shoulders ±207.5 mm (415/2) at 1,439 mm; floor point
  (0.3, 0, 0) from the nearer shoulder is 1.4845 m standing (reach 0.89825, out) and 0.9149 m crouched (shoulder at
  0.839 m, reach 0.99825, in). All consistent with the constants; none looks copied from output.

## BLOCKER

**B1. `docs/generated/fields.md::Unit table` is stale: `test_fields.py::test_the_committed_artifact_is_the_registry_byte_for_byte` is red on the frozen tree.**
`fields.UNITS` (diff line ~1322) contains `"m/s": "metres a second"`, but the committed `docs/generated/fields.md`
lacks the row. `diff docs/generated/fields.md <(fields.render())` gives exactly `> | \`m/s\` | metres a second |` after
line 41. Failure scenario: the gate runs `tests/test_fields.py`, which fails; `prepush.sh` cannot print PASS for this
tree. Fix (unverified as a commit, verified as output): regenerate `docs/generated/fields.md` from `fields.render()`.

## SHOULD-FIX

**S1. `body/spec.py::_posture`: the step-below-radius bound is untested at its edge.** Plant `step_mm * 1000 <
radius_um` → `<=` stays green (3313 passed). The rule is tile §2.3's anti-tunnelling bound, "below the radius", and the
only test is at 252 mm vs a 250 mm radius. Failure scenario: a later edit to `<=` lets a step of exactly the radius
(e.g. `speed_m_s: 2.5` at T3 with a 0.25 m radius, 250 mm a tick) load, which is the case the bound exists for, and no
test notices. A case at exactly the radius (2.5 m/s, T3) would pin it.

**S2. `body/spec.py::_band`: the band's upper bound against its store is unguarded.** Plant deleting
`or band.hi > store.bounds.hi` stays green. The only band-bounds case is `[-1.0, 2.0]` (low side). Failure scenario: a
need file with `bands.low.range: [0.0, 200.0]` on a store bounded `[0, 100]` loads after the plant, and the hysteresis
band lies outside physical possibility (bodies.md §8.1). One more parametrised row (`[0.0, 101.0]`) closes it.

**S3. `body/spec.py::_store`: an initial value below the store's lower bound is unguarded.** Plant
`not bounds.lo <= value <= bounds.hi` → `not value <= bounds.hi` stays green; the test only tries 101.0 (above).
Failure scenario: `initial: [{archetype: human, value: -5.0}]` on a `[0, 100]` store loads after the plant, starting a
body's store at an impossible value. Add a `-1.0` case.

**S4. `body/spec.py::_pose`: the normal's renormalisation is untested.** Plant `normal=(normal[0]/norm, ...)` →
`normal=(normal[0], normal[1], normal[2])` stays green. The loader accepts normals within 1e-3 of unit and promises
"its unit normal" (`Pose` docstring); the only accepted-normal test uses an exactly unit (0, 0.6, 0.8). Failure
scenario: a generated archetype printed at 4 decimals (the human's `0.7071, 0, -0.7071` has norm 0.99999) is stored
un-normalised after the plant, and a later irradiance or cosine law reads a normal of length ≠ 1 with no test red. A
case at `[0.0, 0.0, 1.0005]` asserting the stored normal is exactly `(0, 0, 1)` pins it.

## NIT

**N1. `items.py::_consumable`: `per_act == capacity` is not pinned.** Plant `per_act > capacity` → `>=` stays green.
Whether one act may spend the whole charge is a rule (a single-shot consumable); a case at equality states which.

**N2. `body/spec.py::BodyInstance.from_document` and `_store`: the `sorted(...)` that makes `initial_stores` and
`Store.initial` code-point ordered is untested.** Both plants removing `sorted` stay green (mapping equality ignores
order). If anything later iterates these (a digest, the wire), the order claim has no guard; `list(...) ==` asserts
would hold it.

**N3. `body/spec.py::_posture`: the rounding mode of `step_mm` is untested.** Plant `round` → `int` stays green, since
every test speed lands on a whole millimetre at T3. Rounding vs truncation decides whether, e.g., 1.4999 m/s steps 150
or 149 mm.

**N4. `loaders.py::load_item_types` reads and parses `type_index.yaml` before `_yaml_files` lists the directory and
checks the set's budget,** contradicting `_yaml_files`' "held together to one data file's budget before any is read"
for this caller. Consequence is bounded (the index alone is held to `MAX_FILE_BYTES` by `read_yaml`), so a stray
`notes.txt` next to a malformed index reports the index's error rather than `bad_name`. Also its docstring promises
"or a ValueError", while a missing index raises `FileNotFoundError` (the module's documented convention, and
`test_items.py` pins it): the docstring is the stale part.

## Plants that stayed green and are not findings

- `scripts/human_archetype.py::skin`'s `assert` on per-region counts: deleting it changes nothing because the
  byte-for-byte test and `test_body_spec` (58 points, 17 regions) hold the output; the assert is a generator
  self-check, not a mechanism.
- `loaders.py::_yaml_files` budget (removed): green under the five 5b modules, red under the recipe tests
  (`test_fuel_catalogue.py`, `test_validation.py`), which exercise the same shared function. No item-specific budget
  test exists, but the mechanism is one function.

## Not in my lens, noted for others

`BodyInstance` has no file gate and no caller on the shipped path yet (registered in `gate_rows.py` as "meets" through
`test_body_spec.py`); the archetype, need and coupling loaders and `load_item_types` likewise have no caller outside
tests. O201's cut puts the callers in PRs 2 and 3; whether that satisfies "a fix ships with a caller" is Architecture's
call.
