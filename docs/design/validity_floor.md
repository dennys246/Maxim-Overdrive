# The validity floor: where a reaction's kinetics stop

**Owner of:** the temperature below which a fuel reaction does not proceed, what that floor may leave out, and why
(O197 R4, R5). `fire_solid.md` §4.2 keeps the rate law and the frozen-T update and links here; O179 R1's ambient cap
and margin stay where §4.2 states them. This replaces the cutoff's meaning: O179 made T_cut an approximation whose
error O190 bounded; here the same temperature is a cited fact about the material. Deferred extent, first proposed in
its place (`docs/plans/deferred_extent_note.md`), was reviewed and superseded (O197 R5;
`docs/design/reviews/deferred_extent/`).

## 1. The floor

- **Each reaction cites T_valid** (`t_valid_k`, K), the lowest temperature its kinetics are claimed for, with a closed
  provenance record (`primary`, `secondhand`, `derived`, `engineering`; `fire_solid.md` §5.1). Below T_valid the
  reaction does not proceed: its rate is exactly zero. At or above it, the reaction steps by §4.2's frozen-T update.
  There is one temperature per reaction, not two, so no band is both.
- **T_valid ≥ T∞,max + δ,** O179 R1's declared ambient cap plus margin, refused otherwise. A cooling surface crosses
  it, so a cooled object reaches the bitwise equilibrium `fire_model.md` §8.2 asks of sleep, unchanged: below every
  floor and with no forcing, it sleeps.
- **What it claims:** that the material is stable below T_valid, as stored PMMA keeps for years. The fitted law says
  otherwise: `PMMA1`'s fit, from data hundreds of kelvin hotter, gives 1.15×10⁻⁷ s⁻¹ at 20 °C, 97% of the component
  a year. The floor is where the authors' data stop being evidence, so it is cited, not chosen.

## 2. What the floor may leave out: verification against FDS

`fire_solid.md` §4.6 verifies the solid against FDS, which runs the fitted law at every temperature. Below T_valid
our model and FDS's differ. Over §4.6's longest graded window, t = 1,500 s, a reaction can drop at most k(T_valid)·t
of its component (k only grows with T, and no node spends longer than t below its floor in a graded run).
`FuelCatalogue` holds every recipe, at every corner of its variant box, to:
- **mass:** Σ w^min(n,1)·k(T_valid)·t ≤ 2.87×10⁻⁵ of the object, w each reactant's largest share (Physics P2 of
  chemistry v1);
- **heat:** that mass's Σ|ΔH| over c̄ ≤ 0.05 K, c̄ the least specific heat the object can hold at T∞,max + δ;

both half the last digit of §4.6's spreads (O190 R2), per object, because §4.6 grades mass lost and surface
temperature per sample. A recipe past either is refused `cutoff_truncates` (the code keeps its name). These are the
bounds chemistry v1 built on T_cut, now read on T_valid and justified as the distance between two models over a graded
run, not as an error the world accumulates.

## 3. Why nothing accumulates

Below the floor the model says nothing happens, so a burnt-out node, a stored object or a world of any size and age
loses nothing it should have kept: there is no truncation error to grow with t, with the world's size or with a sleep
cap. Whether the material really is stable below its cited floor is validation, not verification: the known gap
`fire-s-cutoff-rests-on-unvalidated-room-temperature-kinetics` asks each shipped reaction for its floor's citation.
The known gap `cutoff-heat-bound-is-per-kilogram-of-the-object` closes when this is built: its burnt-out case measured
the fitted law continuing below the floor, which the model no longer claims.

## 4. Format and build

- **Chemistry v2:** each reaction's `t_cut_k` becomes `t_valid_k`, same bounds and the same refusal at
  T∞,max + δ, its provenance now a citation of the kinetics' range. v1 is refused by version, as v1 refused v0
  (chemistry is repo-only; the v1 golden stays committed). The shipped file moves to v2, which changes the chemistry
  entry the intent-log header and the replay golden pin, so the build re-records them in CI's Linux image (O152, O153).
- **Code:** `Reaction.rate_per_s` reads T_valid; the catalogue's bounds and constants are renamed to the floor; no new
  state, digest member, save field or world limit.
- **Before 6.1's code** (O197 R3), as a build step of its own: 6.1 builds §4.2's rate law, and the floor is what it
  reads. 6.1 still runs awake (D1-S2); sleep stays 6.2's.

## 5. Tests the build owes

- The rate is exactly zero below T_valid and equals the fitted law at and above it.
- A recipe whose floor leaves out more than either bound is refused, at the bound and one quantum past it, at every
  corner.
- A chemistry v1 file is refused by version; the v2 golden is held to every value it holds.
- `fire_solid.md` §6's equilibrium and positivity rows run at T∞ below every floor.
