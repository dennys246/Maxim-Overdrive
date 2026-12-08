# Step 6.0a delta: Executor lens

Diff reviewed: `git diff ad1d093 7c1345a` on `phase1/fire-data` (the fold of round 1). Worktree HEAD checked as
`7c1345a`, clean. Every plant was made in a copy of the tree (`<scratchpad>/review60a/delta_executor/`), run from
inside the copy with `PYTHONPATH=<copy>/src`, `PYTHONDONTWRITEBYTECODE=1` and the worktree's interpreter, against
`tests/test_fuel_catalogue.py` plus `tests/test_validation.py::test_the_committed_fire_v0_files_still_load`, and the
file was restored after each. Baseline in the copy: **82 passed**. Behaviour probes imported the worktree's `src/`
read-only (`<scratchpad>/review60a/de_probes/p1.py`–`p3.py`).

## Status of round 1's Executor findings (reviewer-set, read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| E-S1 written loading under a variant unchecked | **fixed** | `Recipe._variants_hold` (now in `Recipe.__post_init__`, so hand-built recipes get it too) refuses a written loading that differs from its variant's default (`variant_bounds`, field `loadings`). The default is in [min, max], and the all-max corner bounds it, so the written value is now a checked value. Round 1's P1 (460) and P1b (300) are both refused. Plant: the check replaced by `if False:` makes `test_a_loading_a_variant_sets_is_written_at_its_default` go **red**. |
| E-S2 segment count's ceiling unguarded | **fixed** | `test_the_segment_count_rounds_up` (1.01 m rod: accepted at 100, refused at 50 with "51"). Plant `length_um // strip_um` (floor): **red**. |
| E-S3 v0 chemistry golden held no entry | **fixed** | `formats/v0/chemistry.yaml` now has three components (formula, mass fractions, neither), two species, one reaction with its full provenance, and retired component and recipe ids. `test_the_committed_fire_v0_files_still_load` pins values written in the test, not the shipped file. Round 1's plant (`reactions` capped at 0), run against that test alone: **red**. Dropping the yields' provenance: **red**. |
| E-N1 case-only collision reported as "two recipes" | **fixed** (see new N1 about the code) | Chemistry now refuses it first: "'Wax_like' is a component and 'component wax_like' is one name". The message names the right table. Plants: exact-name compare and cross-space-only compare are both **red** via `test_two_components_that_are_one_name_under_maxims_rule_are_refused`. |
| E-N2 corners equal the all-max corner | **deferred** (author), accepted | Trigger: v1's retention caps (the first rule that isn't monotone). The reason holds while every density is positive. |
| E-N3 `fsum` key order unguarded | **deferred** (author), accepted | Trigger: v1's closure sums. The test name `..._is_one_number_in_either_order` still claims more than the test checks. That is cosmetic. |
| E-N4 hand-built path skips keys and `retired` | **fixed** for the scenarios filed, with a new hole the fold opened (new S2) | Key/name mismatch is refused `bad_name` (plant removing `_keys_are_names`: **red**). `retired={"components": {"x": "abc"}}` is now `not_int`, not a bare ValueError (plant bypassing `RETIRED.check`: **red**). But see new S2: `_filled` drops unknown keys before the schema sees them. |
| E-N5 retired name reusable with a new id | **fixed in code, unguarded by test** (new S1) | `duplicate_ids` refuses a retired name that is still live. Plant removing `name in ids or`: **survives**. |
| E-N6 only a range's upper bound held to whole µm | **deferred** (author), accepted | Trigger: 6.0b, the first reader of a range's minimum. |

Counts for the lens: **6 fixed, 3 deferred, 0 rejected, 0 open.** E-N4 and E-N5 are fixed with caveats, which the
new findings below carry.

## Cross-lens folds checked by deletion

