# Step 6.0a delta: Wire integrity lens

Delta: `git diff ad1d093 7c1345a` (`phase1/fire-data`). Probes ran on a `git archive 7c1345a` copy under the review
scratchpad (`review60a/delta_wire/tree`) with the worktree's venv, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=src`. On that
copy `test_fuel_catalogue`, `test_validation`, `test_formats`, `test_refusals` and `test_fields` give 1641 passed and 1
failed. The failure is `test_every_shipped_data_file_is_at_its_formats_current_version`, which runs `git ls-files` and
an archive copy has no repository, so it comes from the probe setup, not the branch.

**Status counts: 7 fixed, 4 deferred, 0 rejected, 1 open (W-S2, in part). W-N5 is fixed for what the fold says, but
half of the finding was left without a word.**
**New findings: 0 BLOCKER, 0 SHOULD-FIX, 2 NIT.** (The one open SHOULD-FIX is round 1's W-S2, still standing.)

## Status of round 1's Wire integrity findings

| Finding | Status | Read from the tree |
|---|---|---|
| W-S1 `retired` spellings | **fixed** | `CHEMISTRY`'s `retired` default is now `_NONE_RETIRED`, the nested schema's own empty reading. Probe `p1.py`: leaving it out, `{}`, three empty maps, and the partial `{species: {}}` all read to one document. The whole document digests to `sha256/c14n-1:a2919da7…` in all four cases, `retired` alone to `…ded8c2c2…`, and the typed `Chemistry` values are equal. Hand-built `Chemistry(retired={})` or `{species: {}}` normalises too (`RETIRED.check(_filled(...))`). `retired: null` is refused (`must be a mapping`). That is consistent: the field is not nullable. Guard proved: with the default put back to `_NO_IDS` on the copy, `test_leaving_retired_out_and_writing_it_empty_read_alike` goes red (1 failed). |
| W-S2 goldens | **open (in part)** | Items 2–4 are fixed. The goldens are standalone files held to values written in `test_the_committed_fire_v0_files_still_load`, not to `data/` or to `b_board.yaml`. They carry the standard never-edit header, and the dangling `../README.md` link is gone. Item 1 (non-empty, pinned) is only half done: the chemistry golden is populated (formula, mass fractions, a reaction, yields, provenance, `retired`), but the test pins a fraction of it. See below. |
| W-N1 wrong "two recipes" message | **fixed** | The catalogue now says `two {space} names are one name`. `Chemistry._names_once` compares under `entity_key`, so a component or species collision is refused in `load_chemistry` itself. Its refusal code is a new NIT (D-N1). |
| W-N2 contradictory `retired` | **fixed** | `duplicate_ids` refuses a retired name that is still live and two retired names sharing an id (probe `p2.py`: `retired exact live` → `duplicate_id`; tests `test_a_retired_name_is_never_live_and_never_shares_an_id`). The comparison is exact, not by Maxim's rule. See D-N2. |
| W-N3 no shipped caller | **deferred** | Reason: 6.0a is scoped to data and gates. Trigger: 6.0b's first engine caller. Accepted. |
| W-N4 recipe order | **fixed** (doc) / digest order **deferred** | fire_solid §5.1 and the `load_recipes` and `FuelCatalogue` docstrings now say "sorted file name order". Which order 6c digests is deferred with the trigger 6c's header. Accepted. |
| W-N5 wrong citation | **fixed**, with half the finding unaddressed | `WorldLimits` now cites realtime_lanes_coop §2.2. The finding's second half is untouched and the fold table doesn't mention it: boundaries §8.2's `data/` licence table still lists neither `materials/chemistry.yaml` nor `world/limits.yaml`. Both are engine-owned, Apache, physics data, and `data/` files the wheel ships. Low stakes, but it is left over, not fixed. Trigger if deferred: step 8's B8 manifest check, which lists each wheel's files against that table. |
| W-N6 codes not in tile §3.4 | **deferred** | Reason: tile isn't in this step's files. Trigger: 6c, which moves the refusal-class table into `refusals.py`. Accepted. That is an earlier trigger than the one round 1 offered. |
| W-N7 tags' comment | **fixed** | `chemistry.py` now says "fire_solid's evidence tags V, S and D spelt out, plus `[engineering]` … M is not one". That matches fire_solid's header (line 16). §5.1 lists the closed vocabulary, so it has one owner. |
| W-N8 typed values have no c14n form | **deferred** | Trigger: 6c's header. Accepted, as round 1 proposed. |
| W-N9 fuel table names and units | **deferred** | Trigger: 6.0b's `FuelStore`. Partly improved already: the key description has moved out of `fields.md`'s units column (it is now `-`) into the dtype (`table keyed by …`). The `fuel_` prefix and `digested yes` on tables nothing digests remain, and both are 6.0b's. Accepted. |

## W-S2 residual (open SHOULD-FIX): the goldens pin less than the test says

`tests/test_validation.py::test_the_committed_fire_v0_files_still_load` says "Each golden pins every part of its format a
v1 migration must keep". It does not. I edited the copy's goldens one value at a time and reran the test after each.
**Every one of these 13 edits left it green:**

- chemistry: species `volatiles_like` formula `C: 1` → `C: 2`; component `cellulose_like` formula `H: 10` → `H: 12`;
  `cellulose_like.density_kg_m3` 1500 → 1400; `heat_of_reaction_j_kg` 4e5 → 3e5; `retired.components {old_resin: 7}` →
  `{}`; the `a_per_s` provenance tag `engineering` → `primary`; every component's density provenance tag → `primary`;
  a species id 2 → 5.
- recipe: `bulk_density_kg_m3` 775.862… → 775.0 (`load_recipes` alone doesn't check it; only the catalogue does); `node_rule.stretch`
  1.2 → 1.3; `slab.width_m` [0.05, 0.5] → [0.05, 0.6]; `components` 0.8/0.2 → 0.7/0.3; the bulk-density provenance tag
  `derived` → `primary`.

As a control, editing `max_kg_m3` and `max_objects` turned the test red, so the edits did land and the test can fail.

What the test does pin: component names, `char_like.mass_fractions`, the reaction's A, E, n and T_cut, its yields, one
provenance record (`t_cut_k`), `retired.recipes`, all six limits, and the recipe's name, id, void, loadings, slab
thickness, one variant bound, strip length and node cap. Round 1's item 1 named `formula`, `provenance` and `retired` as
the parts a v0→v1 migration could drop or mangle unnoticed. Two of the three are still open: a migration that rewrites
formulae, drops a component's provenance record by mapping it to a default, or drops `retired.components` passes. v1
adds atom balance and Hess, which read the formulae, and thermal properties, which sit beside the density. Those are
exactly the fields a v1 migration touches. The recipe golden still covers no `rod`: the rod range is only in
`test_formats._recipe_sample`.

Severity stays SHOULD-FIX. Nothing is broken today, but the guard is narrower than its comment claims, and the first
format bump is the moment it is needed.

**Fix (unverified):** compare the loaded `Chemistry` and `Recipe` with typed values written out in full in the test,
including every formula, density, heat, species id, `retired` table and provenance record, or assert each of those
fields. Add a rod kind to the recipe golden (a second golden file, or `kinds.rod` beside `slab`). Change the comment's
claim to match whatever is pinned. A digest of the read document is not the fix: at v1 the reader migrates, so a v0
read-document digest stops meaning anything.

## Checks the brief asked for

- **Three spellings of `retired`** (four, with the partial one) read, build and digest alike under c14n-1
  (`simcore.core.digest.digest`). Probe output is in the W-S1 row. Key order inside `retired.recipes` doesn't change the
  digest either (`order True`).
- **The fire v0 goldens** are standalone. Each differs from its fire fixture only in the header (`diff`), and no test
  compares them with either the fixture or `data/`. They are non-empty and carry the standard header, and the README
  link resolves (`tests/fixtures/fire/README.md` exists). They are held to written values, but only some of them (the
  W-S2 residual).
- **`tests/fixtures/formats/schemas.txt`** changed only as the fold says:
  - `MapOf` caps went from 1024 to 256 for components, species and reactions.
  - `Amounts` caps went from 1024 to 32 for yields and for the recipe's components and loadings.
  - `retired.*` is capped at 256 (`MAX_ENTRIES`, written out).
  - `n`'s upper bound went from 100 to 10.
  - `_Tag` became `Choice(('derived','engineering','primary','secondhand'))`. It accepts the same words and refuses
    the same values with the same code (`unknown_kind`).
  - `yields` gained provenance (`reactions.provenance.yields.*`).
  - `retired`'s default changed (W-S1).
  - The units text changed: `J/kg reactant`, `kg/kg reactant`, `kg/m3 of bulk`.

  Nothing else moved: the `Element` cap of 118 is unchanged, and the material, rig, scene and action schemas are
  unchanged. `Field.units` is read only by the snapshot and by `fields.py`'s own table (whose `units` is
  `FieldSpec`'s, not `Field`'s), so the new units strings feed no machine reader.
- **Format changes at v0.** `git cat-file -e origin/main:src/simcore/core/chemistry.py` fails: `origin/main` (0a92ba0,
  the branch base) has no chemistry, recipe or world-limits format, and the shipped `chemistry.yaml` is empty. No
  committed v0 file outside this branch can be broken, so tightening the caps, `n ≤ 10` and the required citation on
  yields at v0 is acceptable. Probe `p2.py` confirms each is enforced with its code: `n = 10.5` → `out_of_range`, 33
  yields → `over_budget`, yields without provenance → `missing_field`. The fire fixture and the golden both carry the
  new `yields` provenance. Once this branch merges, v0 is frozen, and a further change needs a version bump.
- **`load_recipes` listing.** Code-point sort is kept (`sorted(names)` after `scandir`). The `.yaml`-only regex refuses
  `.yaml` alone and other suffixes. The total-bytes budget is checked before any file is read. No change in what a
  reader receives.

## New findings

### D-N1 (NIT). `src/simcore/core/chemistry.py::Chemistry._names_once`: a same-table collision is coded `name_in_two_namespaces`

Two components `wax_like` and `Wax_like` (or two species `vapour_like` and `Vapour_like`) are one name under
`entity_key`. Chemistry now refuses them with `name_in_two_namespaces` and the message "'Wax_like' is a component and
'component wax_like' is one name" (probe `p2.py`). The catalogue's rule for the same case inside one namespace (two
recipes) uses `name_taken`. So one defect gets two codes depending on which file holds it. The code is the
append-only, wire-visible classification, and `test_two_components_that_are_one_name_under_maxims_rule_are_refused`
pins the wrong one.

