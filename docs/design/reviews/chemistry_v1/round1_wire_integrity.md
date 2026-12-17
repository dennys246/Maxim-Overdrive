# Round 1, Wire integrity: `phase1/chemistry-v1` at 6d2edec (diff `origin/main...HEAD`, base 3d1f59f)

## Summary

No BLOCKER, no SHOULD-FIX, five NITs. I checked every producer and consumer of each contract the diff touches outside
the hunks: the loader, `inputs.build`, the game's `data.py`, the intent-log header, replay, the gate registry, the import
contracts and allowlist, the refusal vocabulary and its generated table, the schema snapshot, and the design text. Each
consumer still gets what it needs. The format bump is clean. v0 chemistry is refused by version with a reason, and its
golden stays committed and is tested. The v1 golden is held value by value. The two header goldens differ from main
only in the chemistry entry: version 0 → 1 and a new digest. I confirmed that with a word-level diff, so the commit 5
claim that all 14 tick records are unchanged is true. The two spellings a tagged default allows (`kind: formula`
written out or left out, `kind: constant` likewise) give one digest. Integer and float atom counts also give one digest.
I measured both. The NITs are: one design claim that isn't true yet on the shipped path (W1); the v0 recipe format
goldens, which no catalogue can now admit (W2); one stale docstring (W3); a second copy of the kind→depth mapping that
fails with `KeyError` when a kind is added (W4); and plan state that will be stale at merge (W5). Tests: 2,987 passed in
an export. The one failure, `test_every_shipped_data_file_is_at_its_formats_current_version`, comes from the export
having no git checkout (it runs `git ls-files`), not from the branch.

## Contract table

| Contract (owner) | Producers before → after | Consumers before → after | What each consumer gets, before → after |
|---|---|---|---|
| `CHEMISTRY` format, version 0 → 1 (fire_solid §5.1 table row; §4.2 for `cutoff`) | `data/materials/chemistry.yaml`, `tests/fixtures/fire/chemistry.yaml`, the v0 golden → the same files at v1, plus the new v1 golden; the v0 golden stays | `loaders.load_chemistry`, `inputs.build`, `data.chemistry` / `data.fuel_catalogue`, `test_replay` (the fire fixture swap), `test_inputs`, `test_formats`, `test_validation` | Before: a v0 doc. After: a v1 doc. A v0 doc is now `bad_version` with `_V0_REFUSED`'s reason (`Format.refused`, the same mechanism as scene and rig). The shipped file loads at v1 and is still empty apart from `cutoff` |
| `cutoff: {ambient_cap_c, margin_k, provenance}` (fire_solid §4.2, O179 R1) | new: the shipped file, the fixtures | `Chemistry._cuts_clear`, `FuelCatalogue._cuts_negligible`, `first_node_m`, `_balances_close` (all through `Cutoff.lowest_cut_k`) | New. No scene consumer yet: see W1 |
| `composition` (`kind: formula` by default / `mass_fractions` / `solved`) replaces the optional `formula`/`mass_fractions` pair (fire_solid §5.1, "Closure") | `fuel_closure.COMPOSITION`, read by both `COMPONENT` and `SPECIES` | `fuel_closure.elemental`, `atoms_close`, `fractions_sum`; `Component`, `Species`; tests | Before: an optional pair. After: one required tagged field. `Component.has_composition` is gone, and nothing outside the hunks read it (grep of src, scripts, tests, docs) |
| Thermal properties, RAMPs, transitions (fire_solid §4.1, fire_model §2.3) | new tables in `CHEMISTRY` | `Chemistry.property_at`, `_properties_resolve`, `_transitions_resolve`, `_melts_retained`, `largest_fractions`, `first_node_m`; 6.1 later | New. The quantity names (`conductivity`, `specific_heat`) and kinds (`melt`, `evaporation`, `constant`, `ramp`) appear only in the schema and its snapshot |
| `Component(…, *, composition, conductivity, specific_heat, emissivity, absorption_coefficient_per_m)`, `Species(…, *, composition)`, `Chemistry(…, *, cutoff, transitions, ramps)` | the constructors | `Chemistry.from_document` (the only caller in src), tests (`test_validation._fire_v1_chemistry`, `test_fuel_catalogue`) | A required keyword that is left out is a `TypeError`. Every caller passes them (grep for `Component(`, `Species(`, `Chemistry(`) |
| The field vocabulary moves from `chemistry` to `fuel_fields` (`ID`, `NAME`, `PROVENANCE`, `Amounts`, `Element`, `Citation`, `checked`, `sums_to_one`, `names_once`, `duplicate_ids`, `dangling`, `SUM_TOLERANCE`) | `chemistry.py` → `fuel_fields.py` | `fuel_catalogue`, `chemistry`, `fuel_closure`, tests | Imports updated everywhere in code (grep `from simcore.core.chemistry import`). One docstring still names the old home: W3 |
| `Recipe.stretch`, `Recipe.deepest_m`, `first_node_m`, `node_reach_m`, `largest_fractions` (fire_solid §1.2, §4.2) | new | `_nodes_reach`, `_cuts_negligible`; 6.1's node builder, per §1.2 | New. `deepest_m` copies the kind→dimension mapping again: W4 |
| Catalogue admission: `node_count`, `retention_cap`, `cutoff_truncates`, plus the chemistry-only `atom_balance`, `heat_balance` (fire_solid §5.1, §1.2, §4.2; fire_model §9.1 links to it) | `FuelCatalogue.__post_init__`, `Chemistry.__post_init__` | `inputs.build` (judges and drops the result), `data.fuel_catalogue` (no recipes), replay (rebuilds through `build`) | Fewer worlds are admitted. `RECIPE` stays v0, and its committed goldens are no longer admissible: W2 |
| `refusal.codes`, append-only (`docs/generated/refusals.md` §1; `contracts.md` threshold 8) | `refusals.RefusalCode`, `CLASSES` (five appended, all `load`) | the generated table (regenerated, matches), `test_refusals`, fire_solid §5.1 (names 7 gate codes, under the threshold of 8) | Five new codes, appended at the end, so no existing code moves. None reaches the wire, because each is `load`-stage only. Nothing in the client lists codes (grep `client/`) |
| Intent-log header `content[chemistry]` (boundaries §6.3) | `inputs._entry(CHEMISTRY, …)` | `tests/fixtures/formats/v0/intent_log_header.json`, `tests/fixtures/replay/v0/alley.log`, `replay` (`Identity.differences`) | `version` 0 → 1 and the digest `0bed06…` → `7559a8…`. Nothing else changed in either golden. A log recorded on main against this branch's documents is refused as `content_mismatch` naming `chemistry`, which is the designed behaviour |
| Gate registry (`scripts/gate_rows.py`) | — | `lint_gates.check_gates` | Rows moved to `fuel_fields`, and rows added for `fuel_closure` and the new accessors. Both new modules are in `GATE_MODULES` |
| Import contracts (`pyproject.toml`) and allowlist (`tests/_imports.py`) | — | import-linter, `test_input_allowlist` | `fuel_fields` and `fuel_closure` are forbidden to adapters, protocol, host and `adapters.sem`. The core gains `math.exp`, `numpy.abs`, `numpy.array`, `numpy.linalg.svd` and `numpy.linalg.LinAlgError`. The allowlist test passes |
| Schema snapshot `tests/fixtures/formats/schemas.txt` | regenerated | `test_formats`, `test_scene_v1` | Pass |

