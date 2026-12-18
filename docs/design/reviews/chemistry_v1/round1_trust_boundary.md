# Round 1, Trust boundary lens: phase1/chemistry-v1 at 6d2edec (diff origin/main 3d1f59f...HEAD)

Reader: Trust boundary. I ran probes and fixes in my own export (`<scratchpad>/review1/trust_export`, plus a patched
copy `<scratchpad>/review1/trust_fix`); the worktree was never touched (`git status` clean afterwards). Probes are in
`<scratchpad>/review1/trust_probes/`.

## Summary

**1 BLOCKER, 5 SHOULD-FIX, 1 NIT.**

- T1 BLOCKER. `fuel_closure.py::_solved`: a tiny yield makes a solved composition ±inf or ±1e187. The loader then
  either crashes with an uncoded `ValueError` from `math.fsum`, or builds with a composition that is physically
  nonsense. The branch's own claims ("never crashes", "refuses a solved composition with a negative element") are
  false.
- T2 SHOULD-FIX. `fuel_catalogue.py::largest_fractions` / `_cuts_negligible`: the feed graph is rebuilt at every
  corner, so one 8-variant recipe over a 256-entry chemistry takes 2.7 s. The 16 MiB recipe budget holds about 13.7k
  such recipes, about 10 hours of loading.
- T3 SHOULD-FIX. `chemistry.py::_property` (specific heat): any c in (0, 1e5] is admitted, so `first_node_m` returns
  `inf` and the catalogue accepts it.
- T4 SHOULD-FIX. `chemistry.py::RAMP`: a RAMP's values are bounded at 1e5 for both quantities, so a conductivity RAMP
  admits 100 times what a constant conductivity may hold.
- T5 SHOULD-FIX. `fuel_catalogue.py::largest_fractions`: a melt's run-back (liquid to solid, which `TRANSITION`'s
  comment says happens) is not a feed, so the truncation bound can underestimate a component's share by 6x.
- T6 SHOULD-FIX. Tests: no never-crash property test reaches the recipe gate or `FuelCatalogue`, and the chemistry
  Hypothesis test never varies yields in its closed mode, so T1 is out of its reach.
- T7 NIT. `fuel_closure.py::Move.coefficients` is rebuilt on every access (about 371k rebuilds in `heats_close` at
  512 moves). The atom-balance message says "both" for three or more solved names.

What holds: every new module is at 100% line and branch coverage under `test_chemistry.py`, `test_fuel_catalogue.py`
and `test_formats.py` (measured). Every refusal on the normal paths carries a code. The SVD path cannot produce NaN
from finite input: every row holds a -1, so s[0] ≥ 1, and the kept singular values are bounded away from 0. The
atom fixpoint terminates and costs about 1.5 s at the 512-move maximum. `node_reach_m` overflows to `inf` and never
raises, and stretch 10 over 256 nodes reaches 1.1e252. Element symbols and counts are bounded (bools, negatives and
10**400 are refused, with codes).

## Findings

### T1 BLOCKER. src/simcore/core/fuel_closure.py::_solved: a tiny yield gives a solved composition of ±inf or ±1e187, which crashes the loader uncoded or is admitted

`_solved` divides by the solved name's coefficient (`-rest / coefficients[name]`) and holds each element only to
`-ATOM_TOLERANCE / abs(coefficient)`. Both scale with 1/coefficient, and a yield may be any float in (0, 1],
subnormals included. Nothing checks that a solved composition is finite or sums to 1.

Failure scenarios (`trust_probes/t1.py`, YAML-round-tripped documents through `CHEMISTRY.read` and
`Chemistry.from_document`):

1. Components `a_c {C:1}`, `a_h {H:1}`, `q {C:1,H:1}`, `x: solved`, `y: solved`; species `s_h {H:1}`, `s_c {C:1}`;
   reactions `r_x: a_c -> {s_h: 1.0, x: 5e-324}`, `r_y: a_h -> {s_c: 1.0, y: 5e-324}`, `aa: q -> {x: 0.5, y: 0.5}`.
   Yields sum to 1 within 1e-12. x solves to `{C: inf, H: -inf}`, and the negativity bound is itself `-inf`, so it
   passes. `_closes(aa)` runs first and raises **`ValueError: -inf + inf in fsum`**, with no code.
   `test_the_chemistry_loader_builds_or_refuses_any_edit_of_a_good_file_never_crashes` says outright that a plain
   ValueError fails the contract. The commit message's "the loader builds or refuses, never crashes" is false.
2. `a {C:1}` -> `{s: 1.0, x: 1e-200}`, with s `{C: 1-1e-13, H: 1e-13}`. This **builds**, with
   x = `{C: 1.0003e187, H: -1.0e187}`, a composition whose sum is 3e183 and which holds a hugely negative element. The
   module docstring and commit 3 both say this case is refused. Another reviewer's probe in `review1/probes/p1.py`
   reaches the same case with y = 1e-13 (sum 1.00087).

