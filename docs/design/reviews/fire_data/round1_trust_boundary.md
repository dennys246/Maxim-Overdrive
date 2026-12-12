# Step 6.0a round 1: Trust boundary lens

Diff: `git diff origin/main...HEAD` on `phase1/fire-data` at a22a9fe. Probes ran with the worktree's venv,
`PYTHONDONTWRITEBYTECODE=1`, scripts and files under `<scratchpad>/review60a/trust/` (`probe1.py` to `probe5.py`,
`fuzz.py`). Nothing in the worktree was edited.

**Summary: 0 BLOCKER, 3 SHOULD-FIX, 5 NIT.** No input through the file path (YAML → `Format.read` → constructors →
`FuelCatalogue`) escaped as anything but `Refused`. The problems are in the hand-built constructors, which the
registry lists as validating gates ("meets"), in the per-table budgets, which multiply into an unbounded total, and
in the directory listing's error handling.

## SHOULD-FIX

### S1. `src/simcore/core/chemistry.py::Component`, `::Species`, `::Reaction`, `::Chemistry`: the hand-built path skips rules the file enforces

The registry marks all four as validating constructors (`Gate(_V, _FUEL, "meets")`), and boundaries §5.1 puts
validation in constructors. They don't check everything the file does:

- **No check on `name`.** In the file a name is the `MapOf(NAME, …)` key, so `Text` checks it. `COMPONENT`, `SPECIES`
  and `REACTION` have no `name` field, so `checked` never sees it. Probe (`probe1.py`):
  `Component(name="a‮b\n", id=1, density_kg_m3=1.0, provenance=…)` builds. `Species(name=7, id=1)` builds.
  `Recipe` doesn't have this gap, because `RECIPE` has a `name` field.
