# Round 1, Executor lens: phase1/chemistry-v1 at 6d2edec

## Summary

The shipped path (`load_chemistry` → `CHEMISTRY.read` → `Chemistry.from_document` → `fuel_closure`; `FuelCatalogue`
over it) works on the fixtures, and most new guards are real: 16 of the 19 mutations I ran turned a test red
(below). The gaps are in the closure and bound arithmetic. Inputs a test never tries get through. A tiny yield lets a solved
composition come out grossly negative, and a subnormal one crashes the loader with a plain `ValueError` instead of a
`Refused`. The truncation weight ignores the melt's reverse. The retention cap only looks at direct melts. And the
truncation bound's corner sweep is shipped untested. **Counts: 0 BLOCKER, 4 SHOULD-FIX, 2 NIT.** One run note: in a
`git archive` export, `tests/test_validation.py::test_every_shipped_data_file_is_at_its_formats_current_version` fails
because it shells out to `git ls-files`. That comes from the export, not the branch. Everything else in
`test_chemistry`, `test_fuel_catalogue`, `test_formats`, `test_validation` and `test_refusals` passed (2,772).

Probes are in `<scratchpad>/review1/probes/` (`p1.py` to `p5.py`, `mut.sh`). Each ran in my export with
`PYTHONDONTWRITEBYTECODE=1`, against the export's `simcore`.

### E1 SHOULD-FIX. src/simcore/core/fuel_closure.py::_solved: a tiny yield admits a negative solved composition, and a subnormal one crashes the gate with a plain ValueError

`_solved` refuses an element only below `-ATOM_TOLERANCE / abs(coefficients[name])`, so the allowance grows as the
solved name's yield shrinks. The schema puts no floor on a yield (`_FRACTION` is open at 0), and fire_model §9.1
refuses "a solved negative".

- **Negative admitted** (`p2.py`, through `Chemistry.from_document` on the fire fixture). Add a component `cel_copy`
  whose mass fractions are cellulose's, with 1e-12 moved from H to C (it still sums to 1 within `SUM_TOLERANCE`). Add
  a solved species `trace` and a reaction `cellulose_like → {cel_copy: 1 - 1e-13, trace: 1e-13}`. The chemistry
  builds, and `trace` solves to C ≈ -9.6, H ≈ +10.2 (`p1.py` shows the same through `atoms_close` directly:
  `{'C': -9.199, 'H': 10.200}`). The allowance there is -30, so -9.6 passes. `_closes` can't catch it, because a
  solved composition closes its own move by construction.
- **Crash** (`p5.py`). Two such reactions with yield `5e-324`, one skewed each way, solve `ta` and `tb` to opposite
  infinities: `-3e-12 / 5e-324` overflows to `-inf`, so `-inf < -inf` is false and neither is refused. A third
  reaction `char_like → {ta: 0.3, tb: 0.3, tc: 0.4}` then has `_solved` call `math.fsum` on `+inf` and `-inf`. The
  loader raises `builtins.ValueError: -inf + inf in fsum`, with no refusal code. That breaks §9.1's "every refusal
  raises the gate's one exception type" and the claim in the Hypothesis test's comment. The trigger is narrow (a
  subnormal yield), but the "never crashes" property is false.
- **Test gap:** making the threshold unscaled (`-ATOM_TOLERANCE`) leaves all 158 tests in `test_chemistry.py` and
  `test_fuel_catalogue.py` green, so nothing tests the scaling either way.

**Fix (verified on the probes):** hold a solved element to `-ATOM_TOLERANCE` unscaled. I ran that mutation: `p1`,
`p2` and `p5` are each refused as `atom_balance` (`p5` at `a_like`, "-inf of C"), and the 158 tests still pass. Also
refuse a non-finite solved value (`math.isfinite`; unverified), and add a test for a tiny-yield solve and for a
subnormal one. An alternative is to refuse a solve whose yield is too small to determine a composition, as the Hess
solve's conditioning bound does for heats (unverified).

### E2 SHOULD-FIX. src/simcore/core/fuel_catalogue.py::largest_fractions: the melt's reverse is never a feed, so a solid fed through its liquid weighs 0

fire_model §2.3's table says "paraffin solid ↔ liquid", and `chemistry.py`'s own comment says "a melt runs back the
same way when the liquid cools (one entry)". `largest_fractions` adds only the forward edge (`feeds[t.product]`
gets `(t.reactant, 1.0)`). The liquid never feeds the solid it freezes to.