**Failure scenario:** 6c moves the refusal-class table into `refusals.py`. A content author or tool that branches on
the code (the catalogue's "rename one of the two" versus "a name is used in two namespaces") gets the cross-namespace
advice for two components that differ only in case. Fixing it later changes a pinned code.

**Fix (unverified):** in `_names_once`, raise `NAME_TAKEN` when `owners[key]` is in the same space, as
`fuel_catalogue._names_once` does, and update the test.

### D-N2 (NIT). `src/simcore/core/chemistry.py::duplicate_ids`: a retired name is compared exactly, not by Maxim's rule

`retired.components: {Wax_like: 8}` while `wax_like` is live with id 3 is **accepted** (probe `p2.py`). The exact
spelling, `wax_like: 8`, is refused. The fold made names "once … under Maxim's name rule" everywhere else in this
file, and the ledger's promise is that a retired name and id are never reused. Under `entity_key`, a live entry now
answers to the retired name.

**Failure scenario:** a recipe is retired as `Board_like` (id 9) and a new `board_like` is later authored with id 12.
Both are accepted, and an old replay's log names an object by the retired name, which Maxim now resolves to the new
recipe. This is low stakes until the first real retirement, which is the trigger.

**Fix (unverified):** compare `entity_key(name)` in `duplicate_ids`'s retired-versus-live check.

## Not findings (checked)

- The variant check moved from the catalogue to `Recipe.__post_init__`, and `_corners` now orders variants by name
  instead of by loading. The set of corners is the same, so only which violating corner is reported first can change.
  The message no longer echoes the corner's mapping. Nothing a reader receives changes.
- `lint_gates.py`: `Citation` moved from `schema.py` to `chemistry.py` rows, and the new `Variant` and recipe
  properties and `bulk_tolerance` are registered, which is consistent with the move.
- `fields.py`: the units column change for the reserved tables reaches `docs/generated/fields.md` only. Every cell
  reader still takes `cell_fields()`.
