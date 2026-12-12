# Step 6.0a round 1: Architecture lens

Diff: `git diff origin/main...HEAD` in `<worktree>` (`phase1/fire-data`, head a22a9fe). Read against the brief
(`docs/plans/next_steps/6_0a_fire_data.md`), the review README's rulings and flags, fire_solid §0, §1.1, §5.1, §5.3,
§7, boundaries §2.2, sim_core §6, fire_model §9.1, tile_and_client §5.1 and CLAUDE.md. Probes were run on the
worktree's interpreter with `PYTHONDONTWRITEBYTECODE=1` from `<scratchpad>/review60a/architecture/probe.py`.

**Count: 0 BLOCKER, 7 SHOULD-FIX, 5 NIT.**

## SHOULD-FIX

### A-S1 `src/simcore/core/schema.py::Schema.__post_init__`: the synthesized `provenance` field makes `Schema` non-idempotent and hides itself among the authored fields

`__post_init__` appends a synthesized `provenance` field to `self.fields`, so what a schema holds differs from what
its author wrote. Three consequences:

1. **Rebuilding a schema from its own fields raises.** Verified: `Schema(REACTION.fields)` and
   `dataclasses.replace(REACTION, reserved={})` both raise `TypeError: provenance is the schema's own field...`,
   because the second pass finds the synthesized field and treats it as an author's collision. The codebase already
   derives schemas from other schemas' fields: `limits.py::_FLAT = Schema(tuple(f for section in SECTIONS.values()
   for f in section.fields))`. Failure scenario: chemistry v1, or a v1 of the world limits, cites a field inside a
   sectioned schema and flattens it the same way. Every import of the module then fails with a `TypeError` that
   blames a collision the author never wrote.
2. **Nothing marks the synthesized field.** Every reader that walks `.fields` sees `provenance` as an ordinary
   required `Nested` field: `materials.py:120` builds lookup arrays this way, as do `protocol/registry.py:20`,
   `schema.py:442/454` and `scripts/records.py:271`. Today none of those schemas cites a field, so nothing breaks
   yet. The first format that does will get a `provenance` column in whatever its generator makes.
3. **Each dataclass repeats the mechanism by hand.** `Component`, `Reaction` and `Recipe` each declare a
   `provenance` attribute and pass it to `checked` explicitly. The schema adds the field implicitly, but every type
   built on it has to add it explicitly. If a type forgets, it fails at runtime (`KeyError` in `Schema.check`), not
   at the type level.

The required-only restriction (verified: `Field(..., required=False, provenance=True)` raises) is part of the same
shape. It makes every optional value uncitable by construction: `formula` and `mass_fractions` today, and every
optional field of `core.yaml` if its rows ever take provenance. That is a limit of this mechanism, not of the
contract (fire_model §9.1 asks only that a threshold carry its provenance key).

Proposed direction (unverified): keep `fields` exactly as authored. Make the provenance record an explicit,
recognisable construct: a helper the author calls, or a reader-side rule keyed on `Field.provenance` that also
covers present optional fields. Rebuilding then round-trips and generators can skip the construct by type. The
author verifies.

### A-S2 `src/simcore/core/schema.py::_Tag`, `Citation`, `PROVENANCE_TAGS`: a domain vocabulary in the generic reader, with `Choice`'s rule copied to dodge an import cycle

`schema.py` owns one job: one declarative schema per format and the one reader that applies it. This step adds fire's
and the tile's provenance vocabulary to it (`PROVENANCE_TAGS`, fire_solid's header tags less M), a free-text
converter (`Citation`), and `_Tag`, whose docstring says it re-implements `converters.Choice` because "that module
imports this one". Copying a rule into a second place because of an import cycle is the band-aid shape CLAUDE.md
names: a fix repeated at a second site. The two copies already differ. `Choice.bad` probes `7`, `"nothing"` and
`[]`; `_Tag.bad` probes `"memory"` and `7` only, so a change to `Choice`'s rule (a case-fold, say) won't reach
`_Tag`.

The root cause is A-S1: the reader builds the record itself, so it has to know the record's vocabulary. Failure
scenario: the next format that wants a closed-word converter inside a synthesized structure copies `Choice` a third
time.

### A-S3 Provenance coverage is narrower than the claims made for it (`fire_solid.md` §5.1, `chemistry.py::REACTION`, `fuel_catalogue.py::RECIPE`)

fire_solid §5.1 now says the tag is closed, "so a value from memory can't enter `data/`". That holds only for fields
marked `provenance=True`. These carry none:
- `reactions.*.yields`. The char yield is a tile §5.1 row: χ = 0.25, "*from memory*". It is the one tile §5.1 row
  chemistry v0 can actually hold, and it is the row the brief's item 4 asks the step to place.
- `components.*.formula` and `mass_fractions`, which can't carry one by construction (A-S1).
- Recipe `components` fractions, `loadings`, `variants` bounds, `segment_class.length_m` and `node_rule.stretch`.

Failure scenario: once the owner cites densities and kinetics, a from-memory char yield of 0.25 enters
`data/materials/chemistry.yaml` with no tag and passes every check. That is the outcome the owner's "ships empty"
ruling was meant to prevent. Either mark the published quantities (at least `yields`), or narrow the sentence in
fire_solid §5.1 and the checklist to name the fields that are actually covered.

### A-S4 `src/simcore/core/chemistry.py::CHEMISTRY` (`retired.recipes`): the recipes' retired ids live in the chemistry file (needs the owner)

The author flagged this. My finding is that it contradicts the step's own reason for the split. The module docstring
says chemistry and recipes "change for different reasons (a reaction, a recipe)", yet retiring a recipe is an edit to
`chemistry.yaml`. Failure scenarios:
- From 6c, the log header records each material file by version and digest. Retiring a recipe changes the chemistry
  digest although no chemistry value changed, so a replay of a log recorded before the retirement can show a
  chemistry mismatch that names the wrong file.
- At step 8 the recipes come from the game's `content/`. Retiring one then needs an edit to an engine-material file
  in `data/materials/`, so recipe authors have to edit across two owners.

The design says only "retired ids listed, like 5a's retired verbs", not where. That makes the location a contract
choice, so it needs the owner's ruling rather than an author's default.

### A-S5 The name rule has two owners with two keys (`chemistry.py::Chemistry._names_once`, `fuel_catalogue.py::_names_once`), and `data.chemistry()` hands out an unjudged table

`Chemistry._names_once` checks components against species by exact string. `FuelCatalogue._names_once` checks the
same pair again, plus materials and recipes, under `entity_key` (Maxim's name rule). Since §5.1 says the catalogue is
"the one owner" of `name_in_two_namespaces`, the rule now lives in two places with two different strictnesses.

Failure scenario: a chemistry with component `MMA` and species `mma` passes `load_chemistry`, so
`maxim_overdrive.data.chemistry()` returns it, and only `data.fuel_catalogue()` refuses it. The `data` module exports
`chemistry()` publicly. A 6.0b caller that takes chemistry from there, rather than from the catalogue, works with a
table the all-or-nothing judge would refuse. Either one rule in one place, with the catalogue as the only public way
to get the fuel tables, or a stated reason why chemistry alone is a valid product.

### A-S6 `src/simcore/core/fuel_catalogue.py::Recipe`: `variants`, `segment_class` and `node_rule` are untyped mappings, so the invariants live in casts

`Recipe` holds these as `Mapping[str, object]`. Every reader casts at the use site: five `# type: ignore` in
`fuel_catalogue.py` (`float(recipe.segment_class["length_m"])`, `int(recipe.node_rule["max_nodes_per_part"])`,
`v["min_kg_m3"] <= ...`, `float(v[end])`) and two in `chemistry.py`. CLAUDE.md asks to push invariants into types
and prefer frozen dataclasses for anything persisted.

