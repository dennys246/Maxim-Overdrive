# Step 6.0a round 1: Executor lens

Diff: `git diff origin/main...HEAD` on `phase1/fire-data` at `a22a9fe`. Read: the brief, `reviews/fire_data/README.md`,
fire_solid §0, §1.1–§1.3 and §5.1, fire_model §9.1, CLAUDE.md, and every hunk under `src/`, `scripts/`, `tests/`, `data/`.

What I ran (worktree interpreter, `PYTHONDONTWRITEBYTECODE=1`; probes and plants in copies under
`<scratchpad>/review60a/executor*`, never in `<worktree>`):

- The brief's exit test in `<worktree>`: every `test -f` and `grep` passes; `pytest tests/test_formats.py
  tests/test_validation.py tests/test_fuel_catalogue.py tests/test_fields.py tests/test_refusals.py`: **1602 passed**
  (186 s); `scripts/lint_standards.py`: `PASS (0 finding(s))`.
- 22 planted deletions or mutations, each run against `test_fuel_catalogue.py`, `test_formats.py`, `test_fields.py`
  and the v0 recipe golden, the file restored after each (table at the end). 19 went red, 3 survived.
- Behaviour probes (`probes/p1.py`, `probes/p2.py`) on the catalogue, chemistry and converters.

Counts: **0 BLOCKER, 3 SHOULD-FIX, 6 NIT.**

## SHOULD-FIX

### S1. `src/simcore/core/fuel_catalogue.py::_loadings_fit` / `_corners`: a written loading that a variant covers is never checked, so loadings past the void are accepted

`_corners` builds each corner as `{**recipe.loadings, **picked}`: a loading with a variant is replaced by the variant's
min or max at every corner, so the value the file wrote for it is never judged. Nothing else checks it either:
`_variants_hold` judges `min <= default <= max` against the variant's own `default_kg_m3`, never against
`recipe.loadings[loading]`.

Failure scenario (probe P1, run): `b_board.yaml` with `loadings: {wax_like: 460.0}` (460/900 = 0.511 of a 0.5 void)
and its shipped variant `wax_loading: {min 0, max 200, default 50}`. `FuelCatalogue(...)` **accepts** it. The same
loading with `variants: {}` is refused `joint_loading` (the existing `test_joint_loading_fixed_loadings_past_the_void`).
Probe P1b: `loadings: {wax_like: 300.0}`, outside the variant's [0, 200]: also **accepted**.

So a recipe can ship a written loading that is past the void and outside its own variant's range. Whichever value 6.0b
inserts for an object that names no variant (the written loading or the variant's default; the design doesn't say,
and the two can now disagree), one of them is unchecked. fire_model §9.1 ("loadings whose joint volume exceeds the
void") and fire_solid §5.1 (`variant_bounds`: "default outside") are not met on this path, and no test reaches it.

Fix direction (unverified): either refuse a written loading that differs from its variant's default (or lies outside
[min, max]) under `variant_bounds`, or check the written loadings as their own point besides the corners; plus a test
for each. Which value is the object's default is a contract question for the Architecture lens and the owner.

### S2. `src/simcore/core/fuel_catalogue.py::_within_limits`: the segment count's ceiling is unguarded

The plant `segments = length_um // strip_um` (floor instead of ceil) **survives** every test: both fixtures'
largest lengths (1.0 m and 2.0 m) divide the 0.02 m strip exactly, so ceil and floor agree on every input the tests
use. fire_solid §1.2 makes the count ⌈L/ℓ⌉ ("the last the remainder"), and undercounting by one admits a recipe whose
largest object needs one segment (and 2 × `max_nodes_per_part` padded nodes) more than the limit allows.

Failure scenario (probe P2, run): stick rod `length_m: [0.05, 1.01]`, `max_segments: 50`. Shipped code: refused
`range_exceeds_limits`, "needs 51 against max_segments 50". With the floor plant: the stick is **accepted** (the
refusal moves on to the board). A test on a non-dividing length would go red under the plant (verified: the probe
discriminates; no test was written).

The commit says the catalogue checks were proved by deletion; this one's arithmetic was not, and the README's claim
that `range_exceeds_limits` is guarded holds only for its comparisons, not for the count it compares.