| Plant | Result |
|---|---|
| P1 / E-S1: written-at-default check removed | red |
| E-S2: ceiling → floor | red |
| P2: `bulk_tolerance` → flat 1e-6 | red (`[155.172-True]`) |
| P2: void term dropped (constant 4 × 5e-7) | red |
| P2: tolerance × 10 | red |
| P3: `_cuts_only_a_negligible_rate` call removed | red (`[…-450.0-False]`) |
| P3: rate computed in linear space, not log space | **survived** (new N3) |
| A-S1: `_with_provenance` without the `f != made` filter | red |
| A-S5: chemistry `_names_once` on exact names | red |
| A-S5: chemistry names compared across spaces only | red |
| T-S1: `_keys_are_names` removed | red |
| T-S1: `retired` not passed through `RETIRED.check` | red |
| E-N5: retired-name-still-live check removed | **survived** (new S1) |
| retired names sharing an id: check removed | red |
| T-S2: the set's byte budget removed | red |
| T-S2: the listing's early `break` removed | **survived** (new N2) |
| T-S3: `OSError` handler on the listing removed | red |
| T-S3: `OSError` handler on `stat` removed | red |
| `.yaml` alone admitted by `_RECIPE_FILE` | red |
| listing returned unsorted (`return names`) | **survived** (new S3) |
| listing sorted in reverse | red (the fixture-order test) |

## New findings from the fold

Counts: **0 BLOCKER, 3 SHOULD-FIX, 4 NIT.**

### S1. `tests/test_fuel_catalogue.py::test_a_retired_name_is_never_live_and_never_shares_an_id`: the "retired name still live" branch has no test that can fail

The fold's code for E-N5 is `chemistry.py::duplicate_ids`: `if name in ids or value in by_id`. The test's first
parameter, `{"components": {"wax_like": 3}}`, retires a live name **at its own live id 3**, so the second loop refuses
it for the shared id whether or not the name check exists. Plant `if value in by_id:` (the name check deleted): all
82 tests **pass**. So E-N5's fix, which the README lists as fixed, is not proved by deletion. Failure scenario: a later
refactor drops the name check, a file retires `wax_like` at id 99 while `wax_like` stays live at id 3, and it loads.
A log or save that recorded the retired `wax_like` then resolves to the live one, which is the scenario E-N5 filed.

Fix, **verified**: a parameter that retires a live name at an unused id, `{"components": {"wax_like": 99}}`. It
passes on the tree and goes **red** under the plant (run in the copy, in a temporary test file, then removed).

### S2. `src/simcore/core/chemistry.py::_filled`: a hand-built `Chemistry` silently drops a mistyped `retired` table, so its retired ids go unenforced

`Chemistry.__post_init__` now runs `RETIRED.check(_filled(self.retired), ...)`. `_filled` builds
`{f.name: retired.get(f.name, f.default) for f in RETIRED.fields}`, so any key that isn't one of the three is discarded
before the schema sees it, and `Schema.check`, unlike `Schema.read`, never calls `known_keys`. Probe p1/p3 (run):

- `Chemistry(c.components, c.species, c.reactions, {"compnents": {"x": 3}})` → **accepted**, with
  `retired == {components: {}, species: {}, recipes: {}}`. The file path refuses the same key (`unknown_field`).
- `Chemistry(..., [1])` → `AttributeError: 'list' object has no attribute 'get'`, not a `Refused`.

The gate registry marks `Chemistry` "meets", and the fold table's T-S1 row says `Chemistry` "reads `retired` through
its schema". It reads only the keys it expects, so a typo is a silent swallow of exactly the table the retired-id
rule depends on. Today only code builds a `Chemistry` by hand, so it isn't reachable from a file, but the registry
claim is false as written.

Fix, **verified as a probe, not as a patch**: use `RETIRED.read(self.retired, "chemistry retired")` in place of
`RETIRED.check(_filled(...))` and delete `_filled`. Probe p2 (run): `RETIRED.read` returns a value equal to the current
result for `{}`, `{"components": {"a": 1}}` and the `_NONE_RETIRED` mappingproxy (so `from_document`, which passes an
already-read value, is unchanged), and it refuses the typo (`unknown_field`) and the list (`bad_shape`). I did not run
the suite with the swap. Add both cases to `test_a_hand_built_chemistry_meets_the_files_rules`.

### S3. `tests/test_fuel_catalogue.py::test_recipe_files_load_by_name_whatever_order_the_directory_lists_them`: it patches `os.listdir`, which the loader no longer calls