Failure scenario: 6.0b's insertion and 6.1's node builder each read `node_rule["max_nodes_per_part"]` and
`variants[...]["default_kg_m3"]` again with their own casts. When 6.2 adds a second `node_rule` kind, which
`NODE_RULE` is `Tagged` for, a cast that assumes `fds_stretch`'s keys raises a `KeyError` at a call site that mypy
was told to ignore. Typed variant and rule values, built by the recipe's validating constructor, would make that a
type error instead.

### A-S7 `docs/design/fire_solid.md` §7 (Placement): the owning document now says the wrong module

§7's placement table puts the recipe, component, reaction and limit types and `FuelCatalogue` in
`core/chemistry.py`. The code splits them into `chemistry.py` and `fuel_catalogue.py`. The split itself is sound:
the two modules have two reasons to change, each is about 295 lines, and the cut is along a responsibility rather
than at a line count. But §7 is the owner of where code lives, and the step leaves it false. The open item is
recorded only in the review README.

Failure scenario: 6.0b's author follows §7, adds recipe-facing code to `chemistry.py`, and either duplicates or
misses `fuel_catalogue.py`. Fix: ask the owner for the one-row edit to §7, which is outside this brief's files, or
carry it as a tracked item with a trigger (before 6.0b's brief) in the roadmap's step 6 row, not only in the README.

## NIT

- **A-N1 `src/simcore/core/fields.py::FIELDS` (the reserved fuel tables):**
  - The `units` column holds each table's key (`"(object_id, seg)"`), not units, so `docs/generated/fields.md`'s
    units column now means two things.
  - `container` is `"fuel table"` while `dtype` is `"keyed table"`; sim_core §6 names the container kind "a keyed
    table".
  - The `reserved` flag is read by nothing in `src/`. The real guarantee comes from `container != "cells"` (every
    reader takes `cell_fields()`; checked below), and only the test ties the two together.
  - The docstring says "as world_model §7 reserves `loose`", but `loose` is not in the registry (grep finds no
    `loose` or `packing_fraction` in `src/`), so the precedent it cites isn't built.
- **A-N2 `src/simcore/core/schema.py::Field.units`:** a free string that restates each name's unit suffix
  (`max_power_w` with `units="W"`, `density_kg_m3` with `"kg/m3"`). The two can drift, and the only reader is the
  pin in `tests/test_formats.py`.
- **A-N3 `src/simcore/core/chemistry.py::checked`, `dangling`, `duplicate_ids`, `sums_to_one`:** generic validation
  helpers that `fuel_catalogue.py` imports from the chemistry module. `checked` is a wrapper over `Schema.check` and
  belongs beside it.
- **A-N4 `tests/test_validation.py::_reader_of`:** the file-to-reader map is a second copy of the paths that
  `maxim_overdrive/data.py` names. If a file is renamed in one place, the shipped-data test reports "no reader owns
  it" rather than pointing at the stale copy. This was already true of the directory map before this step.
- **A-N5 `fuel_catalogue.py::_variants_hold`:** the variant-bounds rule is per file (min ≤ default ≤ max, one variant
  per loading) but lives in the catalogue, so a hand-built `Recipe` can hold min > max. This follows §5.1's list, so
  it is not a deviation, but it does break the module docstring's split ("`Recipe` ... holds that file's own
  rules").

## Claims checked and found true

- **Layering:** the new modules import only core modules downward. `loaders.py` (adapters) imports `chemistry` and
  `fuel_catalogue`, which the skip-layer contract allows, as it does `materials` and `limits`; geometry is reached
  only indirectly (`allow_indirect_imports = true`). `data.py` (game) imports downward. Both new modules join the
  membrane's forbidden list in `pyproject.toml`, the one file outside the brief, as the author said.
- **No reader touches the reserved tables:** every registry reader outside `fields.py` takes `cell_fields()`
  (`grid.py:111,385`, `tick_digest.py:176`, `checkpoint.py:108`, `frames.py:54,92`, `encoding.py:71`). The two that
  walk all of `FIELDS` (`physics.py:48`, `writers.py:141`) filter on writers, and the reserved tables have none.
  `writers_of("fuel_nodes")` returns `()`, which fails closed. `regions` (a `table`) is digested by hand, not through
  its flag.
- **`core.yaml` stays v0 and is untouched:** it is absent from the diff, as the owner ruled. Chemistry ships empty.
- **fire_solid did not grow:** 5,960 words on `origin/main`, 5,944 on HEAD.
- **Sizes:** both new modules are about 295 lines, under 500. The split follows file ownership, not a line count.
- **`Real.bad`'s `nextafter` probe:** it is the root fix of a generator defect (`1e40 + 1.0 == 1e40`) and applies to
  every format, not a per-format special case.
- **The `memory` tag is refused:** it is absent from `PROVENANCE_TAGS` and fails as `unknown_kind`, as the README
  says.
- **Each new format is declared beside its type**, as #32's pattern asks (`CHEMISTRY`, `RECIPE`, `WORLD_LIMITS`), and
  each is pinned in `schemas.txt`.
- **`WorldLimits` lives in `limits.py`**, as fire_solid §7 places it.
