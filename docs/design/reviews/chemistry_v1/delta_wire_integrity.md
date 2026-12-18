# Delta round 1, Wire integrity: `phase1/chemistry-v1` fold `8f0f176..b5b1a64`

## Summary

Round-1 statuses: W1 fixed, W2 fixed, W3 fixed, W4 fixed (one residual, below), W5 fixed for the checklist, with the
roadmap row deferred to merge. New findings: 0 BLOCKER, 1 SHOULD-FIX, 2 NIT.

The format edit holds up. Chemistry v1 is edited in place: `heat_reference_k` is now required on reactions, and
`specific_heat` (a constant or a RAMP) is required on species. That is legitimate, because v1 has never reached main
(`origin/main:data/materials/chemistry.yaml` is `version: 0`, and `tests/fixtures/formats/v1/` there has no
chemistry). The shipped file is empty, so its digest doesn't move. I computed it in an export from the file as
`CHEMISTRY` reads it: `sha256/c14n-1:7559a8cc…8f64`. That equals the chemistry entry in
`tests/fixtures/formats/v0/intent_log_header.json` and in every header of `tests/fixtures/replay/v0/alley.log`. No
golden digest names the fire fixture (`b0794f…`) or the v1 golden (`29370f…`), so editing them breaks no recorded
log. Every importer of the moved names has been updated, and none of the old names survives outside review records.
The gate registry, the import contracts and the allowlist follow the split.

The one real defect is in the decision record. O190's title, which the generated decisions index quotes, still says "the
heat bound is per residue". The record's own R5 reversed that the same day, and so did the code.

Tests in an export (imports confirmed from the export): `test_chemistry`, `test_fuel_catalogue`, `test_validation`,
`test_formats`, `test_inputs`, `test_intent_log`, `test_replay`, `test_input_allowlist` and `test_refusals`. 3,119
passed and 1 failed. The failure is `test_every_shipped_data_file_is_at_its_formats_current_version`, which runs
`git ls-files` and the export has no repository. It failed the same way in round 1 and is not a branch defect.
`scripts/lint_standards.py --base 3d1f59f` passes on the worktree with 0 findings, which covers gates, contracts,
records, markers and sizes.

## Status of round 1's findings (set from the tree at b5b1a64)

