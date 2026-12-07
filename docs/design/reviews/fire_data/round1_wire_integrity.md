# Step 6.0a round 1: Wire integrity lens

Diff: `origin/main...a22a9fe` (`phase1/fire-data`). Probes ran on a `git archive` copy under the review scratchpad
with the worktree's venv, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=src`. The touched test modules (`test_formats`,
`test_validation`, `test_fuel_catalogue`, `test_refusals`, `test_fields`) pass on that copy: 1602 passed.

**Count: 0 BLOCKER, 2 SHOULD-FIX, 9 NIT.**

## Contract table

| Contract | Owner | Producers (before → after) | Consumers (before → after) | What each consumer gets |
|---|---|---|---|---|
| `chemistry` format v0 | fire_solid §5.1 | none → `data/materials/chemistry.yaml` (empty), `tests/fixtures/fire/chemistry.yaml` | none → `load_chemistry`, `data.chemistry`, `FuelCatalogue`; 6c's header (future) | a `Chemistry`; its read document has a c14n-1 form, the typed value has none (N8) |
| `recipe` format v0 | fire_solid §5.1 | none → two fixtures, v0 golden | none → `load_recipes`, `FuelCatalogue`; 6c's "sorted recipe set" digest (future) | `tuple[Recipe]` in file-name order (N4) |
| `world limits` format v0 | fire_solid §5.1/§1.3 | none → `data/world/limits.yaml` | none → `load_world_limits`, `data.world_limits`, `FuelCatalogue`; 6.0b's allocation checks | `WorldLimits` |
| `schema.Field.units/provenance` | `schema.py` (checklist step 3b) | – → every `Field` | `tests/test_formats.py::_describe` (snapshot), `Schema.__post_init__` | a generated `provenance` field on any schema with a cited field |
| provenance tag vocabulary | fire_solid §5.1 (new) | – → `schema.PROVENANCE_TAGS` | every cited data file, from now on persisted and digested | `derived engineering primary secondhand` (N7) |
| `refusal.codes` | tile §3.4 (contracts.md) | 49 → 55 codes, appended | `test_refusals.py::SHIPPED`, every gate | six new codes; tile §3.4 lists none of them (N6) |
| field registry | sim_core §6, `fields.py` | 6 → 11 `FieldSpec`s (5 reserved) | `grid`, `checkpoint`, `frames`, `tick_digest`, `encoding` (all via `cell_fields()`); `physics`, `writers` (via `FIELDS`, by writer); `render()`; 6c's registry digest (future) | cell readers: unchanged; writer readers: nothing new (reserved writers are `()`); `fields.md` gains five rows |
| `Real.bad` probe | `schema.py` | `hi + 1.0` → `nextafter(hi)` | `test_formats` walk only (`scripts/records_fields.py` reuses `Whole.bad`, not `Real.bad`) | a tighter edge probe for every format |
| shipped-data test | test_validation | directory-keyed → file-keyed | the gate | an unowned file is still an error (parametrized test) |
| `data.fuel_catalogue()` | `maxim_overdrive.data` | – | `tests/test_fuel_catalogue.py` only | the shipped (empty) catalogue; no engine caller (disclosed) |

## SHOULD-FIX

### S1. `src/simcore/core/chemistry.py::CHEMISTRY` (`retired`'s default): two spellings of one file digest and compare differently

`Field("retired", Nested(_IDS), required=False, default=MappingProxyType({}))`. An omitted `retired:` reads as `{}`;
`retired: {}` reads through `Nested(_IDS)` and becomes `{components: {}, species: {}, recipes: {}}`. Same meaning,
different documents. Probe (`probe2.py`):

```
omitted  {}                                          sha256/c14n-1:ea762ff1...
empty    {components: {}, species: {}, recipes: {}}  sha256/c14n-1:0bed0652...
typed equal omitted vs empty: False
```

**Failure scenario:** the shipped `chemistry.yaml` omits `retired`. Step 6c records its digest in the first golden's
header (boundaries §6.3, which promises that a change with no effect on meaning, like a YAML comment, doesn't refuse a
replay). A later commit adds `retired: {}`, or `retired: {species: {}}`, with no retired id in it. Every replay
recorded before that commit is then refused for a content mismatch, though no value changed. The
`test_the_committed_v0_files_still_load` equality (`golden == shipped`) also goes red, because the typed `Chemistry`
values differ. No other optional `Nested` field in the diff has this problem: `kinds.rod` and `kinds.slab` default to
`None` and are nullable, so null and omitted agree.

