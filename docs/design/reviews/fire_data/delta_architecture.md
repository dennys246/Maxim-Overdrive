# Step 6.0a delta: Architecture lens

Delta: `git diff ad1d093 7c1345a` (the fold) in `<worktree>` (`phase1/fire-data`). Statuses are read from the tree at
7c1345a. Probes ran on an archive of 7c1345a under `<scratchpad>/review60a/delta_architecture/` (`probe.py`,
`probe2.py`) with the worktree's interpreter and `PYTHONDONTWRITEBYTECODE=1`.

## Status of round 1's Architecture findings

| Finding | Status | Read from the tree |
|---|---|---|
| A-S1 | **open** (in part) | Exact rebuilds now round-trip: `Schema(REACTION.fields) == REACTION`, `dataclasses.replace` and a rebuild of a rebuild are all equal (probe). Any other derived schema still raises a `TypeError` that blames a collision the author never wrote: reordered fields, a subset that drops a cited field, and flattening two cited sections (see D-S1). Points 2 and 3 are unchanged: the synthesized field is still an unmarked required `Nested` in `.fields`, and each dataclass still passes `provenance` by hand. Optional fields are still uncitable by construction; §5.1 now says that ("composition is cited from v1"), which settles it as a contract choice. |
| A-S2 | **fixed** | `_Tag`, `Citation` and `PROVENANCE_TAGS` are gone from `schema.py`. The record is `chemistry.PROVENANCE`, built with `converters.Choice`, so the copied rule is gone. `Field.provenance` is now the record's schema, and `schema.py` holds no fire vocabulary. `memory` is still refused (`tests/test_fuel_catalogue.py:246`). On the owner of the record, see D-N1. |
| A-S3 | **fixed** | `yields` now carries `provenance=PROVENANCE`, and §5.1 lists the cited fields instead of claiming coverage for everything. One word is loose, see D-N2. |
| A-S4 | **rejected (owner, 2026-12-07)** | The owner's reason: retiring a recipe deletes its file, which already moves the recipe-set digest that 6c's header records. The code comment cites the ruling. |
| A-S5 | **fixed** (its scenario) | `Chemistry._names_once` now compares under `entity_key`, so `data.chemistry()` refuses `MMA`/`mma` itself (probe). The rule still has two implementations, and they now disagree on the refusal code: see D-S2. |
| A-S6 | **fixed** (with a residue) | `Variant`, `Recipe.variant_specs`, `strip_length_m` and `max_nodes_per_part` are now the one read site for each mapping. Every caller in `fuel_catalogue.py` (`_within_limits`, `_corners`, `_references_resolve`, `_variants_hold`) goes through them, and the ignores fell from five scattered ones to three, one per accessor. That is a real fix for the scenario (each later step casting again). It is not yet "invariants in types": see D-N3. |
| A-S7 | **fixed** (owner allowed the edit) | §7's row now reads `core/chemistry.py`, then recipes and `FuelCatalogue` in `core/fuel_catalogue.py`, then `WorldLimits` in `core/limits.py`, which matches the code. |
| A-N1 | **fixed** in part, rest **deferred** | Fixed: the units column is `-` and the key moved into the dtype (`table keyed by ...`). Deferred: the unread `reserved` flag (the author's W-N9; trigger 6.0b's `FuelStore`). Still open, NIT: `container` is still `"fuel table"` where sim_core §6 says "keyed table". The docstring now cites "world_model §7 reserves its channels", but `loose` and `packing_fraction` are still absent from `src/` (grep), so the precedent it cites is still unbuilt. |
| A-N2 | **deferred** | Units restated beside a name's suffix. Trigger: a second format repeating it becomes a B row. I accept the trigger. |
| A-N3 | **rejected** | The helpers did not move. The module docstring now gives the reason: they are shared by both fuel modules, and `chemistry.py` is the lower of the two. I accept that for two consumers. `checked` is still a thin wrapper over `Schema.check`; revisit if a non-fuel format wants it. |
| A-N4 | **deferred** | The test's file map. Trigger: the next shipped data file. |
| A-N5 | **fixed** in part | The bounds, the one-variant-per-loading check and the new "written at its default" rule moved into `Recipe.__post_init__`. The per-file rule "a variant's loading is a loading this recipe writes" stayed in `FuelCatalogue._references_resolve` as a `dangling_reference`, so a hand-built `Recipe` can still name an unwritten loading. NIT; see D-N4. |

