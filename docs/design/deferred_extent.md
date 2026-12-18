# Deferred extent: a cold reaction's progress, kept and applied exactly

**Owner of:** how a fuel reaction progresses below its cutoff, and how a cold fuel object sleeps (O194). It replaces
`fire_solid.md` §4.2's truncation bounds (O179 R2, O190 R2 and R5); §4.2 keeps the rate law, the cutoff and the
frozen-T update, and links here. The case for it and the alternatives weighed are `docs/plans/deferred_extent_note.md`;
this document holds only the contract. Built in 6.1 (the solid) and a catalogue change beside it; until then nothing
here runs.

## 1. Three regimes, split at T_valid and T_cut

- **Inert (T < T_valid):** the reaction does not proceed (O194 R4). T_valid is cited per reaction, with provenance:
  the lowest temperature its kinetics are claimed for, the bottom of the fitting range when no lower evidence is read.
  This is a statement about the material, not an approximation, so nothing below it is an error to bound. A cooling
  object at ambient below every T_valid holds still, as stored fuel does.
- **Stepped (T ≥ T_cut):** as `fire_solid.md` §4.2 says: each physics step applies the frozen-T update with extent
  X = k(T)·Δt, and its heat at once.
- **Deferred (T_valid ≤ T < T_cut):** the step applies nothing. It adds the step's extent to the node's accumulator
  for that reaction (§2); the extent is applied later, whole, by the same update (§3).
- T_cut stays as O179 R1 sets it, at or above T∞,max + δ, so a cooling surface still crosses it and the regimes split
  where the cutoff did. A reaction with T_valid ≥ T_cut has no deferred regime. Within the cited range nothing is set
  to zero and nothing is lost.

**Why one update serves the stepped and deferred regimes:** §4.2's rate law is separable, dφ/dt = −k(T)·φ^n with φ =
ρ_s/ρ_s0. With the density held, φ^(1−n) falls by (1−n)·X over any temperature history (ln φ by X when n = 1), where X
= ∫k(T) dt. So progress accumulated at several temperatures and applied once equals the frozen-T update with that X,
exactly in the mathematics; §2 makes it exact in the bits.

## 2. The accumulator

- **State:** one signed 64-bit integer D per node part and per cut reaction of its recipe (§6), in units of the
  quantum q = 2⁻⁶⁴ of extent (dimensionless, as X is). A cold step adds m = round_half_even(k(T)·Δt / q), computed
  from T's float bits by one fixed expression; a step in the stepped or inert regime adds nothing.
- **Exactness:** integers add exactly, so N steps at one temperature add N·m bit for bit, however they are grouped.
  That is what lets a sleeping object fast-forward (§4) and match one that stepped.
- **The rounding's loss** is at most q/2 of extent per step: 2.7×10⁻²⁰. Over 10⁹ steps (about 16 years at 0.5 s) it
  is at most 2.7×10⁻¹¹, against the smallest wake extent (§3) of order 10⁻⁵: below the authored precision
  (5×10⁻⁶ relative) by five orders. A k so small that m rounds to 0 loses the same bound and no more.
- **Capacity:** D holds up to (2⁶³ − 1)·q ≈ 0.5 of extent. The mass condition (§3) usually applies the extent near
  ε_m = 2.87×10⁻⁵, but its integer grows as φ^(1−n), past any width for n > 1 and a nearly spent node (n = 10 at
  φ = 10⁻³ asks 10²⁷ times more). So the predicate also holds at D ≥ 2⁶², half the width: the extent is applied
  early, which costs nothing in accuracy, and D never overflows. A single step whose m would pass 2⁶² applies at
  once.

## 3. Wake: when a node applies its deferred extent

A node applies all of its pending extent, every reaction at once, in one step, when its **wake predicate** holds or
it reaches T_cut. The predicate is one fixed expression of the integers D and of weights the node fixes when its φ
last changed, so the same integers always give the same answer:
- **Mass:** for some reaction, D ≥ D_m, the integer ⌈ε_m·φ^(1−n) / q⌉ fixed with φ, ε_m = 2.87×10⁻⁵. Over an extent
  X the exact update removes at most ρ_s0·φ^n·X (dρ/dX = −ρ_s0·φ^n, and φ only falls, n ≥ 0), so the pending removal
  stays within ε_m of what the node holds now, ρ_s0·φ.
- **Heat:** Σ over the node's reactions of w_r·D_r ≥ W, summed by `math.fsum` in reaction order, with
  w_r = |ΔH_r|·φ_r^n·ρ_s0,r·q (the most heat its pending extent can carry, per quantum) and W = ε_T·ρ_node·c_node,
  ε_T = 0.05 K, the node's own heat capacity at its current mass and T (`fire_solid.md` §4.1).
- **Capacity:** for some reaction, D ≥ 2⁶² (§2).
- **Warmth:** reaching T_cut applies it too, so the regimes never hold progress for one reaction at once.

Each term is monotone in every D (weights are non-negative, integers grow), so once the predicate holds it keeps
holding until the extent is applied.

The thresholds are O190 R2's sources, now per node and per pending extent, never over a window (O194 R2): ε_m is half
the last digit of §4.6's mass-lost spread as a fraction (5×10⁻⁴ × 5.74%), ε_T half the last digit of its surface-T
spread. Judged at the node's own mass, they hold for a burnt-out node as for a fresh one, the case the per-object
bound got wrong (the known gap `cutoff-heat-bound-is-per-kilogram-of-the-object`, which this closes).