**Fix (verified):** make the default the nested schema's own empty reading,
`default=MappingProxyType({n: MappingProxyType({}) for n in ("components", "species", "recipes")})`. On a patched copy
(`src_fix/`), all three spellings give `sha256/c14n-1:0bed0652...` and equal typed values. I did not run the suite on
the patch. `schemas.txt` will change its `retired` default line. The root may be general: any optional `Nested`
field whose default isn't the nested schema's read of `{}` has this split. A test that reads `{}` and an omitted key and
compares them would guard it.

### S2. `tests/test_validation.py::test_the_committed_v0_files_still_load` (chemistry, limits) and `tests/fixtures/formats/v0/{chemistry,limits,recipe}.yaml`: the new goldens pin little and are tied to files that are expected to change

1. **The chemistry golden is empty.** `v0/chemistry.yaml` is a byte copy of the shipped file: three empty tables, no
   `retired`, no `provenance`. It pins only the three top-level keys. Chemistry v1 (before 6.1) adds thermal
   properties, transitions and RAMPs. When a migration from v0 to v1 has to carry a populated component or reaction,
   no committed v0 file contains one, so a migration that drops or mangles `provenance`, `formula`,
   `mass_fractions`, `yields` or `retired` passes this test.
2. **`golden == shipped` is set up to break on planned v0 data changes.** The owner's ruling ships chemistry empty
   "until values are cited", and those values arrive at v0 (fire_solid §5.1: v0 is structural, v1 is the closure
   checks). The world limits are "provisional until 6.1 measures the solid". The first cited reaction, or the first
   retuned limit, turns this test red with no format change. The test's own comment says goldens "are never rewritten
   to match", so that author has to either break the rule or rewrite the test. `actions.yaml` has the same coupling,
   but its values are not scheduled to change.
3. **The recipe golden is held to `tests/fixtures/fire/recipes/b_board.yaml`,** the shared fixture for the catalogue
   tests. Editing that fixture for a new catalogue test breaks the golden test the same way. The golden also covers
   only `slab`. The rod range is added only in `test_formats._recipe_sample`.
4. **The new goldens lack the header the others carry.** `actions/core/rig/scene` say "Golden file at format version
   0 … Never edit it". The three new ones carry the data file's comments instead. The recipe golden's comment links
   `../README.md`, which from `tests/fixtures/formats/v0/` resolves to `tests/fixtures/formats/README.md`, a file that
   doesn't exist.

**Failure scenario:** 6.1's author changes `max_padded_nodes` after measuring, and the v0 golden test goes red. That
author edits `v0/limits.yaml` to match, which is the golden rewrite the rule forbids, and from then on the golden
tracks the shipped file instead of pinning v0.

**Fix (unverified):** make the chemistry golden a populated synthetic file (the fire fixture, with `retired`), held to
a fixed typed value or to its own load rather than to `data/`. Hold the limits and recipe goldens to frozen copies,
not to files that are meant to change. Give them the standard golden header.

## NIT

- **N1. `src/simcore/core/fuel_catalogue.py::_names_once`: the wrong message for a same-space collision outside
  recipes.** Two components `wax_like` and `Wax_like` (one name under `entity_key`) pass `Chemistry` (its
  `_names_once` compares exact strings) and are refused by the catalogue as `name_taken` with the message "two recipes
  are named 'Wax_like'" (probe3). The same branch fires for components and species, and for materials too if
  `MaterialTable` let a collision through. Either the message should name the namespace, or `Chemistry` should apply
  `entity_key` itself so `load_chemistry` alone refuses it. The code is defensible; the message is false.
- **N2. `chemistry.py::Chemistry._ids_once` / `retired`:** a live name listed as retired (`wax_like: 99` while
  `wax_like` is live with id 3) and two retired names on one id (`a: 7, b: 7`) are both accepted (probe3). The ledger
  that "ids once used are never reused" rests on this list, so a contradictory list goes undetected. Trigger: the
  first real retirement, or chemistry v1.
- **N3. `src/maxim_overdrive/data.py` / `loaders.py::load_recipes`: shipped path.** `data.fuel_catalogue()` is called
  only by `tests/test_fuel_catalogue.py`, and `load_recipes` has no shipped directory. The README discloses this and the
  brief scopes it this way, so it is noted, not a defect. Trigger: 6.0b's first engine caller.
- **N4. `fuel_catalogue.py::FuelCatalogue.recipes` and fire_solid §5.1 "sorted name order".** The catalogue keeps
  recipes in file-name order, and file names are in no loaded value. boundaries §6.3 asks for "one digest over the
  sorted recipe set" but doesn't say what it is sorted by. If 6c digests `catalogue.recipes` as it stands, renaming
  `a_stick.yaml` to `z_stick.yaml` changes the header digest with no content change. The §5.1 edit changed "sorted path
  order" to "sorted name order", which reads like the recipe's `name`, while the loader sorts file names. Trigger: 6c
  should sort by recipe name or id, and §5.1 should say "file name".