Fix (verified in `trust_fix`): at the end of `_solved`, refuse with `atom_balance` when any element is non-finite or
below `-ATOM_TOLERANCE` (absolute, not divided by the coefficient). Then refuse when the composition's `fsum` (taken
only once every element is finite) is more than `ATOM_TOLERANCE` from 1. That makes a solve through a tiny
coefficient a refusal, because it is ill-conditioned, instead of widening the tolerance to match. With this patch both
probes refuse with `atom_balance`, and `test_chemistry.py`, `test_fuel_catalogue.py` and `test_formats.py` pass (2,547
tests, the Hypothesis test included). Whether the absolute floor is the right derivation is the author's call; the
1/coefficient widening is the defect. Ship a red-first test with both inputs.

### T2 SHOULD-FIX. src/simcore/core/fuel_catalogue.py::largest_fractions (via _cuts_negligible): super-linear load time within the budgets

`_cuts_negligible` calls `largest_fractions` at each of up to 2**8 corners per recipe. Each call rebuilds `feeds`,
which costs components × reactions (it re-sorts `chemistry.reactions` for every component), and runs `_fed_first`,
which costs components². Neither depends on the corner. This check is new on this branch: main has no
`_cuts_negligible`.

Failure scenario (`trust_probes/t3.py`, `t3t.py`): a chemistry of 256 pure-C components chained by 255 reactions
(builds in 0.2 s), and recipes with 8 variants over 8 loadings at 1,225 bytes each. **2.7 s per recipe** unprofiled,
and 4 to 15 s while the machine was loaded. `MAX_FILE_BYTES` (16 MiB, the recipe directory's total) holds about
13,700 such recipes, about 10 hours of loading. Even 100 recipes take 4.5 minutes. That is a hang at world build
inside every stated budget (boundaries §5.4: budgets bound the work before it is done).

Fix (verified in `trust_fix`): build the feed graph and its `_fed_first` order once per catalogue and pass them to
the per-corner computation. The result is 0.11 s per recipe (25x), and both suites pass. That still leaves recipes ×
corners × components at about 25 minutes when the directory is full. Bounding it needs a stated work budget (for
example on recipes × 2**variants) or restricting `start` and `c_bar` to the components a recipe can reach. That is a
contract decision, so it is flagged for the owner.

### T3 SHOULD-FIX. src/simcore/core/chemistry.py::_property (specific_heat): c in (0, 1e5] admits a non-finite first node

A constant specific heat is `Real(lo=0.0, lo_open=True)`, and so is a RAMP value. The material table's own floor is
100 J/(kg K) (`materials.py`). `first_node_m` is sqrt(k / (rho c) × 1 s).

Failure scenario (`trust_probes/t4.py`): one component with `specific_heat: {value: 5e-324}` and all heats 0. The
chemistry builds, and `FuelCatalogue` builds with a slab recipe, while **`first_node_m` returns `inf`**. `_nodes_reach`
passes it, because `inf < depth` is false. At c = 1e-300 the first node is 1.4e148 m. The docstring says the solid
sizes its nodes from this function, so step 6.1's solid would take an infinite or absurd node from an admitted
file. The same c makes `_balances_close`'s Hess tolerance 0 J/kg and makes `heat / c_bar` the only guard on
truncation.

Fix (unverified): floor specific heat at the material table's 100 J/(kg K) for both constants and RAMP values (a
cited physical bound), and refuse a non-finite `first_node_m` in `_nodes_reach` as `node_count`.

### T4 SHOULD-FIX. src/simcore/core/chemistry.py::RAMP: a RAMP's values ignore their quantity's bound

`_QUANTITIES` bounds conductivity at 1e3 and specific heat at 1e5, but only the constant form reads those bounds.
`RAMP` reads every value with `Real(lo=0, lo_open=True, hi=1e5)`, whatever its quantity.

Failure scenario (`t4.py`): a conductivity RAMP `[[300, 1e5], [400, 1e5]]` **builds**, while the constant
`conductivity: {value: 1e5}` is refused `out_of_range`. "Each thermal property a constant or a RAMP of its own
quantity" holds for the name but not for the range.

Fix (unverified): check each RAMP value against `_QUANTITIES[quantity]`'s bounds (and T3's floor), in
`Ramp.__post_init__` or in `_properties_resolve`, with a `bad` edge test for each quantity.

### T5 SHOULD-FIX. src/simcore/core/fuel_catalogue.py::largest_fractions: a melt's run-back is not a feed, so the truncation bound can underestimate

`TRANSITION`'s comment says that "a melt runs back the same way when the liquid cools (one entry)". `largest_fractions`
adds only reactant to liquid. If anything else feeds the liquid (a reaction yielding it, or a second route), the
solid's largest share ignores what can freeze back into it.