### S3. `tests/fixtures/formats/v0/chemistry.yaml`: the chemistry format's v0 golden holds no entry, so it guards none of the format

The golden is a copy of the shipped file: `components: {}`, `species: {}`, `reactions: {}`, no `retired`. It never
exercises a component, species, reaction, provenance record or retired id. Plant (run, in `executor2`):
`Field("reactions", MapOf(NAME, Nested(REACTION), 0))`, a chemistry format that refuses every reaction:
`test_the_committed_v0_files_still_load[...chemistry.yaml]` stays **green**. So when chemistry v1 lands (the owner's
ruling puts it before 6.1) and changes components or reactions, the committed v0 golden can't show whether a v0 file
with content still loads or migrates. CLAUDE.md asks wire and save formats for committed golden fixtures that
fail on such a change; the recipe golden handles this by being a real file (`formats/v0/recipe.yaml`, held to
`b_board.yaml`), chemistry's doesn't.

A second consequence of the same test: it asserts `golden == shipped`, so the first cited value added to
`data/materials/chemistry.yaml` at v0 turns it red, and the fix that invites is rewriting the golden, which the test's
own comment forbids.

Fix direction (unverified): make the v0 chemistry golden the synthetic fixture (as the recipe golden is) and compare
it with that fixture, not with the shipped file.

## NIT

### N1. `src/simcore/core/fuel_catalogue.py::_names_once`: a case-only collision inside chemistry is reported as "two recipes"

Same-space collisions under `entity_key` all take the branch whose message is "two recipes are named". Probe P2 (run):
components `wax_like` and `Wax_like` → `name_taken`, "two recipes are named 'Wax_like'"; species `volatiles_like` and
`Volatiles_like` → the same message. The refusal is right; its message names the wrong table, and `Chemistry`'s own
`_names_once` (exact names) lets both through, so the file alone looks valid. No test covers the component or species
case of this branch. Severity is NIT because it still refuses; an author debugging chemistry is sent to recipes.

### N2. `src/simcore/core/fuel_catalogue.py::_corners`: "every corner" equals the all-max corner, and the test can't tell

Every density is positive, so the void volume is increasing in each loading and the all-max corner dominates. The
plant `for c in [2 ** len(variants) - 1]` (all-max only) **survives**, and
`test_joint_loading_past_the_void_at_a_corner_only` can't distinguish it: its failing corner is the all-max one.
Harmless today (at most 256 corners); the docstring and test name claim a check the code doesn't need, and a
lower-bound rule added later (a minimum loading) would find no test that visits a mixed corner.

### N3. `src/simcore/core/chemistry.py::sums_to_one`: the `fsum`-in-key-order rule is unguarded

The plant `total = sum(amounts.values())` **survives**; `test_a_sum_within_the_tolerance_passes_and_is_one_number_in_either_order`
passes under it because plain summation of a few fractions is within 1e-13 of `fsum`, far inside the 1e-12 tolerance.
The test's name claims the "one number in either order" property; it only checks the tolerance. Only a total at the
tolerance's edge could differ, so the practical effect is small.

### N4. `src/simcore/core/chemistry.py::Chemistry` and `fuel_catalogue.py::FuelCatalogue`: the hand-built path doesn't meet the file's rules for keys and `retired`

The gate registry marks both "meets". Probe P3 (run): `Chemistry(components={"foo": <Component named "wax_like">}, ...)`
is accepted (table key and `Component.name` disagree, and `FuelCatalogue._names_once` judges the keys while messages
use the names). P3b: `retired={"components": {"x": "abc"}}` raises a bare `ValueError` from `int("abc")`, not a
`Refused`; `retired` is never passed through `_IDS` on this path. Loaders can't produce either (the file path builds
names from keys and reads `retired` through the schema), so only code can.

### N5. `src/simcore/core/chemistry.py::_ids_once`: a retired name may be reused with a new id

Probe P4 (run): a live component `old_resin` with id 20 beside `retired: {components: {old_resin: 7}}` is accepted. The
design rules out reusing a retired id, not a name, so this may be intended; a log or save that recorded `old_resin`
would then resolve to a different component. Recorded for the Architecture lens to rule.