| Finding | Status | Evidence |
|---|---|---|
| W1 (§4.2 said a warmer scene "is refused") | **fixed** | §4.2 now reads "6.0b refuses a warmer scene". `docs/plans/next_steps/6_0b_fuel_objects.md:52` still carries the refusal and its test. |
| W2 (v0 recipe goldens no longer admissible) | **fixed** | `tests/test_fuel_catalogue.py::test_the_v0_recipe_goldens_load_but_no_catalogue_admits_them` asserts `node_count` against the v1 fixture chemistry, so the change in acceptance is visible. Passes. |
| W3 (`schema.Field` docstring) | **fixed** | Now names `fuel_fields.PROVENANCE`. |
| W4 (`deepest_m`'s second kind→depth mapping) | **fixed** | `fuel_catalogue.DEPTH` sits beside `KINDS`. `test_fuel_catalogue.py:787-790` holds that every `KINDS` field has a row and that the row names a field of that kind, so the `KeyError` scenario is caught at test time. Residual, not reopened: `_within_limits` still hard-codes the *across* dimension (`radius_m` if rod, else `width_m`). A new kind without `width_m` would raise a bare `KeyError` there too. That code predates round 1 and is outside W4's scenario. Trigger: 6.2 adding a kind. |
| W5 (plan state stale at merge) | **fixed** (checklist) / **deferred** (roadmap) | `docs/plans/checklists.md:412-416` records chemistry v1 as built. The roadmap's "Chem v1" row (`docs/roadmap.md:127`) still reads as future. The README defers it: "the roadmap's rows move at merge". Trigger: the merge commit. If nobody moves the row then, 6.1's session sees an open prerequisite. |

## Contract table (the fold only)

| Contract (owner) | Producers before → after | Consumers before → after | What each consumer gets, before → after |
|---|---|---|---|
| `CHEMISTRY` v1, `reactions.*.heat_reference_k` (required, KELVIN, cited) (fire_solid §5.1 "Closure"; O190 R4) | new in `chemistry.REACTION`, `Reaction(…, *, heat_reference_k)` (required kw-only) | `_balances_close` → `Move.t_k` → `heats_close`. Constructor callers: `from_document` and tests only (grep: no scripts or tools build a `Reaction`) | A v1 reaction without it is refused by the schema. Fixtures and the v1 golden add it with provenance. Snapshot rows added. |
| `CHEMISTRY` v1, `species.*.specific_heat` (required, a constant or a RAMP of `specific_heat`) (§5.1; O190 R4) | `SPECIES` gains `thermal_property("specific_heat")` | `Chemistry.sensible_j_kg`, `property_at`, `_properties_resolve` (a species' RAMP must exist and be `specific_heat`) | New. The fixture's `vapour_like` uses a RAMP so the schema walk reaches it. Tests refuse a missing RAMP and a conductivity RAMP. |
| `specific_heat` constant floor: `lo>0` → `lo=100` closed (Trust T3 / P9) | `fuel_thermal.QUANTITIES` | components and species constants, and RAMP points (T4: every point held to its quantity's bounds) | Values in (0, 100) are now refused. No shipped data is affected (the file is empty). The bound copies `materials.py:34`'s literal: DW2. |
| Shipped `data/materials/chemistry.yaml` digest (boundaries §6.3) | unchanged file | header golden, `alley.log`, `Identity.differences` | `7559a8…` recomputed under the edited schema: unchanged. The goldens still match. |
| v1 golden `tests/fixtures/formats/v1/chemistry.yaml` and `tests/fixtures/fire/chemistry.yaml` | edited in place (unreleased v1) | `test_validation` (value by value), `test_formats`, `test_replay`'s fire swap, `test_inputs` | Both load. No committed log names their digests (grep for both). |
| Schema snapshot `tests/fixtures/formats/schemas.txt` | regenerated | `test_formats` | Shows the 3 changes above. Passes. |
| Module moves: `Ramp`, `RAMP`, `RampPoints`, `thermal_property`, `QUANTITIES`, `MAX_RAMP_POINTS` → `fuel_thermal`; `COMPOSITION`, `elemental`, `fractions_sum`, `ATOMIC_WEIGHTS` → `fuel_composition`; `largest_fractions` → `fuel_feeds.Feeds.largest`; `SURFACE_T_HALF_DIGIT_K`, `KELVIN`, `AUTHORED_RELATIVE_ERROR` → `fuel_fields` | as listed | `chemistry`, `fuel_catalogue`, `fuel_closure`, `inputs`, `loaders`, `maxim_overdrive.data`, tests | Every importer is updated. A grep of `src/`, `scripts/`, `tests/` and `docs/` (excluding `reviews/`) finds no old name and no docs citation of a module path. |
| `Move(…, t_k)` (new required field); `heats_close(moves, tol, sensible)` (new required argument) | `fuel_closure` | `chemistry._balances_close` (the only src caller), `test_chemistry` | A call that leaves either out is a `TypeError`. Every caller passes them. |
| `Chemistry.property_at` now reads species; new `Chemistry.sensible_j_kg` | `chemistry` | `_balances_close`, `_cuts_negligible` (components only), `_melts_retained`, tests | `property_at(species, "conductivity")` raises a bare `KeyError`. The only callers in src pass `"specific_heat"` or components (gate row "no input", a validated accessor). Not a finding today. 6.1 reads it for components. |
| `FuelCatalogue.feeds`, `Feeds.{of, largest, liquids_reached}` | `fuel_feeds` | `_cuts_negligible`, `_melts_retained` | `largest` returns component names only (pools are built from `components`), so `_truncated`'s `c[n]` cannot miss. |
| Gate registry (`scripts/gate_rows.py`) | rows moved | `lint_gates.check_gates` | The three new modules are in `GATE_MODULES`. Rows are moved and added. The lint passes. |
| Import contracts (`pyproject.toml`) and the core's allowlist (`tests/_imports.py`) | the 3 new modules are forbidden to adapters, protocol and host, and to `adapters.sem`; `numpy.linalg.norm` and `numpy.sum` are added | import-linter, `test_input_allowlist` | Passes. |
| Decision O190 (`decisions/boundaries/O190-…`), `boundaries.md`, `decisions_index.md` | new record, regenerated indexes | sessions and `lint_ids` | The title contradicts R5: DW1. `origin/main` has O188 and no O190, so the id is free today. The index conflict at merge is the intended detector. |
| Known gaps (3 new) and `docs/known_gaps.md` | new records, regenerated | `lint_records` | They regenerate cleanly (lint PASS). One restates §4.2's bound in its pre-P2 form: DW3. |
| Claims: fire_solid §4.2 and §5.1, `checklists.md`, docstrings | edited | readers | §4.2's formula (`Σw^min(n,1)·k·t`, per object) matches `_truncated`. §5.1's 6×10⁻⁷ matches `ATOM_TOLERANCE/AUTHORED_RELATIVE_ERROR`. The Kirchhoff text matches `_carried` and `_balances_close`. 5,956 words against main's 5,957. |

No contract is stated twice except DW2's literal and DW3's restatement.

## New findings

### DW1 SHOULD-FIX. docs/design/decisions/boundaries/O190-chemistry-v1-review-rulings.md::title: the record's title states the ruling it reverses

The title is "…, the heat bound is per residue (owner, …)". R5 in the same record says the bound "stays per kilogram of
the object" and that the per-remainder ruling was "Reversed the same day". The code follows R5
(`fuel_catalogue._truncated`'s docstring cites "per kilogram of the object (O190 R5)"). The title is copied into
`docs/generated/decisions_index.md:224`, and the review README's line 32 repeats it ("P3's bound is per residue"). The
record is the owner's ruling, and the index is how other sessions find it. Failure scenario: 6.1's session, or the
Physics delta reader, scans the decisions index for the truncation bound, reads "per residue", and either builds 6.1's
check per remainder (refusing MaCFP's `PMMA1` at every legal cutoff, per the known gap's own numbers) or files a
finding that the code disagrees with O190. Fix (unverified): retitle to "…the heat bound is per kilogram of the
object…", rerun `scripts/records.py index`, and correct README line 32. Mark the title edit as the author's. The ruling
itself is unchanged.

### DW2 NIT. src/simcore/core/fuel_thermal.py::QUANTITIES: the specific-heat floor copies the material table's literal instead of reading it

The comment says the floor is "the material table's (100 J/(kg K))", but the bound is a second literal,
`Real(lo=100.0, hi=1e5)`. The owner is `materials.py:34`, `Field("specific_heat_j_kgk", Real(lo=100.0, hi=1e5))`. The
two schemas now share a contract (fire's c must not fall below what the cell solver accepts) held by two numbers.
Failure scenario: a later change to the material table's floor (for an aerogel, say) leaves chemistry's floor behind.
`schemas.txt` would show only one line changing, and the comment would then state something false. Fix (unverified):
name the bound once (for example `materials.SPECIFIC_HEAT`) and use it in both, or drop "the material table's" from
the comment if the two floors are meant to be independent.

### DW3 NIT. docs/known_gaps/cutoff-heat-bound-is-per-kilogram-of-the-object.md: restates §4.2's bound without P2's exponent

It says §4.2 holds "Σ w·k(T_cut)·t·|ΔH| over c̄". §4.2 and `_truncated` use `w^min(n,1)`. That is a stale second copy
of a contract that has one owner. Failure scenario: a reader checks the gap's 0.024 K figure against the formula as
written for an n < 1 reaction and gets a different number. Fix (unverified): cite §4.2 rather than restating the sum,
or write `w^min(n,1)`.

## What I checked

- The fold's four commits and their messages, against the tree. The README's fold account, against each W status.
- The shipped chemistry digest, recomputed in an export under the edited schema
  (`wire_probes/digest_probe.py`), against both header goldens. A grep for the fixture and v1-golden digests in the
  tree found none.
- That `origin/main` has no chemistry v1, so editing v1 in place breaks no released fixture. The v0 chemistry golden
  and its refusal are untouched by the fold.
- Every old public name from the split, by grep across `src/`, `scripts/`, `tests/` and `docs/`, and every importer
  of the new modules.
- `Move`, `heats_close`, `Reaction` and `Species` callers, by grep.
- `Feeds.largest`'s key set against `_truncated`'s `c` map. `property_at` and `sensible_j_kg` callers.
- `gate_rows.py`, the `pyproject.toml` contracts and `tests/_imports.py`.
  `lint_standards.py --base 3d1f59f`: PASS.
- O190, its two indexes and `origin/main`'s decision ids. The three known gaps and `known_gaps.md`.
- The word-diff of fire_solid §4.2 and §5.1 against `_truncated`, `_solved` and `_balances_close`. Word count
  5,956 against 5,957.
- The W4 test and DEPTH. The W2 test. Checklist and roadmap state.
- Tests: 3,119 passed and 1 failed (git-in-export only), as above.
