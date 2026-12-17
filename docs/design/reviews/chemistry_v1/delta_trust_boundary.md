# Delta round 1, Trust boundary lens: phase1/chemistry-v1, fold 8f0f176..b5b1a64

Reader: Trust boundary. Probes ran in my own export of b5b1a64 (`<scratchpad>/delta1/trust_export`, `simcore`
confirmed to import from it) and one patched copy (`<scratchpad>/delta1/trust_fix`) for a fix check. Probes are in
`<scratchpad>/delta1/trust_probes/`. The worktree was not touched.

## Summary

Round-1 statuses: **5 fixed (T1, T3, T4, T5, T7), 1 deferred (T2, owner ruling O190 R6), 1 open in part (T6).**

New findings: **1 BLOCKER, 2 SHOULD-FIX, 0 NIT.**

- DT1 BLOCKER. `fuel_closure.py::atoms_close` / `_solved`: the fold bounds each solve by its own move's precision,
  but never checks a solved composition against 1. Error carried in from an earlier solve gets amplified. A chain of
  solves with ordinary 0.5 yields builds a chemistry whose solved composition is `{C: 18.6}`. Three solves at
  yield 6.1e-7 give `{C: 8.37e6}`. This is the "admitted nonsense" half of T1, still there. My T1 status is `fixed`
  for the two round-1 inputs only. Per the README, a BLOCKER found in the delta round goes to the owner.
- DT2 SHOULD-FIX. The known gap `fuel-catalogue-load-time-inside-the-file-budgets` and commit b5b1a64 call a 255-reaction
  chain "the budgets' worst case". It is not. A dense feed graph inside the same budgets (256 reactions × 32 yields)
  costs 0.39 s per recipe at best, against 0.10 s for the chain on the same machine. That puts a full directory at
  about 89 minutes, not 37.
- DT3 SHOULD-FIX. The chemistry fuzz's new yield shift never reaches `_solved` with a small coefficient: 0 of 526
  `_solved` calls had a coefficient below 1e-3. It also cannot reach DT1. This is why T6 stays open in part.

Everything else in the fold that I attacked held. Every new field refuses with a code on each rejection path. The
Kirchhoff terms stay finite at the schema's extremes, and a closing cycle at the extremes builds. The fuel modules
are at 100% line and branch coverage under the three suites.

## Status of round-1 findings