### N6. `src/simcore/core/fuel_catalogue.py::_within_limits`: a geometry range's upper bound must be whole micrometres, its lower bound need not

`whole_micrometres(ranges["length_m"][1], ...)` refuses a range max such as 0.9999995 m (probe P5: `out_of_range`,
"not a whole number of micrometres") at catalogue time, with a code outside the six, while the min and the radius,
width and thickness bounds are never held to it, and the recipe file alone loads. Common bounds (0.3, 0.7, 1.1,
0.07, 0.29, 999.999999 m) pass (P5b), so this is a consistency NIT, not a practical refusal of normal data.

## Claims checked and found true

- The exit test passes in `<worktree>` (above); `lint_standards` passes.
- `core.yaml` is untouched (not in the diff); `chemistry.yaml` ships empty with only structural keys; `limits.yaml`
  values match fire_solid §1.3's table (4.8×10⁵ nodes, 2×10⁴ segments, 200 m², 2,000 objects) plus the 2 mm floor, and
  `test_the_shipped_fuel_data_loads_into_an_empty_catalogue` loads them through `data.fuel_catalogue()`.
- The six refusal codes are appended at the end of `RefusalCode`; each has at least one test that asserts the code.
- Guards proved by deletion, as the commit claims (each red under my plant): the catalogue's `_ids_once`, the
  two-variants-one-loading check, the written-loadings corner (`out.append(dict(recipe.loadings))`), the slab floor
  (`<=` → `<`, and min → max), surface from the max radius, the 2 parts in padded nodes, the same-space branch,
  `entity_key` in the namespace check, `Citation`'s `isprintable`, the closed tag (`memory` admitted), the next-float
  probe (reverting to `hi + 1.0` turns `test_formats` red: 1 failed of 901), sorted `Amounts`, the retired-id check,
  chemistry's `_names_once`, sorted `listdir`, the `.yaml` suffix check, the reserved tables' digested flag, and
  `BULK_TOLERANCE` (1e-6 → 1e-4).
- Recipe files load in sorted name order whatever `os.listdir` returns (test monkeypatches a reversed listing; the
  unsorted plant goes red). A non-file, a directory named `x.yaml`, another suffix, a missing directory and an
  over-budget count are each refused with a test; the count is taken before any file is read.
- The fuel tables are reserved with no writers, container `fuel table`, and only `cell_fields()` (container `cells`)
  feeds the store, frames and the digest (`tick_digest.py:176`); `writers.py` and `physics.py` read `FIELDS` only for
  writer lookups, which the empty writer tuples leave unchanged. `docs/generated/fields.md` matches `render()`.
  The `reserved` flag itself is read by no code, only by the test (the guard is the container); worth knowing at 6.0b.
- The shipped-data test is keyed by file, and a file no reader owns stays an error (parametrized test).
- fire_solid.md did not grow (5,960 → 5,944 words); the README is 795 words.
- The bulk density in `b_board.yaml` (775.8620689655172) is what (1 − 0.5) / (0.8/1500 + 0.2/1800) gives.
- `data.fuel_catalogue()` has no engine caller beyond the tests, as the README says.

## Mutation table

| Plant | Result |
|---|---|
| catalogue `_ids_once` removed | red |
| two variants on one loading allowed | red |
| corners: all-max only | **survived** (N2) |
| corners: written loadings only | red |
| slab floor `<=` → `<` | red |
| slab floor judged on the max | red |
| segments floor instead of ceil | **survived** (S2) |
| surface from the min radius | red |
| padded nodes with 1 part | red |
| same-space branch removed | red |
| `entity_key` removed | red |
| `Citation` without `isprintable` | red |
| `memory` added to the tags | red |
| `Real.bad` back to `hi + 1.0` | red |
| `Amounts` unsorted | red |
| `sums_to_one` as plain `sum` | **survived** (N3) |
| retired-id check removed | red |
| chemistry `_names_once` removed | red |
| `listdir` unsorted | red |
| suffix check removed | red |
| `fuel_contact` digested | red |
| `BULK_TOLERANCE` ×100 | red |
| reactions refused by the format (v0 golden only) | **survived** (S3) |
