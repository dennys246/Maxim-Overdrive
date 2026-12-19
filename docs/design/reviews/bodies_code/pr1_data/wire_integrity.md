# Wire integrity review: step 5b PR (1), "data and loaders"

Diff read: `pr1.diff` (branch `phase1/bodies-data` against base dc460e1, frozen tree in `tree/`), plus
`commit_messages.txt`. All runs were in my own copies (`wire-copy/`, `wire-plant/`) with the bodies-data venv.

**Counts: BLOCKER 1, SHOULD-FIX 6, NIT 4.**

## Contract table

| Contract (owner) | Producers, before → after | Consumers, before → after | What each consumer gets, before → after |
|---|---|---|---|
| `fields.UNITS` (vocabulary; owner `sim_core.md` §6, O176) | none → `fields.py` | none → `fields.render`/`docs/generated/fields.md`, `test_fields`, `items.CONSUMABLE`, `body.spec.PARAM` and need-file `stores`/`effectors`/`params` (`Choice(tuple(UNITS))`), `schemas.txt` (four formats print the whole word list) | `fields.md`: no unit table → a table **missing `m/s`** (B1). Four formats: no unit check → the closed list, so every later edit to UNITS changes four formats' snapshot lines (S1). `protocol.catalogue.UNITS`, `frames.QUANTITIES`, every other `Field(units=...)`: unchanged and outside it (S2) |
| `docs/generated/fields.md` (generated artifact) | `fields.render` → same, plus the unit table | `test_fields::test_the_committed_artifact_is_the_registry_byte_for_byte` | equal → **unequal: red** (B1) |
| `loaders._yaml_files` (was `_recipe_files`), `_DATA_FILE` | recipes → recipes and item types | `load_recipes`, `read_recipe_documents`, `load_item_types` | recipes: byte-identical behaviour and messages (`what="recipe"` reproduces "is not a recipe file", "its recipes hold"); `test_fuel_catalogue`, `test_inputs` pass. Items: same rules, listing cap still `MAX_RECIPES` (N3), message "is not a item type file" (N2) |
| `loaders.__all__` (gate API; `tests/_imports.py`, `test_input_allowlist.py`) | 12 names → 16 (`load_archetype`, `load_coupling_file`, `load_item_types`, `load_need_file`) | every importer of the gate | new names only; no new external import, so `ALLOWED["simcore.adapters.loaders"]` needs no row. `test_input_allowlist.py` passes. `ITEM_TYPE_INDEX_FILE` is public but not exported: only the gate uses it (checked) |
| Formats `item type` v1, `item type index` v1, `body archetype` v1, `body instance` v1 (held by others), `need file` v1, `coupling file` v1 (persisted state; owners `bodies.md` §3, §4, §5.1, §8.2) | none → `items.py`, `body/spec.py` | `test_formats` (discovery `_declared_formats` == `SAMPLES`, the walk, version refusal, `schemas.txt`), loaders, later: log header (§6.3), join (§6.2), scene v2 (tile §1.3) | walk reaches every tagged kind (`_item_type_sample` adds `douse`); snapshot matches; held-by-others list now `["intent log", "body instance"]`. Later consumers: see S3, S4 and "What later 5b needs" |
| `content/items/type_index.yaml` numbering (O176 R2) | none → content file + `type_numbers` | `ItemTypes.build`, golden `tests/fixtures/items/type_index_golden.txt`; later `held_type`, items table `item` (u16) | 1-based line numbers; `MAX_ITEM_TYPES = 65535` matches a u16 with 0 = none |
| Gate registry (`scripts/gate_rows.py`, checked by `lint_gates.check_gates`) | rows for loaders → + 4 loader rows, `items.py` and `body/spec.py` as `GATE_MODULES` with rows for every public callable | `lint_gates`, the 100% branch floor on gate modules | `check_gates` over src/scripts/tests returns `[]` (ran it). Coverage of `items.py` and `body/spec.py` under the new tests: full (skip_covered hid both) |
| Import contracts (`pyproject.toml`; owner `sem_stimuli.md` §7.3) | 12 → 13 (`body-protected`); `skip-layer` forbids `simcore.core.body`; membrane forbids `body`, `body.spec`, `items` | `lint-imports`, `test_tooling_config` surfaces | `lint-imports --no-cache`: 13 kept. Plant `import simcore.core.body.spec` in `core/heat.py`: `body-protected` BROKEN (verified). `CORE_PUBLIC_SURFACE` gains `body.spec` **and `items`**; §7.3 says it "gains only `body.spec` (5b)" (S5) |
| Checklist state markers (`docs/plans/checklists.md`, Step 5b) | → "done, PR 1" on §3.2 loader, §3.2/O194 data, §4 scars, §5.1, unit vocabulary, item numbers, §8.2 rejections, `body-protected` + surfaces | owner, later sessions | each claim checked against tests below; the unit-vocabulary marker is overstated (S1, S2) |
| Commit-message claims | 5de0d19, 0fb3121 | review | "Every unit a module carries" is false (S2); guard proofs not rerun by me except `body-protected` |