**Applying:** the solid, in its own step and as the writer the field registry declares for the fuel tables, before
conduction: each reaction's φ by §4.2's exact update with X = D·q, the residue by yield, the gas products to
`pyrolysate_out`, the heat into the node's enthalpy; then D = 0 and the thresholds are refixed. The ledger is exact:
the heat lands in the same step its mass leaves.

**Between applications** a node may carry up to ε_m of mass and ε_T of heat not yet applied: that, and only that,
is the error this design admits, bounded per node at every moment, independent of the window, the world's size and
the sleep cap. The ledger (`fire_solid.md` §5.4) books pending heat as a store, so it balances at every step.

## 4. Sleep

- **Entry:** a fuel object may sleep when every one of its node parts is in the deferred regime, its forcing is zero
  and its temperature field did not change in the last step, bit for bit. Its state then changes only by fixed
  integers: each D by its m per step.
- **Asleep:** nothing steps. At entry the object finds s*, the least number of steps s at which the wake predicate of
  §3, evaluated on D + m·s, first holds for any of its nodes: it is monotone in s, so an estimate from the linear
  terms is refined by evaluating that same predicate, the expression an awake object evaluates, never a second
  formula. With every m = 0, no wake is scheduled.
- **Wake:** at s*, or when anything forces it (contact, flux, an `imagine` or an action touching it), each D becomes
  D + m·(steps asleep), exactly what stepping would have given, and the object resumes as if it had stepped.
- **The test** `fire_model.md` §6 already lists, sleep on against sleep off with identical bits, holds by
  construction: awake, the same integers are added one step at a time and the same thresholds trigger at the same
  step.

## 5. What retires, and what stays

**Retires** (in the build steps, with the tests that held them):
- §4.2's truncation bounds in mass and heat; `fuel_catalogue._truncated` and `_cuts_negligible`,
  `TRUNCATION_WINDOW_S`, `MAX_TRUNCATED_MASS` and `MAX_TRUNCATED_TEMPERATURE_K`;
- the catalogue's `cutoff_truncates` refusal: the code stays in the append-only enum and nothing produces it;
- 6.2's sleep cap as an accuracy device (it may stay for cost).

**Stays:**
- O179 R1's ambient cap and margin, and T_cut ≥ T∞,max + δ, now the regime boundary;
- the known gap `fire-s-cutoff-rests-on-unvalidated-room-temperature-kinetics`: deferred extent applies the fitted
  rate at room temperature instead of dropping it, so whether that rate is real matters more, not less.

## 6. State, budgets and formats

- **Where it lives:** the fuel node table (`fire_solid.md` §1.1) gains D, one int64 per node part per cut reaction of
  the recipe, and each part's fixed thresholds (§3) and wake bookkeeping; a sleeping object records its entry step
  and s*. Which reactions a recipe carries is fixed at insertion: those whose reactant the recipe can hold
  (`fuel_feeds.Feeds`).
- **Budget:** D costs 8 bytes per node part per carried reaction. At the world's 4.8×10⁵ padded nodes and the cited
  PMMA sets' three reactions, 11.5 MB. A world limit on reactions carried per recipe bounds the worst case; its value
  is set from the cited sets when 6.0b and 6.1 enter them, measured at 6.1.
- **Digest:** D, the fixed thresholds and the sleep records are digested with the fuel tables (`fire_solid.md` §5.4).
- **Save:** step 9's save v0 carries them (`fire_solid.md` §5.5); a load re-derives nothing a sleeping object
  scheduled.
- **Work counters** (`fire_model.md` §8.3): deferred steps, applications and wakes, each counted.
- **Chemistry v2:** each reaction gains `t_valid_k`, a temperature in K with closed provenance. Any value is legal;
  one at or above `t_cut_k` means the reaction has no deferred regime. v1 is refused by version, as v1 refused v0
  (chemistry is repo-only; its v1 golden stays committed). The recipe format is untouched; the world limit above enters
  the world limits file when it is set.

## 7. Across machines

`k(T)` reads `math.exp`, and the rounding of k·Δt/q reads the float's bits, so on another machine m may differ in its
last unit and a wake may land a step apart. Only the outcome class is promised across machines (CLAUDE.md,
"Determinism"); on one machine every bit repeats. The known gap
`hess-admission-near-its-bounds-depends-on-the-machine` covers loading; this is the same kind of difference, at run
time, bounded by one step's extent.

## 8. Tests the build owes (6.1)

- The closed form: deferred over a ramped temperature history, then applied, equals the analytic φ for n = 0, 0.5, 1
  and 2, through `simcore.verify`.
- Sleep on against sleep off, identical bits, over a cold object for 10⁶ steps; wake at s* exactly.
- A burnt-out node of pure char holds at most ε_T of pending heat (the closed gap's case), and `PMMA1` loads at a
  298.15 K cutoff.
- The ledger balances every step with pending heat booked.
- Each threshold, the warmth wake and the forced wake, each proved by deleting it.
- Below T_valid nothing proceeds or accumulates; a chemistry v1 file is refused by version.

## 9. Kinetics below their cited range (O194 R4)

Deferral alone would apply the fitted rate down to room temperature. For `PMMA1` the fit, from gasification data
hundreds of kelvin hotter, gives 1.15×10⁻⁷ s⁻¹ at 20 °C: 0.99% of the component a day, 97% a year, where real PMMA
keeps for years. The cutoff hid this by dropping the rate. The owner chose a cited validity floor (§1's inert regime)
over a stability check (which refuses `PMMA1` as fitted) and over accepting the fit (which ships the decay). The known
gap `fire-s-cutoff-rests-on-unvalidated-room-temperature-kinetics` now asks for each T_valid's citation.