T-S2/T-S3's fold moved `loaders._listed` from `os.listdir` to `os.scandir` (`tests/_imports.py` now allows
`os.scandir` and `os.stat`, not `os.listdir`). The test still does
`monkeypatch.setattr("os.listdir", lambda p: sorted(real(p), reverse=True))`, so it no longer feeds the loader a
reversed listing. It passes only because APFS happens to list the two files in name order. Plant `return names` in
place of `return sorted(names)`: every test **passes**. Round 1 listed "Recipe files load in sorted name order whatever
`os.listdir` returns" as proved by deletion, and that guard is now gone. Failure scenario: the `sorted` is dropped,
CI's Linux ext4 lists `b_board.yaml` before `a_stick.yaml` (hash order), and the recipes load in a different order
there. Ids still come from the files, but the catalogue's load order, its error precedence and 6c's recipe-set digest
order (W-N8, deferred to 6c) then depend on the filesystem. The order-dependent fixture test would be the only thing
to catch it, and only on a filesystem that happens to list in reverse.

Fix, **verified**: patch `os.scandir` with a wrapper that yields the real entries sorted by name in reverse (a context
manager returning `iter(entries)`). It passes on the tree and goes **red** under the `return names` plant (run in the
copy, then removed). The test's own `real = os.listdir` line goes too.

### N1. `src/simcore/core/chemistry.py::Chemistry._names_once`: a collision inside one table is coded `name_in_two_namespaces`

Two components `wax_like` and `Wax_like` (or two species) are refused `NAME_IN_TWO_NAMESPACES` (probe p1), while the
catalogue's `_names_once` codes the same-space case `NAME_TAKEN`. Since the chemistry check runs first, the
catalogue's same-space branch is now unreachable for components and species. The message ("'Wax_like' is a component
and 'component wax_like' is one name") is also awkward, because `owners` stores the space prefix. A consumer that
branches on the code (6c's refusal classes) would read a one-table collision as a cross-namespace one. Fix
(unverified): `NAME_TAKEN` when `owners[key]` starts with the same space.

Related and not a regression: a retired name that is a case variant of a live one (`retired: {components: {Wax_like:
99}}` beside live `wax_like`) is accepted, because `duplicate_ids` compares retired names exactly while live names now
compare under `entity_key`. Reaction names are compared under no rule at all (`Pyrolysis_like` beside
`pyrolysis_like` is accepted). Both are for the Architecture lens to rule on.

### N2. `src/simcore/adapters/loaders.py::_listed`: the early `break` that bounds the listing has no test

The fold's docstring and comment say the entries are "counted as they are listed". Deleting the `break` (the whole
listing is built, then refused) leaves every test green. `test_a_recipe_directory_is_counted_before_any_file_is_read`
only shows that refusal comes before any parse. The memory bound the `break` buys is unguarded. A test could patch
`os.scandir` to yield an unbounded generator and assert the refusal.

### N3. `tests/test_fuel_catalogue.py::test_a_cutoff_is_no_hotter_than_its_definition`: the "no overflow at A = 1e40" case can't fail

`a_per_s ≤ 1e40` and `exp(-E/RT) ≤ 1`, so the linear-space rate can't overflow. A linear-space plant
(`log(max(A·exp(…), 1e-300))`) passes every case. Log space is harmless, but the comment's claim and the parameter
guard nothing. Drop the claim or the case.

### N4. `docs/design/reviews/fire_data/README.md`: the hand-off still describes `BULK_TOLERANCE` (1e-6 relative)

Line 56 names a constant the fold deleted. It is now `AUTHORED_RELATIVE_ERROR` with the per-void `bulk_tolerance`. The
fold table's P2 row is right, but the note above it is stale.

## Checked and found true

- Every new test in the fold's "round 1's folds" block passes on the tree, and each mechanism it names goes red when
  deleted, except the two survivors above (S1 and N3).
- The shipped data still loads (`test_the_shipped_fuel_data_loads_into_an_empty_catalogue` is in the 82). The v0
  golden reaction (A 1e10, E 1.5e5, T_cut 400 K) sits below the new cutoff rule (rate about e^-22.1 against e^-20.7).
- `Schema(REACTION.fields) == REACTION`, and `dataclasses.replace` keeps one provenance field. Deleting the
  idempotency filter is red.
- The 1024 → 256 entries and 1024 → 32 parts caps, `n ≤ 10` and the yields' provenance all show in
  `tests/fixtures/formats/schemas.txt`. Format v0 is unchanged, which holds because no shipped file has content.
- `bulk_tolerance(0.5) = 2e-6` and `bulk_tolerance(0.9) = 6e-6`. The void-0.9 accept case (2.7e-6 off) is refused
  under the old flat 1e-6 and accepted under the derived bound. The derivation itself belongs to the Physics lens.