Scenario (`p3.py`): add `precursor_like` (wax's formula) and a reaction `precursor_like → {wax_liquid_like: 1.0}` to
the fixture chemistry, and give the stick the components `{cellulose_like: 0.5, precursor_like: 0.5}`.
`largest_fractions` returns `wax_liquid_like: 0.5` but `wax_like: 0.0`, even though all of that liquid can freeze to
`wax_like` below 330 K. A cut reaction on `wax_like` then enters `_cuts_negligible`'s Σw·k(T_cut)·t with w = 0. The
§4.2 bound is under-counted, and the "largest mass fraction over its life" the docstring promises is wrong.

**Fix (unverified):** treat a melt's solid and liquid as one pool, so both take start(solid) + start(liquid) + feeds
into either. Simply adding the reverse edge would make the pair a 2-cycle and weigh both at 1. That is conservative,
but it breaks `test_a_melts_liquid_can_hold_all_its_solids_share`'s exact value. Add a test whose solid is fed only
through its liquid.

### E3 SHOULD-FIX. src/simcore/core/fuel_catalogue.py::_melts_retained: a liquid reached through a reaction escapes the retention cap

The cap reads only `melts`, the direct melt transitions. A skeleton component that **reacts** into a liquid drips
just as a melting one does, and the code's own rule refuses a skeleton that melts. Likewise, a loading that reacts
into a liquid is held at its solid density.

Scenario (`p3.py`, part 2): with the chemistry above, a stick with `void_fraction: 0.1`, components
`{cellulose_like: 0.5, precursor_like: 0.5}` and a consistent bulk density builds a `FuelCatalogue` without a
refusal. Its skeleton turns half its mass (0.649 of the bulk volume, at the liquid's 780 kg/m³) into
`wax_liquid_like`, and nothing holds it. Had `precursor_like` been the melt's reactant, the same recipe would have
been refused as `retention_cap`.

**Fix (unverified):** derive "can become a liquid" from the same feed graph `largest_fractions` walks (a component
reaching a melt's product through any chain). Refuse a skeleton component that can, and size the loadings at the
liquid density of whatever liquid they can reach. Test both.

### E4 SHOULD-FIX. src/simcore/core/fuel_catalogue.py::_cuts_negligible: the "every corner of the variant box" sweep is shipped untested

Commit 1's message says the bound holds "at every corner of its variant box", and the docstring says the same. But
restricting the loop to the first corner (`_corners(recipe)[:1]`, every variant at its minimum) leaves all 158 tests
green. No fixture puts a reaction on a loading component, so no corner other than the minimum can change the answer.
The failure: a refactor that drops or misindexes the corner loop would pass review and CI, and a recipe whose
loading has a cut reaction would be judged only at that loading's minimum (0 kg/m³ for the board's wax). A related
point: removing `min(1.0, …)` in `largest_fractions` also survives. That mutation only errs on the safe side, so it is
a NIT.

**Fix (unverified):** add a test where a loading component has a cut reaction whose bound passes at the minimum
corner and fails at the maximum. Prove it red with the `[:1]` mutation.

### E5 NIT. src/simcore/core/chemistry.py::RAMP: a RAMP's values aren't bounded as its quantity's constant is

`_QUANTITIES` bounds a constant conductivity at 1e3 W/(m K), but `RAMP` reads every point with
`Real(lo=0, lo_open=True, hi=1e5)`, whatever its quantity. `Ramp('r', 'conductivity', [[300, 5e4], [400, 5e4]], …)`
builds (checked). So a conductivity the constant form refuses enters as a RAMP. **Fix (unverified):** read the points
with the quantity's own bound, `_QUANTITIES[quantity][1]`. That would have to be done in `_properties_resolve` or in
a per-quantity schema, because `RampPoints` is built before the quantity is known.

### E6 NIT. src/simcore/core/fuel_closure.py::atoms_close: the refusal for three or more solved names says "both"

`f"{move.name}: {' and '.join(unknown)} are both solved"` reads "a and b and c are both solved" when a move holds
three. **Fix:** "are all solved", or count them.

## What I checked

- Read the whole diff and the commit messages. Read `fuel_closure.py`, `fuel_fields.py`, `chemistry.py` and
  `fuel_catalogue.py` in full, plus the tests named in the brief, fire_solid §1.2/§4.2/§5.1 and fire_model §2.3/§9.1.
- Baseline: the five test modules run in the export, with 2,772 passed and 1 export-only failure (git).
- Mutations that turned a test red (each restored after): `keep = s > 0` (the SVD cut-off); `-rest` → `rest` in
  `_solved`; ATOM_TOLERANCE ×10; the cycle default 1.0 → 0.0; the melt not feeding its liquid; `c_bar` min → max;
  `t_k < t_cut` → `<=`; `reach < depth` → `<=`; loadings left out of `first_node_m`; `_nodes_reach` unhooked; the
  mass bound ×10; feeds read from the start share instead of `out`; the cap-plus-margin check loosened by 1 K; melted
  loadings read at their written value instead of the corner; the v0 `refused` entry removed (`test_formats` red).
- Mutations that survived: the solved-negative allowance unscaled (E1), the truncation corner sweep cut to one corner
  (E4) and the `min(1.0, …)` cap removed (E4, safe side).
- Crash search beyond Hypothesis's reach: tiny and subnormal yields through `atoms_close` and the loader (E1).
  Infinite rates or heats can't arise (A ≤ 1e40, |ΔH| ≤ 1e9, so the products stay finite). Every `min(...)` in
  `_cuts_negligible`, `first_node_m` and `_balances_close` has a nonempty argument, because recipe fractions are
  > 0 and moves imply a component.
- `heats_close`'s conditioning test straddles its bound (1e-7 passes, 1e-9 is refused). The `LinAlgError` path is
  tested. `heats_close([])` returns.
- `node_reach_m`: no overflow at stretch 10 × 256 nodes (about 1e256); the reach equality and one-ulp test is real
  (the `<=` mutation goes red).
- `_fed_first`: Kahn's order is correct; a component on or after a cycle is left out and given 1.0 (tested by the
  0.0 mutation).
- v0 chemistry is refused by version, and that is tested. Scene ambient refusal: 6.0b is not on main, so per the
  brief it belongs to 6.0b's scene bump. Nothing is missing on this branch for it.