## Findings

### W1 NIT. docs/design/fire_solid.md §4.2, "The cutoff": "a scene above the cap is refused" is not yet true on the shipped path

Nothing in `scene.py` or `inputs.build` compares `scene.ambient_c` with `chemistry.cutoff.ambient_cap_c`. A scene
with `ambient_c: 30` builds with the shipped chemistry (cap 20 °C), and the header names both documents. Under O179 R1
that world is one whose cutoffs, at 298.15 K, would never fire. The handover is tracked: O179 gives the refusal to
"whichever of chemistry v1 and 6.0b merges second", and `docs/plans/next_steps/6_0b_fuel_objects.md` lines 51–53
carries it, with a test, for the case where this branch merges first. 6.1, the first reader of cutoffs, waits for
6.0b. So the gap closes before anything reads it, and this is a NIT. Failure scenario: 6.0b's brief is rewritten or its
scene bump is dropped, and §4.2's present-tense sentence keeps a reviewer from noticing that nothing refuses. Fix
(unverified): none needed if the PR description names 6.0b as the owner of the refusal. A design statement of contract
in the present tense is the norm here.

### W2 NIT. tests/fixtures/formats/v0/recipe.yaml, recipe_rod.yaml: the `RECIPE` v0 goldens can no longer be admitted by any catalogue, and the format didn't move

`RECIPE` stays at version 0, but `FuelCatalogue` now refuses recipes it admitted on main. I ran both v0 recipe goldens
through `FuelCatalogue` with the v1 chemistry golden, the shipped materials and the world limits, in an export:

```
recipe.yaml refused: node_count … 12 nodes from 0.000235702 m at stretch 1.2 reach 0.00932921 m, its deepest slab 0.05 m
recipe_rod.yaml refused: node_count … 12 nodes from 0.000320256 m at stretch 1.2 reach 0.0126759 m, its deepest rod 0.02 m
```

Commit 4 moves `tests/fixtures/fire/recipes/` to stretch 1.5 and says "the fixtures were under-noded", but it doesn't
mention these two goldens, which stay at 1.2. `test_the_committed_fire_v0_files_still_load` still passes, because it
reads them only with `Recipe`. Nobody is harmed today: no recipe ships (`data/` has none), and every pre-branch world
needed a v0 chemistry, which is now refused, so no old world can be rebuilt either way. The judgement is cross-file
(α comes from the chemistry), so the chemistry bump can fairly be said to carry it. Failure scenario: a later reader
treats the v0 recipe goldens as "valid v0 recipes" (a migration test, content tooling in step 8) and finds the
catalogue refuses them, with nothing on record saying the acceptance rule changed under an unchanged version. Fix
(unverified): say in the PR, or in fire_solid §5.1's recipe row, that the catalogue's rules (`node_count`,
`retention_cap`, `cutoff_truncates`) arrived with chemistry v1 and that the v0 recipe goldens are reader-only fixtures.
Or add one assertion that they are refused as `node_count` against the v1 chemistry, so the change is visible
rather than silent.

