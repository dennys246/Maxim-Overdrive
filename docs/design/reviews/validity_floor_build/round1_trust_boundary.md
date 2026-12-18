# Trust boundary review, round 1 (validity floor build, 4b4880b)

Reader: Trust boundary lens. Export of `4b4880b` at `<export>`, diff `git diff origin/main..4b4880b`. Every probe ran
from `<export>` as `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:. <venv>/bin/python ...`; probe scripts are under
`<export>/_probe/` (not committed). The machine's load average was 49 to 60 during the timing runs.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 2 NIT.

## Findings

### T1 (SHOULD-FIX) `docs/known_gaps/fuel-catalogue-load-time-inside-the-file-budgets.md` (body), measuring `fuel_catalogue::_melts_retained`

**Defect.** The brief (item 6) asks for this gap to be "re-measured at the budgets' worst case or given a trigger to
re-measure". The rewritten body measures Trust DT2's dense case (256 components, 7,168 reaction edges, no
transitions) and reports 0.010 to 0.051 s per recipe and 2 to 12 minutes for a full 16 MiB directory. DT2 was the
worst case for the removed `Feeds.largest`, whose cost scaled with reaction edges. It is not the worst case for the
per-corner work that remains. With the bound gone, almost all the per-corner cost is in the retention cap:
`_melts_retained` calls `_liquid_density` for every loading at every corner, and `_liquid_density` takes
`min(density[n] for n in feeds.liquids_reached(name))` afresh each time. That cost scales with loadings × corners ×
liquids reached. DT2 has no melts, so `liquids_reached` is empty and this term costs almost nothing.

**Failure scenario (input).** A chemistry inside the file budgets with 1 skeleton component, 32 loading components
`l000..l031` that each react to a hub `h000`, the hub reacting to 3 sub-hubs, and each sub-hub feeding 32 of 96 melt
solids `m000..m095`, each melting to its liquid `q000..q095` (229 components, latent heat 2e5, all pure C, heat 0).
One recipe holds all 32 loadings, with 8 variants (256 corners). Every loading reaches 96 liquids. Each recipe is
1,470 bytes in flow style, so 16 MiB holds about 11,400 of them.

**What I ran.** `<export>/_probe/melts.py 96`, (t(9 recipes) − t(1)) / 8, best of 3, run twice: **0.196 and 0.107 s
per recipe**, so **about 20 to 37 minutes** for a full directory. The gap's own probe (README, `probe.marginal(3)`),
run in the same minutes, gave 0.0043 and 0.0034 s per recipe for DT2. That makes the uncovered shape 25 to 55 times
DT2, and 2 to 20 times the gap's upper figure. cProfile of the 9-recipe build: 4.59 of 4.66 s in `_melts_retained`,
4.37 s of it in `_liquid_density` (73,728 calls, 7.15 M generator steps in its `min`). `_loadings_fit` took 0.064 s.

**Consequence.** The gap's headline ("can take minutes") still holds, but its numbers understate the bound by about 3×
at the top end. The "against about 89 before" comparison has no worst-case counterpart. This is not a regression of
this branch: the retention cap is unchanged, and on `main` the same shape costs at least as much. The defect is that
the rewritten record claims a worst case it didn't measure, which the brief and "report results exactly" both
forbid.

**Fix (unverified).** Re-measure with a liquids-heavy shape such as the one above, and state which check dominates. If
a worst case can't be claimed, write the trigger to re-measure instead, as the brief allows. Whether to cache each
component's liquid density once per catalogue is the author's design call. It is not proposed here.

### T2 (NIT) `tests/test_chemistry.py` (module docstring; comment above `_CHEM_NEAR`; `test_the_catalogue_builds_or_refuses_any_edit_of_good_recipes_never_crashes`)

**Defect.** Three comments still claim that the fuzz reaches checks this branch removed:
- line 2 of the module docstring lists "the truncation bound in temperature" among the things the module tests;
- the comment above `_CHEM_NEAR` says the chemistry edits reach "the cutoff bounds and node sizes";
- the catalogue fuzz's comment lists "cutoffs" among "the catalogue's own checks".

None of them makes an assertion vacuous, since the tests assert only "coded refusal or built". But a reader who
trusts these comments believes a fuzz still covers a check that is gone. In the same run, the catalogue fuzz produced
no `retention_cap` event in 300 examples, although its comment names "retention". That predates this branch, since
the retention cap runs before the removed check, so it is an observation, not part of this finding.

**What I ran.** `pytest tests/test_chemistry.py -k never_crashes --hypothesis-show-statistics`. Catalogue fuzz events:
out_of_range 43%, built 22%, joint_loading 9%, variant_bounds 7%, node_count 4%, duplicate_id 2%, and no
retention_cap. Fix (unverified): reword the three comments.