## Findings

### B1. BLOCKER: `docs/generated/fields.md::Unit table` is stale, the gate is red

`fields.UNITS` holds `"m/s": "metres a second"` (added for `body archetype.postures.speed_m_s`), but the committed
`docs/generated/fields.md` has no `m/s` row: its table jumps from `m2` to `mm`. Ran
`pytest tests/test_fields.py` in my copy: `test_the_committed_artifact_is_the_registry_byte_for_byte` FAILS ("At
index 2530 diff: b'm' != b'/'"). Every other test in the eight modules I ran passed (3,410). `prepush.sh` can't
print PASS on this tree. Fix: regenerate with the command in the test's comment (unverified that nothing else moves,
but `render()` is the only producer).

### S1. SHOULD-FIX: `fields.py::UNITS` lacks `celsius`, and growing it is a change to four formats

The checklist line this PR marks done says UNITS "holds every unit 5b carries (the registry's, `celsius`, `mm`,
`mrad`, CIELAB hundredths, `index`, `flag`, each consumable's)". `celsius` is absent; the registry spells it `degC`.
`sem_stimuli.md` §2.2's v1 rows, "frozen now", are `tissue_temperature, celsius` and `core_temperature, celsius`, and
O176 R1 names `celsius` as the delivered example. The marker defers only "stimulus rows" to `phase1/agents`, but the
vocabulary they draw from is this PR's.