### W3 NIT. src/simcore/core/schema.py::Field: the docstring names `chemistry.PROVENANCE`, which moved

Line 324: "the format that cites values owns that record (``chemistry.PROVENANCE``)". `PROVENANCE` is now defined in
`simcore.core.fuel_fields`. `chemistry` only imports it and doesn't re-export it, because its `__all__` and
imports aren't a public alias. Failure scenario: a reader follows the docstring to `chemistry.py` and finds an import,
not the definition. Fix (unverified, one word): `fuel_fields.PROVENANCE`.

### W4 NIT. src/simcore/core/fuel_catalogue.py::Recipe.deepest_m: a second copy of the kind→dimension mapping, which raises `KeyError` on a new kind

`deepest_m` hard-codes `{"rod": "radius_m", "slab": "thickness_m"}`. `_within_limits` already hard-codes the other
dimension per kind (`radius_m` if rod, else `width_m`), and `KINDS` is the schema that owns the kinds. The comment
beside `SEGMENT_CLASS` says "6.2's bed adds its own kinds". Failure scenario: 6.2 adds a kind to `KINDS` and
`_within_limits` but not here. `FuelCatalogue(...)` then raises a bare `KeyError` from `deepest_m` instead of a
`Refused`, which breaks fire_model §9.1's "every refusal raises the gate's one exception type" and turns
`inputs.build` into a crash. Fix (unverified): keep each kind's depth and across dimensions beside `KINDS`, one
table that both `_within_limits` and `deepest_m` read.

### W5 NIT. docs/plans/checklists.md, "Step 6" (6.0a paragraph); docs/roadmap.md row "Chem v1": state goes stale at merge

The checklist still says "the four files at v0" and "Open, before 6.1: chemistry v1 (transitions, RAMPs, …, the check
that a recipe's node count covers its thickest admitted part)". The brief lists both files as this step's to update
as state. Failure scenario: after merge, 6.1's session reads chemistry v1 as still open. Fix (unverified): update
both as state in the hand-off commit, or note that they are updated at merge.

## What I checked

- Every reader of `CHEMISTRY`, `Chemistry`, `Component`, `Species` and `FuelCatalogue` in `src/`, `scripts/` and
  `tests/` (grep), including `inputs.build`, `loaders.load_chemistry`, `data.chemistry` / `data.fuel_catalogue`,
  `test_replay`'s chemistry swap and `test_inputs`.
- The removed names (`Component.has_composition`, `RATE_FLOOR_PER_S`, the `formula`/`mass_fractions` keys) have no
  readers left outside review records and research notes. Research documents still quote 10⁻⁹ s⁻¹ as history, which
  is fine.
- The header and replay goldens: a word-level diff shows only the chemistry entry changes. Replay of an older log is
  refused with `content_mismatch`. `INTENT_LOG` stays v0, which is correct, since its shape didn't change.
- Digest normalisation: a probe in an export. Explicit and defaulted `kind` tags digest alike, and so do integer and
  float atom counts.
- The v0 recipe goldens against the v1 catalogue (W2, measured).
- `refusals.md` §1 and the table match `refusals.py`. The new codes are appended at the end. fire_solid §5.1 names 7
  codes, under `contracts.md`'s threshold of 8.
- The design claims against the code: fire_solid §1.2 (α at T∞,max + δ, components and loadings), §4.2 (2.87×10⁻⁵,
  0.05 K, c̄), §5.1 Closure (3×10⁻¹², κ·10⁻¹²·max|ΔH|), and fire_model §9.1 (the `LinAlgError` re-raised, bad
  kinetics edges). All match, except W1. Word counts: fire_solid 5,931 against main's 5,957; fire_model 5,417 against
  5,426. Neither grew. The `PMMA1` k value in the known gap reproduces (5.81e5·e^(−71300/(R·293.15)) ≈ 1.15e-7).
- Test run in an export (`git archive HEAD`, imports confirmed from the export): `test_chemistry`,
  `test_fuel_catalogue`, `test_validation`, `test_formats`, `test_inputs`, `test_intent_log`, `test_refusals`,
  `test_replay`, `test_input_allowlist`. 2,987 passed and 1 failed. The failure is
  `test_every_shipped_data_file_is_at_its_formats_current_version`, because `git ls-files` has no repository in the
  export. It is not a branch defect.
- For the Determinism lens, not a finding here: `heats_close` decides admission through LAPACK's SVD, and
  `inputs.build` re-judges the catalogue on replay. A set whose residual sits near the 50 J/kg tolerance could be
  admitted on one machine and refused on another. The fixtures sit far from the tolerance.