- **Unbounded echo follows from that.** `Component.__post_init__` writes `self.name` into its own messages unwrapped
  (`f"component {self.name}: give a formula or mass_fractions, not both"`, and `sums_to_one`'s `what`). Probe: a
  10,000,000-character name with both a formula and mass fractions gives a 10,000,054-character `Refused`. Through the
  file, `Text` caps the name at 128 characters first, so only the hand-built path can do this.
- **No check on `Chemistry.retired`.** `_ids_once` runs `int(i)` on whatever it was handed. Probes:
  - `retired={"components": {"x": math.inf}}` escapes as `OverflowError`.
  - `{"x": math.nan}` gives a bare `ValueError` with no code.
  - `{"components": [1]}` escapes as `AttributeError`.
  - `{"x": -5, "y": 2**70}` is accepted, although the file holds retired ids to `ID` (0 to 65535).
- **Names don't have to match their keys.** `Chemistry({"wood": Component(name="pine", …)}, …)` builds. References
  resolve against the keys, and messages print `.name`, so a hand-built chemistry can show one name and resolve
  another. A file can't do this.
- **Table values aren't type-checked.** `Chemistry({"wood": {"id": 1}}, {}, {}, {})` escapes as `AttributeError`, and
  `FuelCatalogue(…, recipes=None, …)` as `TypeError`. These are programming errors that mypy catches, so they only
  matter because the registry lists these classes as gates.

Failure scenario: 6.0b's scene build or a test builds `Chemistry` or `Component` directly, for example from a
migration or a fixture helper, and gets a value the loader would have refused. That might be a bidi name, which
reaches agents once components become entity names (Wire N-S6 puts them in Maxim's namespace), or a retired id out
of range. Or a hostile value crashes the constructor with a non-`ValueError`.

Fix (unverified): give each of the three schemas a `name` field read by `NAME`, and have `Chemistry.__post_init__`
read `retired` through `_IDS` and check each key against its value's `.name`. The other option is to stop calling the
hand-built constructors gates in `lint_gates.py` and say why. The test file has
`test_a_component_built_by_hand_meets_the_files_rules`, but it covers only the fields the schema lists.

### S2. `src/simcore/core/chemistry.py::CHEMISTRY` (and `fuel_catalogue.py::RECIPE`, `loaders.py::load_recipes`): per-table budgets multiply, with no total budget, so a small file costs minutes of CPU

Each table is capped at `MAX_ENTRIES = 1024`, and each `Amounts` inside it at 1024 too. Nothing caps the total.
Boundaries §5.4 asks for budgets before allocation on counts and on total allocation. Probe (`probe2.py`): N species,
one yields mapping of N entries (each 1/N, which sums to exactly 1 for powers of two), and N reactions that all alias
one body with `*r`. The file is valid and is accepted.

| N | file bytes | `load_chemistry` wall time |
|---|---|---|
| 128 | 6,497 | 2.5 s |
| 256 | 13,281 | 13.3 s |
| 1024 | about 55 kB | cancelled after more than 2 min (extrapolates to about 3.5 min) |

The cost is quadratic in N. The profile shows about 70% of it in `Text.convert` → `text.visible_name`, run once for
each yield key in each reaction. It runs twice, in fact: once by `CHEMISTRY.read` and again by
`Reaction.__post_init__`'s `checked`. Aliases only make the file smaller. Without them, 1024 × 1024 yield entries at
about 15 bytes each still fit under `MAX_FILE_BYTES` (16 MiB). Recipes follow the same pattern: `MAX_RECIPES = 2**16`
files × 16 MiB each, with nothing bounding the directory's total bytes.

Failure scenario: a mod or `content/` recipe set (step 8), or one bad edit, makes `data.fuel_catalogue()` take minutes
at server start, and nothing refuses it.

Fix (unverified): one total-entry budget for each document, counted before conversion (or a node budget in
`_StrictLoader`, which would bound aliases for every format), plus a byte budget for the recipe directory. The value
is a design choice for the author and owner. A test should state the bound.

### S3. `src/simcore/adapters/loaders.py::_recipe_files`: OS errors on the directory escape as bare exceptions

`_recipe_files` catches only `FileNotFoundError` and `NotADirectoryError`. `_text_of` turns every other `OSError` into
a coded `Refused` and an embedded NUL into `bad_name`, but `_recipe_files` does neither. Probes (`probe3.py`):

| Input | Result |
|---|---|
| `load_recipes` on a mode-000 directory | `PermissionError` escapes, which is not a `ValueError` |
| `load_recipes("a\0b")` | bare `ValueError("listdir: embedded null character in path")`, no code |
| a directory holding a broken symlink named `x.yaml` | `FileNotFoundError` from `_text_of`, which is not a `ValueError` |

On the last row: `_text_of` documents `FileNotFoundError` for a missing file. Here the directory listed the entry, so
the error points at a path that does exist (the dangling link). The docstring of `load_recipes` promises "a
ValueError saying why not".

Failure scenario: a deploy with a bad permission or a stale symlink in the recipe directory raises an exception type
the caller doesn't expect at the gate, and the error has no refusal code.

Fix (unverified): handle `OSError` and `ValueError` around `os.listdir` the way `_text_of` does. Then decide whether a
listed entry that won't open is `Refused` (`bad_shape`) rather than `FileNotFoundError`, and test each case. The
existing tests don't cover these branches.

## NIT

- **N1. `chemistry.py::Chemistry._names_once` and `fuel_catalogue.py::_loadings_fit`: echoes not bounded by
  `shown`.** `_names_once` prints the whole list of colliding names. With 1000 names of 126 characters the `Refused`
  is 130,051 characters long. `_loadings_fit` prints `dict(corner)`, which with 1000 loadings is a 135,072-character
  message. Each piece is bounded through the file, but the messages run past 100 kB, against §5.4's "bounded echo
  through `shown`". Fix (unverified): print the first name, or `shown(...)` of the list.
- **N2. `fuel_catalogue.py::_names_once`: wrong message for collisions within one table.** Two components `Wax_like`
  and `wax_like` (one `entity_key`) are refused as `name_taken` with the text "two recipes are named 'Wax_like'"
  (`probe5.py`). The same happens for two species. `Chemistry` alone (`data.chemistry()`) accepts that pair, and a
  component/species pair that differs only in case, because its `_names_once` compares raw strings. The catalogue does
  catch both, so nothing gets through, but the message misleads.
- **N3. `loaders.py::_recipe_files`: hidden files and `.DS_Store`.** A file named exactly `.yaml` matches
  `_BARE_NAME` and the suffix test, and loads as a recipe (`probe3.py`). A `.DS_Store`, which macOS Finder writes into
  any folder it opens, refuses the whole directory with `bad_name`. The refusal is as designed, but `content/` will
  hit it on Macs, so either decide it or document it.
- **N4. `loaders.py::_recipe_files`: the count comes after the listing.** `os.listdir` builds the whole list before
  `len(names) > MAX_RECIPES` is checked. The test's claim ("counted before any file is read") is true, but the budget
  isn't checked before allocation. An `os.scandir` loop that stops at `MAX_RECIPES + 1` would bound it.
- **N5. `loaders.py::load_recipes`: symlinks are followed out of the directory.** An entry `x.yaml` that links to any
  regular file anywhere is read through the strict gate. `data/world/limits.yaml`, for example, was refused only by
  its keys. Data paths elsewhere are kept inside `data/` by `DataPath` (D4-N2), and this listing isn't. The harm is
  low because the content is still held to the schema, so a NIT unless the owner wants containment.

## Checked and found true

- **Fuzzed the whole path with Hypothesis** (`fuzz.py`, 6,000 examples, no database). Each example made one to three
  hostile edits (set, delete or add a key; values included NaN, ±inf, 2⁷⁰, 5e-324, 1000.0000001, wrong types, lists,
  dicts and short text) to the chemistry fixture, a recipe fixture or `limits.yaml`. Each example then ran the full
  chain: `CHEMISTRY.read` → `Chemistry.from_document` → `RECIPE.read` → `Recipe` → `FuelCatalogue`, plus
  `WORLD_LIMITS.read` → `WorldLimits`. There were **zero escapes**, so every failure was a coded `Refused`. Reach,
  counted: every catalogue code was hit (`dangling_reference` 26, `duplicate_id` 1, `joint_loading` 3,
  `range_exceeds_limits` 14, `variant_bounds` 1, `name_taken` and `name_in_two_namespaces` through the targeted
  probes), and 127 examples passed all the way to a built catalogue.
- **No arithmetic hazards.** `_within_limits` can't divide by zero: `whole_micrometres` refuses below 1 µm, so
  `strip_um ≥ 1`. `1e-300` and a non-whole µm length are refused as `out_of_range`. `_loadings_fit` can't divide by
  zero either: densities are at least 0.05, component fractions are above 0 and sum to 1, and the void is below 1.
  Python ints carry the padded-node product (at most 1e9 × 2 × 256).
- **Check order is safe.** `_references_resolve` runs before `_loadings_fit`'s `density[n]` lookup, and
  `_variants_hold` (one variant per loading) runs before `_corners` merges by loading. The corner count is capped at
  2⁸ by `MAX_VARIANTS`, and that cap is checked in `MapOf` before conversion.
- **`Citation`** refuses non-str values, empty strings, outer spaces, U+202E, control characters, lone surrogates
  (`isprintable` is false for category Cs) and anything over 512 characters. Its refusals echo through `shown`.
  `_Tag` refuses `memory`.
- **Provenance is closed.** The added `provenance` field is required, and a key set lists every cited field, so
  missing, extra or unknown entries are refused. `Schema.__post_init__` refuses a provenance-cited optional field, and
  a schema that already names `provenance`, with a `TypeError` at declaration. That is a programming error, which is
  correct.
- **Reserved keys are refused before unknown keys,** with their reasons: `transitions`, `ramps`, the thermal
  properties, `structure`.
- **The `_recipe_files` cases that work:** a FIFO and a symlink to a FIFO are both refused `bad_shape` without
  hanging (the `O_NONBLOCK` + `fstat` path). A symlink loop is refused `bad_shape`, a subdirectory named `*.yaml` is
  refused, an empty directory gives `()`, and the order is code-point sorted.
- **`WorldLimits`** reads all six limits through `FUEL_LIMITS.check`, so a hand-built value meets the file's rules.
- **Coverage:** `tests/test_fuel_catalogue.py` alone gives 100% branch coverage of `chemistry.py` and
  `fuel_catalogue.py`, and covers every new line in `loaders.py`. With `test_formats.py` added, the new `schema.py`
  lines (`Citation`, `_Tag`, the provenance build, `Real.bad`'s `nextafter`) are covered. The two `schema.py` lines
  still missed, 215 and 489, are older code covered elsewhere in the suite. Every gate-module callable the diff adds
  has a registry row.