Counts over the 12 findings: **fixed 6** (A-S2, A-S3, A-S5, A-S6, A-S7, A-N5), **open 1** (A-S1), **deferred 3** (A-N1 remainder,
A-N2, A-N4), **rejected 2** (A-S4 owner's, A-N3).

## New findings in the fold

**Count: 0 BLOCKER, 2 SHOULD-FIX, 4 NIT.**

### D-S1 `src/simcore/core/schema.py::_with_provenance`: idempotent only for an identical field sequence; every other derivation still fails with a misleading `TypeError` (SHOULD-FIX)

`_with_provenance` recognises the earlier synthesized field only when it is equal to the field it would make now
(`authored = tuple(f for f in fields if f != made)`). `made` depends on which fields are cited and in what order, so
any derivation that changes either leaves the old field among the "authored" ones, and the check then raises.
Probe results at 7c1345a:

- `Schema(tuple(f for f in REACTION.fields if f.name != "n"))` raises `TypeError: provenance is the schema's own
  field when it cites a value`.
- `Schema(tuple(reversed(REACTION.fields)))` raises the same error.
- `Schema(S1.fields + S2.fields)` (two sections, each citing one field) raises `a schema names a field twice:
  ['provenance', 'provenance', ...]`.
- One cited section plus an uncited one works: `['x', 'z', 'provenance']`.

Failure scenario: `limits.py::_FLAT` already flattens a sectioned schema. Suppose world limits v1, or chemistry v1,
cites a field in two sections, or a migration's schema drops a cited field it retires. Module import then fails with
an error that names a collision the author never wrote. That is A-S1's original scenario, narrowed but not removed.
The new test (`test_a_schema_rebuilt_from_a_cited_schemas_fields_is_the_same_schema`) checks only the identical
rebuild, so it cannot see this.

Root cause, as in A-S1: the synthesized field is stored in `fields`, indistinguishable from authored ones. Proposed
direction (unverified): mark what the schema makes so a rebuild can drop it by kind, not by equality. Either a
marker on the made `Field`, or keep `fields` as authored and add the record in `check`/`read` and in `by_name`. Then
drop every made field and rebuild from the cited fields that remain. Either way the record appears once and derived
schemas round-trip.

A smaller point in the same function: `records = {id(f.provenance) ...}` compares records by identity. Two equal but
distinct record schemas are refused with "share one record" (probe). This is harmless today, since `PROVENANCE` is
one object, but equality would say what is meant.

### D-S2 `src/simcore/core/chemistry.py::Chemistry._names_once` vs `fuel_catalogue.py::_names_once`: two implementations of the name rule now give two codes for one collision (SHOULD-FIX)

The fold fixed A-S5's strictness gap by writing a second `entity_key` loop instead of sharing one. The two loops
differ on a same-namespace collision:

- Chemistry: components `MMA` and `mma` are refused as `name_in_two_namespaces` (probe:
  `chemistry: 'mma' is a component and 'component MMA' is one name`).
- Catalogue: the same shape in one namespace (two recipes) is `name_taken` ("two recipe names are one name").

`tests/test_fuel_catalogue.py::test_two_components_that_are_one_name_under_maxims_rule_are_refused` pins the wrong
code, so the divergence is now locked in by a test. Failure scenario: an author renames `wax_like` to `Wax_like` in
a copy. The refusal says the name lives in two namespaces when it lives in one, and a tool keying on the code (the
6c refusal-class table, a content linter at step 8) files it under a different class from the identical recipe
case. This is the "two owners drift" outcome A-S5 predicted, in a new form.

Proposed fix (unverified): one helper (say `names_once(spaces, what)` beside `duplicate_ids` in `chemistry.py`) that
maps same-space to `NAME_TAKEN` and cross-space to `NAME_IN_TWO_NAMESPACES`. Both `Chemistry` (components, species)
and `FuelCatalogue` (all four spaces) call it, and the test changes to `NAME_TAKEN`.

### D-N1 `src/simcore/core/chemistry.py::PROVENANCE`: right direction, but the domain module is not the general owner

Moving the record out of `schema.py` is correct: the generic reader no longer knows fire's vocabulary. For today's
users, `chemistry.py` is acceptable, since both citing formats are fuel formats and recipes import from it anyway.
But the record is fire_model §9.1's and tile §5.1's, not chemistry's. tile §5.1's rows belong to `core.yaml`, so when
materials v1 cites a value, `materials.py` will import "chemistry" for a provenance record. Trigger: the first
non-fuel format to cite (materials v1). At that point the record and `Citation` move to their own core module (for
example `core/provenance.py`). No change needed now.

### D-N2 `docs/design/fire_solid.md` §5.1 Provenance bullet: "densities" reads wider than the code

The bullet now names "densities, kinetics, cutoffs, heats, yields, void and bulk density" as cited. Only
`components.*.density_kg_m3` is a cited density. Recipe `loadings` and the variant bounds are also densities
(`kg/m3 of bulk`), and none of them carries a record. "Component densities" would make the sentence exactly true at
no word cost.

### D-N3 `src/simcore/core/fuel_catalogue.py::Recipe.max_nodes_per_part`, `strip_length_m`, `Variant`: the accessors ignore the tag, and `Variant` holds no invariant

`node_rule` and `segment_class` are `Tagged`, and the converted mapping keeps `kind`. The accessors read
`fds_stretch`'s and `strip`'s keys without looking at `kind`. When 6.2 adds a second kind, the `KeyError` comes from
the one accessor (better than at every call site, which is the fix A-S6 asked for), but behind a `type: ignore`.
`Variant` is a plain frozen dataclass that the recipe's check validates, so a hand-built `Variant` can hold
min > max. Trigger: 6.2's second node-rule or segment kind, which should dispatch on `kind` in the accessor (or
convert to typed rule objects at construction). No change needed now.