Why it matters now: UNITS is embedded as `Choice(tuple(UNITS))` in `item type.consumable.unit`, `body
archetype.params.unit`, `need file.{stores,effectors,params}.unit` and `coupling file.params.unit`, and
`schemas.txt` prints the full word list on each of those six lines. `test_formats.py`'s comment says a change to that
file is "made with the version bump and the refusal test it needs". So adding `celsius` in `phase1/agents` (or
reordering UNITS, or adding any unit) is, by the repository's own rule, a second change to four formats, and since
the log header (boundaries §6.3) will carry these formats' versions and digests, a version bump that refuses older
logs. Scenario: `phase1/agents` adds `"celsius"`; `test_every_formats_schema_is_the_one_committed` goes red on six
lines across four formats, and the author must either bump four versions with nothing changed in them or regenerate
the snapshot against its stated rule. Decide in this PR: put `celsius` (and anything else 5b's rows need) in now, or
state that adding a word to a shared closed vocabulary is not a format change and say so where the snapshot rule is
written.

### S2. SHOULD-FIX: three other unit lists stay live, so "every unit a module carries" is false

O176 R1: "Not one list per layer." After this PR:
- `src/simcore/protocol/catalogue.py::UNITS = ("id", "celsius", "m", "ratio")`, a closed list, held by
  `tests/test_wire.py` (`{c.unit for c in V0} <= set(UNITS)`), printed in `docs/generated/protocol.md`, mirrored in
  `client/addons/engine/net/wire_catalogue.gd`. Two of its four words (`celsius`, `ratio`) and `id` are not in
  `fields.UNITS`, and it spells degC `celsius` where the registry says `degC`.
- `src/simcore/core/frames.py::QUANTITIES` carries `ratio`, `celsius`, `bool` (UNITS has `flag`).
- `schema.Field(units=...)` across the formats: `schemas.txt` holds `C`, `1/m`, `1/s`, `J/kg`, `J/mol`, `W/(m K)`,
  `kg/kg`, `kg/m3`, `id`, `atoms`, `characters`, `nodes`, `objects`, `primitives`, `segments`, none in UNITS. The new
  formats happen to use only listed units (`m`, `m/s`, `m2`, `s`, `W`, `kg`, `cielab_hundredths`), by luck: no test
  holds a Field's `units` to UNITS, which is how `m/s` reached the formats without reaching `fields.md` (B1).

Commit 5de0d19 says "Every unit a module carries, by name"; the checklist marks the vocabulary done but for stimulus
rows. Either fold the catalogue, frame quantities and Field units into UNITS with a test, or narrow the claim and
the marker to what is held (fields, item consumables, need and coupling files, archetype params) and enter the rest
as a backlog row. Two closed lists for one contract is the one-owner rule's failure case: a future `kelvin`
channel edits one and not the other.

### S3. SHOULD-FIX: `body/spec.py::Archetype.postures` order is load-bearing but invisible to the c14n-1 digest

`Archetype.postures` is "in authored order: the actor table's 1-based `posture`" (bodies.md §3.2), and
`_first_posture_reaches_below_its_shoulders` gives the first entry a meaning of its own. The format reads `postures`
as `MapOf`, and `digest.canonical` sorts mapping keys. Ran: `ARCHETYPE.read` of `content/bodies/human.yaml` and of
the same document with `stand` and `crouch` swapped give **equal digests**. With two postures the first-posture rule
happens to refuse the swap; with a third (bodies.md §3.2's `fallen`), swapping the second and third loads, digests
the same, and renumbers the actor table's `posture` column. When PR 2 adds the archetype digests to the log header
(boundaries §6.3, "SHA-256 over a canonical serialisation of the loaded, typed value (sorted keys…)"), a replay
against a reordered archetype passes the content check and replays wrong posture numbers. Fixing it later means
either a format change (`postures` as a list) or a digest special case; this is the cheapest moment to decide.

### S4. SHOULD-FIX: `body/spec.py::BODY_INSTANCE` reads its own `version`; boundaries §6.2 says the header's

boundaries.md §6.2: a `join` carries "the body instance inline (read through its `Format`, at the header's version,
§6.3)", and §6.3 lists "the body instance" among the header's versions. `Format.read` takes the version only from the
document's own `version` key (`schema.py::read_version`), and the fixture `tests/fixtures/bodies/instance.yaml`
carries `version: 1`. So each inline instance must repeat a version the header also states, and nothing says which
wins: a header saying body instance v2 with a join whose instance says `version: 1` is read as v1 (or migrated) with
no check against the header. The renamed test's docstring
(`test_formats.py::test_only_the_intent_log_and_what_it_carries_are_held_by_others_and_only_the_log_migrates`)
claims "read at the header's version", which the format doesn't do. Settle before PR 2 writes join lines, since a
join's shape is then golden-fixtured (one version source, or a stated check that they agree).

### S5. SHOULD-FIX: `tests/test_tooling_config.py::CORE_PUBLIC_SURFACE` adds `simcore.core.items`, which the owner section excludes

`sem_stimuli.md` §7.3's "adapters' reach" row (the contract's owner): `CORE_PUBLIC_SURFACE` "gains only `body.spec`
(5b), `stimuli.wire` and `stimuli.schema`". The code also adds `simcore.core.items` (needed, since `loaders` imports
it). The checklist marker cites A3-S2/S6 as done. Code and owner now disagree; the next reader of §7.3 classifies
`items` wrongly. Update the owner row (one word) or record why `items` is outside that list.