### T3 (NIT) `src/simcore/core/chemistry.py::Reaction.rate_per_s`

**Defect.** The rewritten docstring promises "exactly 0 below" the floor, but `rate_per_s(nan)` returns `nan`, since
`nan < t_valid_k` is False. This predates the branch (`t_cut_k` behaved the same way). Nothing in `src/` calls the
method yet, and its gate row is "no input", so no input reaches it today.

**What I ran.** `<export>/_probe/rate.py` prints `nan T: nan`.

**Trigger:** 6.1, when the solid first calls `rate_per_s`. Either its caller guarantees a finite temperature (and a test
says so), or the method refuses a non-finite one.

## What I checked and found sound

- **The v2 reader's rejection paths all refuse with a code. None crashes** (`<export>/_probe/p1.py`):
  - `t_valid_k` = 0.0, −1.0 or 10001.0: `out_of_range`. 1e4 builds (the upper bound is inclusive). inf, nan, `True`,
    `"400"` and `None`: `not_finite`.
  - 298.14 (below T∞,max + δ): `out_of_range` with `field="t_valid_k"`. 298.15 builds.
  - A missing `t_valid_k`, or a missing provenance entry for it: `missing_field`, field `t_valid_k`. A `memory` tag:
    `unknown_kind`.
- **Versions.** Version 0 or 1 gives `bad_version` with its stated reason; v1's reason names the floor, not the old key.
  3, −1, 1.0, `True` and `"2"` give `bad_version`. The committed v1 and v0 goldens are refused by version.
- **Hand-edited documents.** The v1 golden with its version line edited to 2 gives `unknown_field` ("unknown key(s)
  ['t_cut_k']; it takes [... 't_valid_k' ...]"), so the message itself points at the rename. A v2 document holding both
  keys gives `unknown_field`, and so does one whose provenance alone also cites `t_cut_k`. The v0 golden edited to
  version 2 gives `missing_field`. `field` is None on the unknown-key refusal by design: the key is input.
- **What the removed bounds admitted, and whether it can hurt.** The bounds refused a recipe whose reactions had a large
  k(T_cut)·t (for example A = 1e40, E = 0). Such a chemistry now builds. `rate_per_s` is finite over the schema's corners
  (A in {5e-324, 1e-300, 1, 1e40}, E in {0, 1e-300, 1, 1e7}, n in {0, 10}, floor in {298.15, 1e4}) at T in {floor,
  nextafter(floor), 1e4, 1e300, inf, max double}. With E ≥ 0 and T > 0, the exponent is ≤ 0, so k ≤ A ≤ 1e40. Nothing in
  `src/` reads a rate yet, so no later stage consumes an admitted value. A stiff rate above the floor is the 6.1 solid's
  concern, and the old bound never limited rates above T_cut either.
- **Load work.** Removing `_cuts_negligible` and `Feeds.largest` removes work and adds none. The DT2 marginal cost I
  measured (0.003 to 0.004 s) is below the gap's 0.010 to 0.051 s; the gap's DT2 figure is conservative. T1 is only
  about the case it leaves out.
- **Guards.** `rate_per_s` and `_floors_clear`'s comparisons are each held by a test. I made four mutations: `<` to
  `<=` in the rate, the rate's comparison moved one float down, `<` to `<=` in the floor rule, and the floor rule
  loosened by 0.01 K. Each turned one test red.
- **Fuzz reach.**
  - Both property tests still draw paths from the fixture, so they include `t_valid_k` automatically.
  - I wrapped `_floors_clear` to count calls. The catalogue fuzz reached the floor refusal 8 times in 300 examples, and
    the chemistry fuzz 0 times in 222 builds. The parametrized floor test covers that path exactly.
  - No test or strategy still names `t_cut_k`, `lowest_cut_k`, `TRUNCATION_*` or `Feeds.largest`, except the v1
    refusal test's comment, which is historical and correct.
- **Gate registry.** The `chemistry.py` row moved to `Cutoff.lowest_floor_k`, and the `Feeds.largest` row is gone.
  `lint_gates.check_gates` over the export's `src/`, `scripts/` and `tests/` returned `[]`. Every public callable in
  `chemistry.py`, `fuel_feeds.py` and `fuel_catalogue.py` has a row, and no row names a removed callable.
- **Refusal codes.** `cutoff_truncates` stays in the enum, classed `RETIRED` with a stage list. `docs/generated/refusals.md`
  shows it "retired", and the contract's code list is unchanged. The new test holds the retired set to
  `{cutoff_truncates}` with no producer in `src/`.
- **Tests.** `tests/test_chemistry.py`, `tests/test_fuel_catalogue.py` and `tests/test_refusals.py`: 222 passed.