| ID | Round 1 | Status | Evidence (from the tree, rerun on b5b1a64) |
|---|---|---|---|
| T1 | BLOCKER | **fixed** (the round-1 inputs; see DT1 for what survives) | `t1.py`: yield 5e-324 is refused `atom_balance` ("solves it only to inf"), with no `ValueError`. Yield 1e-200 is refused `atom_balance`. The precision gate (`ATOM_TOLERANCE/|y| > 5e-6`) bounds a single solve: elements ≥ -5e-6, and the sum is within about 5e-6. It does not bound a solve that reads an earlier solved name (DT1). |
| T2 | SHOULD-FIX | **deferred**. Reason: owner ruling O190 R6. Trigger: step 8's content store sets recipe counts and a load-work budget. | The feed graph, the reach, k(T_cut)·t and c are built once (`FuelCatalogue.feeds`, `Feeds.of`, `_cuts_negligible`). The chain probe `t2.py` (256 components, 255 reactions, 8 variants): **0.102 / 0.150 / 0.218 s per recipe**, three runs at load average 48 to 56. That agrees with the author's 0.16 s. The gap's worst-case claim is wrong (DT2). |
| T3 | SHOULD-FIX | **fixed** | A constant c of 5e-324 is refused `out_of_range` ("at least 100"). A RAMP c of 1.0 or 99.999 is refused, and 100 builds. With c ≥ 100, k ≤ 1e3 and ρ ≥ 0.05, `first_node_m` ≤ sqrt(200) ≈ 14 m, which is finite. |
| T4 | SHOULD-FIX | **fixed** | A conductivity RAMP at 1e5 is refused ("at most 1000"), and 1e3 builds. Each point is checked in `Ramp.__post_init__` against `QUANTITIES`. This also holds for a species' specific-heat RAMP (`t4b.py`). |
| T5 | SHOULD-FIX | **fixed** | `t5.py`: `Feeds.largest` now gives `wax: 1.0, liq: 1.0`, because the melt joins one pool. The round-1 recipe is now refused `retention_cap`, since skeleton `x` can become `liq` (E3's new reach). |
| T6 | SHOULD-FIX | **open in part** | Fixed: `load_chemistry` and `load_recipes` are in both file fuzzes, and a catalogue fuzz exists and reaches its checks. Measured over 300 examples: built 21%, `joint_loading` 9%, `variant_bounds` 8%, `node_count` 2%, `cutoff_truncates` 0.6%, `retention_cap` 0.3%, `Feeds.largest` 221 calls, every one with a melt pool. Open: the chemistry fuzz still never samples the solved-composition path with a small yield (DT3). |
| T7 | NIT | **fixed** | `Move.coefficients` is a `cached_property`. The refusal now reads "are all solved". |

## New findings

### DT1 BLOCKER. src/simcore/core/fuel_closure.py::atoms_close (via _solved): a solved composition's sum is never held to 1, so error from an earlier solve gets amplified, and a chemistry with compositions of 18.6 or 8.4e6 builds

`_solved` judges a solve by `ATOM_TOLERANCE / |y|` alone. That is the precision the move's own closure allows. It
ignores that a name it reads may itself be solved and already carry up to 5e-6 of error. The next solve divides that
error by its own coefficient. `_closes` cannot see the problem, because every move that solves a name closes by
construction. Nothing checks a solved composition's sum. A positive error passes the negative-element check, and only
a negative error is refused.

Inputs, each round-tripped through YAML into `CHEMISTRY.read` and `Chemistry.from_document`:

1. `dt_chain2.py 45` uses only ordinary yields. Components `a {C:1}`, `t {C:1}` and `x00..x44: solved`. Species
   `s` has `mass_fractions {C: 1 - 1e-12}`, which is within `SUM_TOLERANCE`. Reactions:
   `m00: a -> {s: 0.5, x00: 0.5}` and `m<i>: x<i-1> -> {t: 0.5, x<i>: 0.5}`. Each solve doubles the error. The
   chemistry **builds** with `x29 {C: 1.0005}`, `x40 {C: 2.10}` and `x44 {C: 18.59}`.
2. `dt_chain.py`: `m1: a -> {s: 1 - 6.1e-7 - 9e-13, x: 6.1e-7}`, `m2: x -> {t: 1 - 6.1e-7, z: 6.1e-7}`,
   `m3: z -> {t: 1 - 6.1e-7, w: 6.1e-7}`. Every yield passes the 6e-7 floor. The chemistry **builds** with
   `x {C: 1.0000031}`, `z {C: 6.106}` and `w {C: 8370222}`.

Each of these is a mass composition of one element at 2 to 8.4 million kg of carbon per kg. The fold's account says
"a solved composition is held to an authored value's precision". That holds for each solve alone, not for the
compositions the loader admits. Step 6.1 reads compositions for the gas phase. Its products' element mass would be
created from nothing.

Fix (verified in `trust_fix`): after the `_closes` loop in `atoms_close`, refuse with `atom_balance` any solved name
whose `fsum` (in key order) is more than `AUTHORED_RELATIVE_ERROR` from 1. Both probes are then refused (`x23`, and
`w`/`z`). With that patch, `test_chemistry.py`, `test_fuel_catalogue.py` and `test_formats.py` all pass (2,679
passed). The absolute floor is the round-1 T1 proposal that the fold did not adopt. Whether 5e-6 is the right
derivation, or whether a solve should propagate its inputs' precision, is the author's call. Ship a red-first test
with both inputs.

### DT2 SHOULD-FIX. docs/known_gaps/…fuel-catalogue-load-time-inside-the-file-budgets.md: the measured "budgets' worst case" is not the worst case

The gap and commit b5b1a64 measure a 255-reaction **chain**, and the gap calls it "a chemistry at its budgets' worst
case". The per-corner work is `Feeds.largest`, and it scales with the number of edges in the feed graph. A reaction
may hold 32 yields (`MAX_PARTS`), so the budgets allow about 8,000 edges, not 255.

Input (`t2dense.py 3 32`): 256 pure-C components. Reaction `r<i>` takes `c<i>` to the next 32 components at 1/32
each, plus one more reaction from `c000`, so the graph is a DAG. The same 8-variant recipe as before is 1,225 bytes.
The chemistry builds in 0.5 to 1.2 s, and each recipe **builds** at **0.389 / 0.467 / 0.914 s**. On the same machine,
in the same minutes, the chain measures 0.10 to 0.22 s. The profile is 1.25 s for one recipe: 0.98 s in
`Feeds.largest` (256 calls, 2.0M generator steps over `sources`) and 0.11 s in `_truncated`. At 0.39 s, 13,700 recipes
take about **89 minutes**, not 37, and a recipe written more compactly than 1,225 bytes raises the count further.

The ruling itself (defer to step 8) is the owner's and stands. The gap needs its worst-case input and number
corrected. The one-hour framing of the title ("most of an hour") understates the time by about 2.4×.

### DT3 SHOULD-FIX. tests/test_chemistry.py::_shift / _CLOSED_YIELDS: the yield shift never reaches a solved name, so the fuzz misses the path it was added for

`_shift` moves mass between the first two yields of a reaction, sorted by name. In `_closed_doc`, every name a
multi-yield reaction yields is given: `char_like`, `volatiles_like` (given there on purpose) and `water_like`. The
solved names (`wax_liquid_like`, `vapour_like`, `dry_like`) are each solved by a move with exactly one product, and
`_shift` skips those. In open mode, `volatiles_like` is solved, but open mode never shifts. I measured this with a
counting plugin (`trust_probes/plug/reachplug.py`) over 300 examples: **526 `_solved` calls, 0 with a coefficient
below 1e-3, and 0 precision refusals.** The deterministic parametrized test (`6.1e-7, 5.9e-7, 1e-13, 5e-324`) covers
the precision branch, but the "never crashes" property does not sample it, and it could not find DT1.

Fix (unverified): in the closed document, shift a yield of a solved name, or make `volatiles_like` solved in closed
mode, and add a chained-solve fixture. Recount the reach the same way.

## What I checked

- Read the fold diff in `fuel_closure.py`, `fuel_thermal.py`, `fuel_feeds.py`, `fuel_composition.py`,
  `fuel_catalogue.py` and `chemistry.py`, plus the new fuzz tests, the `test_validation.py` additions, the
  `gate_rows.py` rows (every new public symbol has a row) and the O190 rulings and known gaps.
- **New fields, each through YAML** (`t4b.py`). A missing `heat_reference_k` is refused `missing_field`. 0, -1,
  10001, NaN, `True` and `"600"` are each refused with a code; 1e4 builds. For a species' `specific_heat`: a missing
  field, a constant of 50, a RAMP point of 50, a conductivity RAMP, a missing RAMP, a RAMP with no name and a constant
  with no value are each refused with a code (`missing_field`, `out_of_range`, `dangling_reference`).
  `_properties_resolve` runs before `_balances_close`, so `sensible_j_kg` never meets an unresolved RAMP.
- **Kirchhoff terms** (`misc.py`). A cycle at the extremes (c = 1e5 and 100, references at 1e4 K and 1e-300 K, heats
  ±1e9) is refused `heat_balance` when it doesn't close. Built to close, it builds. By bound: ∫c dT ≤ 1e9 per name,
  so b stays within about 3.3e10 and `‖b‖` is finite. The tolerance is at least 5 J/kg (c ≥ 100), and ulp(1e9) is
  about 1e-7, so nothing overflows. `Ramp.value` and `integral` divide by `t1 - t0 > 0` (temperatures strictly rise),
  and `(end - t0)/(t1 - t0) ≤ 1`, so there is no NaN. A full-rank set with large κ can still refuse on rounding,
  coded, which is D1's known gap.
- **Feeds.** Pools use union by smaller root, which cannot loop. A melt cycle `a→b`, `b→a` builds, with each heat
  1 J/kg inside a 50 J/kg tolerance (physics, not trust). A melt onto itself is refused `bad_shape`. A cycle of
  reactions gives 1. `c_bar`'s `min` is never empty, because a skeleton has a positive share.
- **Load time**: T2 and DT2 above, with the profile.
- **Fuzz reach**, measured with `--hypothesis-show-statistics` and the counting plugin. The chemistry fuzz is 27.5%
  built, 18% `atom_balance` and 4% `heat_balance`, with `_carried` reached 504 times. The catalogue fuzz figures are
  in the T6 row. Both pass.
- **Branch coverage** under `test_chemistry.py`, `test_fuel_catalogue.py` and `test_formats.py` (2,679 passed): with
  skip-covered, no fuel or chemistry module is listed, so each is at 100% lines and branches.