- **N5. `src/simcore/core/limits.py::WorldLimits` docstring cites "boundaries §8.2"** for "a replay needs the same
  values". §8.2 is content and licence. The rule that `data/world/` is world config hashed into the header is
  realtime_lanes_coop §2.2 (restated in npcs_and_sem). boundaries §6.3 names the action limits explicitly, and the world
  limits only through "each material data file (fire_solid §5.1)". §5.1's "the log header records these files" does
  cover `limits.yaml`, so 6c can find it, but only through two hops. §8.2's `data/` licence table also lists neither
  `chemistry.yaml` nor `limits.yaml`.
- **N6. `src/simcore/core/refusals.py` / tile §3.4 (`refusal.codes` owner per `contracts.md`):** the six codes are
  appended correctly and pinned in order, but the owning section's contract marker and table list none of them, while
  fire_solid §5.3 says the codes are "in tile §3.4's enum". This is pre-existing for 3b's codes (`not_finite`,
  `bad_name`, `duplicate_key`…), and tile isn't in this step's file list. `joint_loading` will also be a stage-2,
  logged code for specs (fire_solid §5.3) with a different meaning there, so tile §3.4's class for it will matter.
  Trigger: step 7's edit of tile §3.4, or the 6.0b spec refusals.
- **N7. `src/simcore/core/schema.py::PROVENANCE_TAGS`:** the comment says these are "the tags fire_solid's header
  defines, less M". The header defines V, S, M and D. `engineering` is not in it: the doc uses it only as an inline
  bracket tag. This closed vocabulary is now persisted in every cited data file and digested, but it isn't registered
  in `contracts.md`. fire_solid §5.1 lists it, which is fine as the owner, but the code comment points at the wrong
  owner.
- **N8. `src/simcore/adapters/loaders.py::load_chemistry` / `load_world_limits` / `load_recipes`: what 6c can digest.**
  `digest(load_chemistry(...))` raises `TypeError: c14n-1 has no form for a Chemistry` (probe1). The read documents do
  digest: Real fields read as float even when written `6`, Whole as int, intervals as tuples, `Amounts` key-sorted. The
  loaders throw the document away, so 6c will need either the document or a projection of the typed value. The same is
  true of `load_materials` and `load_action_limits` today, so this is a 6c item, not a 6.0a defect. Trigger: 6c.
- **N9. `src/simcore/core/fields.py::FIELDS` (fuel tables):** they are registered as `fuel_objects…fuel_pending`,
  while fire_solid §1.1 and client_objects §3.2 call them `objects…pending`. `fields.md`'s units column holds key
  descriptions (`object_id u32`). The rows say `digested yes` for tables nothing digests yet (the writers column says
  `reserved`, which is the only hint). The persisted object-id counter, which §5.4 digests, isn't reserved. Trigger:
  6.0b's `FuelStore`.

## Claims checked and found true

- Each new format is a `Format` at version 0 beside its type. `test_formats` discovers every declared `Format` and
  asserts the set equals `SAMPLES` (line 111), so all three are walked, version-refused
  (`test_every_format_refuses_a_version_it_does_not_know`) and snapshot-pinned.
- A newer version is refused for its version, not its new fields, for chemistry, world limits and recipe
  (`test_validation`, including the recipe-specific test).
- `schemas.txt` matches the declared schemas (test passes). Its reprs (`1e+40`, `mappingproxy({})`, `Element()`) are
  CPython-stable, and `Text.reserved` is sorted.
- `refusals.py`: six codes appended at the end. No rename or reorder. `test_refusals.SHIPPED` pins them.
- `load_recipes` sorts `os.listdir` by code point (independent of locale and listing order), refuses non-`.yaml` and
  non-bare names loudly (`bad_name`), refuses a non-directory (`bad_shape`) and too many entries (`over_budget`).
  `.DS_Store` would be refused, not skipped.
- `data/materials/core.yaml` is untouched (not in the diff stat). The u8 ids are stable.
- The reserved fuel tables reach no reader that allocates, publishes or digests: `grid`, `checkpoint`, `frames`,
  `tick_digest` and `encoding` all take `cell_fields()`. `physics` and `writers` read `FIELDS` by writer name, and
  the reserved writers are `()`.
- `Real.bad`'s new probe has no consumer outside the format walk.
- The shipped-data test is keyed by file, and an unowned file fails (`test_a_data_file_no_reader_owns_stays_an_error`).
- fire_solid.md did not grow: 5,960 words to 5,944.
- Recipe and component ids are u16, consistent with client_objects §3.2's `recipe_id` u16 and fire_solid §1.1.