Failure scenario (`trust_probes/t5.py`): wax (loading 100 kg/m3) melts to liq, and reaction `x -> {liq: 1.0}`, with a
skeleton of x. The result is `wax: 0.167` and `liq: 1.0`, although the liquid, up to the whole object, can refreeze
into wax. Any cut reaction on wax has its dropped mass and heat underestimated 6x, so a cutoff that breaches
§4.2's bounds is admitted. The fixture hides this, because its `freeze_like` reaction closes the cycle by hand.

Fix (verified on the probe): when `t.kind == "melt"`, also add `(t.product, 1.0)` to `feeds[t.reactant]`. That forms a
cycle, so both take 1, which is conservative. The probe then gives `wax: 1.0`. Three tests encode the one-way reading and fail (`test_a_product_is_weighted_by_the_most_it_can_become`,
`test_a_product_with_two_feeders_waits_for_both_and_sums_what_each_gives`, and
`test_chemistry.py::test_a_melts_liquid_can_hold_all_its_solids_share`). If melts are not meant to
reverse, the `TRANSITION` comment is the defect instead: the design docs (fire_model, fire_solid) never state the
run-back. Physics lens overlap.

### T6 SHOULD-FIX. tests/test_validation.py, tests/test_chemistry.py: the never-crash property tests do not reach the recipe gate, the catalogue or the solved-composition path

- `test_every_data_loader_loads_or_refuses_any_file` and `..._one_change_to_its_real_file` cover rigs, materials and
  action limits only, not `load_chemistry` or `load_recipes`.
- No Hypothesis test builds a `FuelCatalogue` from edited recipes, so the branch's new checks (`_nodes_reach`,
  `_melts_retained`, `_cuts_negligible`, `largest_fractions`) are never fuzzed (CLAUDE.md: validators never crash on
  any input, B9).
- In `test_the_chemistry_loader_builds_or_refuses_..._never_crashes`, closed mode edits only atoms and heats, and the
  open mode's factors never produce a tiny yield that still sums to 1, so T1's path is never sampled. Measured reach:
  35% built, 15% `atom_balance`, 8% `heat_balance`. That is good depth for what it varies, but the search never
  varies yields.

Fix (unverified): add a recipe and catalogue property test (edit one recipe and the chemistry, then build the
catalogue: build or `Refused`), and a yield strategy that moves mass between two yields, including subnormal and
1e-13 amounts, so the sum still holds. Count its reach with `--hypothesis-show-statistics`.

### T7 NIT. src/simcore/core/fuel_closure.py::Move.coefficients and atoms_close: rebuilt mapping; message wording

`heats_close` builds `a` by calling `m.coefficients.get(n)` for each name and each move, which builds a new
`MappingProxyType` every time: about 371k calls and 1.6 s of a profiled 5.5 s at the 512-move maximum (`p2b`, run
before the directory collision noted below). Read it once per move. Separately, `atoms_close`'s refusal says "{a} and
{b} are both solved" when three or more names are unknown.

## What I checked

- I read the diff of `chemistry.py`, `fuel_closure.py`, `fuel_fields.py`, `fuel_catalogue.py`, `gate_rows.py`, the
  loaders' chemistry and recipe paths, `checks.finite_real`, `schema.Real` and `Refused` (a `ValueError` subclass),
  and checked the commit messages' claims against probes.
- Hostile inputs (each round-tripped through YAML):
  - subnormal and tiny yields (T1);
  - a 256-component, 512-move chain built so the fixpoint solves one name per pass: about 1.5 s in `atoms_close`
    and 17 s for the whole load, most of it schema and name checks that predate this branch;
  - specific heat at 5e-324 and 1e-300 (T3);
  - stretch 10 with 256 nodes (reaches 1.1e252, no exception);
  - conductivity RAMP and constant bounds (T4);
  - a melt fed from a second route (T5);
  - 8-variant recipes over a maximal chemistry (T2).
- SVD and conditioning, by reading: finite input only, s[0] ≥ 1, kappa finite, `LinAlgError` mapped to
  `heat_balance` (monkeypatch test exists). Rate and heat products stay finite (at most 1.5e43 and 1.5e52).
- Branch coverage, measured with my own coverage run on the export: `chemistry.py`, `fuel_catalogue.py`,
  `fuel_closure.py` and `fuel_fields.py` are all at 100% lines and branches. The gate rows exist for every new symbol.
- Hypothesis reach of the chemistry test, measured (T6).
- Two of my verified fixes (T1, T2) pass `test_chemistry.py`, `test_fuel_catalogue.py` and `test_formats.py` in
  `trust_fix`. The T5 fix changes three tests, as stated.
- `test_validation.py::test_every_shipped_data_file_is_at_its_formats_current_version` fails in my export only
  because the export is not a git repository. That is not a finding.

Process note: `<scratchpad>/review1/probes/` was shared with another reviewer, and my early `p1.py`, `p2.py` and
`p3.py` were overwritten there (and I may have overwritten one of theirs). I moved to `trust_probes/`. My leftovers
in `probes/` are `common.py`, `common_fix.py`, `p1_fix.py`, `p2b.py` and `prof.out`. I deleted nothing there.