### S6. SHOULD-FIX: `tests/test_validation.py::_reader_of` doesn't reach `content/`, so a second archetype loads in no test

`test_every_shipped_data_file_is_at_its_formats_current_version` walks `git ls-files data` only. The new formats'
files live in `content/bodies/` and `content/items/`. Items are covered by directory (`test_items` loads all of
`content/items/`), but `content/bodies/` is loaded only as `human.yaml` (`test_human_archetype`,
`test_body_spec`). Scenario: someone adds `content/bodies/drone.yaml` at `version: 2` or with a bad posture; every
test stays green. CLAUDE.md: "every data file loads and validates in a test" (B8, B12). Extend the "no reader owns
it" registry to `content/bodies/` and `content/items/`.

### N1. NIT: `tests/test_validation.py::test_every_data_loader_loads_or_refuses_any_file` omits the four new loaders

The B9 property test's loader tuple stays at five. I ran an unstructured fuzz (400 examples) and a structured one
(1,500 mutants of the probe archetype, need, coupling and torch documents, 1 to 3 leaves replaced with arbitrary
values): no exception but `Refused`. So no crash found; the gap is that nothing keeps it so.

### N2. NIT: `loaders.py::_yaml_files` says "is not a item type file"

`f"is not a {what} file"` with `what="item type"`. Seen in a run on a directory with a subdirectory.

### N3. NIT: `loaders.py::_listed` caps an item directory with `MAX_RECIPES`

The shared listing cap is still named and commented for recipes ("one per u16 id"); items' own bound is
`MAX_ITEM_TYPES = 2**16 - 1`. Harmless today; the name now misleads.

### N4. NIT: `loaders.py::load_item_types` reads the index before the directory is judged, and names types by `p.stem`

`load_recipes`' rule is that the set is judged "before any of it is read"; `load_item_types` reads
`type_index.yaml` first, then lists and budgets. The other three new loaders name by `_stem` (`identity_key`);
this one uses `p.stem` and relies on the index lookup to refuse a bad name (it does: an unlisted stem is
`unknown_kind`). Consistency only.

## What later 5b needs from these formats and loaders

- **Log header digests (boundaries §6.3).** 6c's pattern is `read_recipe_documents` → `WorldDocuments` → read and
  digested once in `simcore.core.inputs.build`. The new loaders read and build in the gate and return built types,
  so PR 2 needs document-returning siblings (archetypes by directory, items with their index, need and coupling
  files). Unlike recipes, these documents don't carry their names (names are file stems), so `WorldDocuments` must
  carry name → document and the digest must cover the names. Not a format change. S3 is the one that is.
- **Join's inline instance (boundaries §6.2).** S4.
- **Scene v2's items (tile §1.3).** `{type, at_m}` by name resolves through `ItemTypes.numbers`; spawns' `archetype`
  and `holding` by file stem. Nothing here forces a format change.
- **Stimulus rows (`phase1/agents`).** S1: `celsius` must enter UNITS, which by the snapshot rule touches four
  formats.

## What I ran

- `pytest` on `test_fields`, `test_formats`, `test_items`, `test_body_spec`, `test_needs`, `test_human_archetype`,
  `test_input_allowlist`: 1 failed (B1), 3,410 passed. `test_tooling_config`, `test_inputs`, `test_fuel_catalogue`,
  `test_ownership`, `test_isolation`: 349 passed, 3 failed only because the copy has no `.git`.
- `lint-imports --no-cache`: 13 kept; the `body-protected` plant broke it.
- `lint_gates.check_gates` over the tree: no errors.
- Branch coverage of `items.py`, `body/spec.py` under their tests: full.
- The posture-order digest probe (S3) and the two fuzz runs (N1), in `wire-plant/`.
