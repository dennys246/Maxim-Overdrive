# Step 6.0a: fire's data files and loaders (`phase1/fire-data`)

The fire ladder's first rung, 6.0a (`fire_solid.md` §0, §5.1). It runs beside steps 6a and 6b and merges before step
6c records the first replay golden (O114), so the log header's list of material files is fixed before the first log
and no header migration is ever needed. It adds data and its gates only: no law, no tick code and no fuel objects
(6.0b, after step 5b). Follow [`rules.md`](rules.md).

**Your one job:** the split material data, its loaders, the catalogue that owns their cross-file references, and
their registry entries, each refusal tested.

## Scope

1. **The files and loaders of `fire_solid.md` §5.1, as its table states:** `data/materials/core.yaml` stays v0,
   unchanged, with its u8 ids stable; `chemistry.yaml` with `load_chemistry`; one recipe file per recipe with
   `load_recipes`, loaded in sorted path order with ids from the files; `data/world/limits.yaml` with
   `load_world_limits`. Each format starts at `version: 0`, declared as a `Format` beside its type (#32's
   pattern), with its schema pinned in `tests/fixtures/formats/schemas.txt`.
2. **`FuelCatalogue`,** the validating constructor over all loaded tables, all or nothing, with a gate-registry row
   and one test per refusal §5.1 lists (`dangling_reference`, `name_in_two_namespaces`, `duplicate_id`,
   `variant_bounds`, `range_exceeds_limits`, `joint_loading`). New refusal codes are appended to `refusals.py`.
3. **The registry entries** for the fuel tables, declared reserved, as `world_model` reserves `loose`.
4. **Units and provenance on `schema.Field`** (checklist "Step 3b", flexibility review row 7; tile §5.1's provenance
   rows), which the roadmap's step 3b row gives to 6.0a. `FieldSpec` already carries `units` (`fields.py`). The
   checklist says these land "with 6.0a's material table v1", but `fire_solid.md` §5.1 keeps `core.yaml` at v0,
   unchanged. Say which file carries tile §5.1's provenance rows; if that needs a version bump of `core.yaml`, stop
   and ask the owner, and correct the checklist's line to what was built.
5. **The shipped-data test** keyed by file, not directory; an unowned file stays an error.
6. **Engine test fixtures** under `tests/fixtures/fire/`, Apache-licensed. Any committed third-party data (FDS
   output, MaCFP) is listed with its source and licence before it is committed (CLAUDE.md, "Data and assets").

**Not yours:** recording these files in the log header (6c does, by logical name, version and digest); the solid,
kinetics or fitting (6.1); fuel objects (6.0b). If the first golden has been recorded before you merge, stop and tell
the owner: O114's order has broken.

**Where you overlap:** steps 6a and 6b also edit `fields.py` and `docs/generated/fields.md`. Whichever merges second
merges `main` and adapts.

**Stage 1b:** its scorer refuses moved `data` (`spikes/specgen1b/provenance.py`, `data_sha256`), so tell the stage
1b session and the owner before your first push that touches `data/` or `src/`.

## Files you may touch

`data/materials/`, `data/world/limits.yaml` (new), `src/simcore/adapters/loaders.py`, `src/simcore/core/`
(`materials.py`, `limits.py` for `WorldLimits` (`fire_solid.md` §7), a new chemistry and recipe types module,
`fields.py`, `schema.py`, `refusals.py`),
`src/maxim_overdrive/data.py`, `scripts/lint_gates.py`, `tests/`, `tests/fixtures/fire/`,
`tests/fixtures/formats/`, `docs/generated/` (regenerated), `docs/design/fire_solid.md` §0 and §5.1 (state only, in
place), `docs/plans/checklists.md` ("Step 6", and "Step 3b"'s units and provenance line, as state), `docs/roadmap.md` (the step 6 row), and
`docs/design/reviews/fire_data/`.

## Review

Executor, Architecture, Wire integrity, Trust boundary (every loader is a gate), and Physics and resolution (the
chemistry's units). One round, one delta, then stop ([`rules.md`](rules.md)).

## Reserved ids

O125 and O126, lesson number 55, B58 and B59 (O116).

## Exit test

```bash
set -e
test -f data/materials/chemistry.yaml && test -f data/world/limits.yaml
grep -qn 'def load_chemistry' src/simcore/adapters/loaders.py
grep -qn 'def load_recipes' src/simcore/adapters/loaders.py
grep -rqn 'class FuelCatalogue' src/simcore/
.venv/bin/pytest -q tests/test_formats.py tests/test_validation.py tests/test_fuel_catalogue.py
.venv/bin/python scripts/lint_standards.py >/dev/null
```

Then `prepush: PASS <sha>` and all five CI jobs read.