### D-N4 `src/simcore/core/fuel_catalogue.py::_references_resolve` (variant loading): a per-file rule left in the cross-file judge

This is A-N5's remainder. `spec.loading not in recipe.loadings` refers only to the recipe's own file, yet it is
checked in the catalogue. `_variants_hold` meanwhile skips its "written at default" check when the loading is absent
(`if v.loading in recipe.loadings`), so between them a hand-built `Recipe` with a variant on an unwritten loading
passes its own constructor. The fix is to move that check into `_variants_hold`. Keeping the refusal code
(`dangling_reference`) is fine if §5.1 lists it there. Unverified.

## Questions the brief asked

- **Is `Field.provenance: Schema | None` with `_with_provenance` sound and idempotent?** Sound for the shipped
  schemas, and idempotent for an identical rebuild and for `dataclasses.replace`. It is not idempotent for any
  reordering, subset or multi-section flatten (D-S1). The required-only and one-record restrictions hold and are
  tested.
- **Is `chemistry.py` the right owner of the provenance record?** Right for now, wrong once a non-fuel format cites
  a value (D-N1). It is clearly better than `schema.py`.
- **Are the typed accessors a real fix or a cast moved?** Both. The casts moved, but to one site per mapping, with
  every caller going through them. That fixes A-S6's failure scenario (repeated casts in 6.0b and 6.1). The tag and
  invariant residue is D-N3.
- **Is fire_solid's §5.1/§7 edit correct, and is the document no longer than main's?** §7 is correct. §5.1 is
  correct except "densities" (D-N2). Word count by `wc -w`: main 5,960, 7c1345a 5,959, round 1's head 5,944. So the
  document did not grow past main, but the fold spent 15 of the 16 words round 1 had freed.

## Checked and found true

- `schema.py` no longer imports anything fire-specific; `chemistry.py` imports `converters.Choice` downward, with no
  cycle.
- The gate registry rows moved with `Citation` (from `schema.py::Citation*` to `chemistry.py::Citation*`), and the
  new accessors, `Variant` and `bulk_tolerance` are registered.
- `Chemistry.retired` is now read through its own schema (`RETIRED.check(_filled(...))`), so `retired:` omitted and
  `{}` normalise to one value. The catalogue reads `chemistry.retired["recipes"]` without the old `int()` casts.
- The edited v0 fixtures (`tests/fixtures/formats/v0/*.yaml`) are not on `main`, so changing them before merge
  breaks no committed old fixture.
