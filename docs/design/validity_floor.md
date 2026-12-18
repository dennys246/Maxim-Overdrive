# The validity floor: where a reaction's kinetics stop

**Owner of:** the temperature below which a fuel reaction does not proceed, what may cite it, and how its distance from
FDS is held (O197). `fire_solid.md` §4.2 keeps the rate law and the frozen-T update and links here; the ambient cap
and margin are O179 R1's, stated in §4.2. This replaces the cutoff's meaning: O179 made T_cut an approximation whose
error O190 bounded at load; here it is a cited fact about the material, and its effect on verification is measured.
Deferred extent, first proposed in its place, was reviewed and superseded (O197 R5;
`docs/design/reviews/deferred_extent/`).

## 1. The floor

- **Each reaction cites T_valid** (`t_valid_k`, K): the lowest temperature its kinetics are claimed for, with a closed
  provenance record (`fire_solid.md` §5.1). Below T_valid the rate is exactly zero and the reaction changes nothing: a
  node whose every rate is zero keeps its densities bit for bit and consumes no mass and no heat (the frozen-T update
  is not applied, since raising to 1 − n and back moves a value by an ulp for n ≠ 1). At or above T_valid it steps by
  §4.2's frozen-T update. One temperature per reaction, so no band is under two rules.
- **T_valid ≥ T∞,max + δ,** refused otherwise, so a cooling surface crosses it in finite time, reaches zero rates and
  holds still, the bitwise equilibrium `fire_model.md` §8.2 asks of sleep, which is 6.2's and unchanged.
- **Any closed provenance tag loads,** including `engineering`, so fixtures and drafts can. A floor is evidence of
  stability below it only when it is `primary` or `secondhand`; until every shipped reaction's floor is, the known gap
  `fire-s-cutoff-rests-on-unvalidated-room-temperature-kinetics` stays open.
- **What it claims:** that the material is stable below T_valid. The fitted law says otherwise: `PMMA1`'s fit, from data
  hundreds of kelvin hotter, gives 1.15×10⁻⁷ s⁻¹ at 20 °C, 97% of the component a year, where stored PMMA keeps for
  years.

## 2. The floor against FDS: measured in 6.1

`fire_solid.md` §4.6 verifies the solid against FDS, which runs the fitted law at every temperature; FDS 6.11.1 has
no pyrolysis threshold, so it cannot share the floor. Our model and FDS's therefore differ below T_valid. That
difference is **measured, not bounded at load** (O197 R6): 6.1's §4.6 runs use each set's cited floor, and every
graded feature (mass lost, surface temperature, peak mass-loss rate and its timing, time to half the peak) must stay
within §4.6's tolerances, set before the run. A floor that moves one past its tolerance makes that run red, as any
verification miss does (CLAUDE.md, "Every outcome bar"); the floor is then wrong for verification, and the owner rules.

No load-time check stands in for the run: a bound evaluated at the floor for the whole window admitted `PMMA1` floors
only up to 309.7 K (O197 R6), refusing any floor cited where data begin, while the physics reviewer's estimate of what
a 400 K floor moves in a cone run is 4.6×10⁻⁵ of the mass and about 0.03 s of timing, inside tolerance. The run, not an
estimate, decides.

## 3. What accumulates, and what is left open

Below the floor the model claims no reaction, so a stored object, or a world of any size and age, loses nothing to
truncation: nothing is truncated. Two questions stay open, as known gaps:
- **Validation:** is each material stable below its cited floor?
  (`fire-s-cutoff-rests-on-unvalidated-room-temperature-kinetics`, closed by a `primary` or `secondhand` floor per
  shipped reaction.)
- **Verification:** does a burnt-out node, where FDS keeps reacting below the floor, move a graded feature? 6.1's runs
  measure it (`cutoff-heat-bound-is-per-kilogram-of-the-object`, closed when they pass).

## 4. Format and build

- **Chemistry v2:** each reaction's `t_cut_k` becomes `t_valid_k` (same bounds, same refusal below T∞,max + δ, its
  provenance now naming the kinetics' range). The `cutoff:` block keeps its name and fields (`ambient_cap_c`,
  `margin_k`); `Cutoff.lowest_cut_k` becomes `lowest_floor_k`, and refusals that named `t_cut_k` name `t_valid_k`. v1
  is refused by version, as v1 refused v0 (chemistry is repo-only; its v1 golden stays committed). The shipped file
  moves to v2, which changes the chemistry entry the intent-log header and the replay golden pin, so the build
  re-records them in CI's Linux image (O152, O153).
- **Retires:** the catalogue's truncation bounds (`_cuts_negligible`, `_truncated`, `_Cut`, `TRUNCATION_WINDOW_S`,
  `MASS_LOST_AT_300_S`, `MAX_TRUNCATED_MASS`, `MAX_TRUNCATED_TEMPERATURE_K`) and `Feeds.largest`, whose only caller
  they were; `cutoff_truncates` stays in the append-only enum under a new `retired` class (a code nothing produces,
  `docs/generated/refusals.md`).
- **Old words:** fire_model §3.1's "written cutoff" means the floor; the chemistry_v1 brief and its review keep the
  word as history.
- **Its own build step, before 6.1's code** (O197 R3); 6.1 still runs awake (D1-S2) and adds the §2 runs.

## 5. Tests the build owes

- The rate is exactly zero below T_valid (at `nextafter(T_valid, 0)`) and the fitted law at T_valid, proved by moving
  the comparison.
- A floor below T∞,max + δ is refused; a chemistry v1 file is refused by version; the v2 golden holds every value.
- `cutoff_truncates` is listed `retired` and produced nowhere.
- 6.1, the solid: a node with every rate zero keeps its densities bit for bit for n = 0.5 and 1.5, proved by deleting
  its guard; §4.6's cases with each set's cited floor, at the graded tolerances.
