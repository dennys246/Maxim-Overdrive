# Round 1, Executor (E): `deferred_extent.md`, the note, O194 and the linked edits, at dd2ff9d

**Summary:** 1 BLOCKER, 5 SHOULD-FIX, 4 NIT. Most of the arithmetic holds: q/2 = 2⁻⁶⁵ = 2.71×10⁻²⁰. Over 10⁹ steps the
rounding loses 2.71×10⁻¹¹ of extent. 10⁹ steps of 0.5 s is 15.8 years. (2⁶³−1)·2⁻⁶⁴ = 0.5 and 2⁶²·q = 0.25. ⌈ε_m/q⌉ =
5.29×10¹⁴, far below 2⁶². For n = 10 at φ = 10⁻³, φ^(1−n) is 10²⁷. ε_m = 5×10⁻⁴ × 0.0574 = 2.87×10⁻⁵, which is
`fuel_catalogue.MAX_TRUNCATED_MASS`, and ε_T = 0.05 K is `fuel_fields.SURFACE_T_HALF_DIGIT_K`. 4.8×10⁵ × 3 × 8 B =
11.52 MB. `PMMA1` (A 5.81×10⁵ s⁻¹, E 71,300 J/mol, read from `pmma_25R1.fds`) gives k = 1.148×10⁻⁷ s⁻¹ at 20 °C:
0.987% a day and 97.3% a year. The word counts the commits claim are right (5,917 of 5,956; 5,416 of 5,417), and the
`fire_model.md` §6 test ("sleep on against sleep off, with identical bits") is real (§6.2, "Tests at every rung").
Where the design is wrong is in its regime boundaries, its "five orders" claim, and the claim that its two wake bounds
are the only error.

Computations: `<scratchpad>/dx1/executor/nums.py`, `compete.py`, `kirch.py`, run with the worktree venv.

### E1 BLOCKER. deferred_extent.md::§1 and §4: the regimes overlap when T_valid > T_cut, and sleep entry shuts out the inert regime, which is the cited set's normal case

§1 defines inert as T < T_valid and stepped as T ≥ T_cut. §6 says "any value [of `t_valid_k`] is legal; one at or above
`t_cut_k` means no deferred regime". When T_valid > T_cut, every T in [T_cut, T_valid) is both inert and stepped, and
the contract doesn't say which one wins. This isn't a corner case. §9 says `PMMA1`'s fit comes from data "hundreds of
kelvin hotter", and R4 puts T_valid at the bottom of the fitting range unless lower evidence is read, so the design's
own set will most likely have T_valid well above its 298.15 K cutoff. The same case breaks two other statements:
- §1 says "the regimes split where the cutoff did". That is false: the split is at max(T_valid, T_cut).
- §4's entry condition says "every one of its node parts is in the deferred regime". An object at ambient below every
  T_valid is inert, as §1's own "holds still, as stored fuel does" describes, so it can never meet that condition.

Regimes are also per reaction (T_valid and T_cut are each reaction's), but §4 tests them per node part.

**Failure scenario:** 6.1 or 6.2 builds §4 as written. A cooled `PMMA1` object at 20 °C is inert for every reaction,
fails sleep entry, and steps forever. That cost is exactly DP-S1's reason for having a cutoff. Separately, a node at
400 K with T_valid = 500 K and T_cut = 298.15 K steps the fitted rate under the stepped definition, which R4 forbids,
or holds still under the inert one, and two implementers can pick differently.

**Fix (unverified):** state which regime wins in the overlap (R4 implies inert), and state sleep entry per (node,
reaction) as "inert or deferred". Add a §8 test with T_valid > T_cut.

### E2 SHOULD-FIX. deferred_extent.md::§2 "The rounding's loss": "below the authored precision by five orders" is false, and so is "smallest wake extent of order 10⁻⁵"

The claim compares 2.7×10⁻¹¹ (the loss over 10⁹ steps) with a wake extent "of order 10⁻⁵". At ε_m that ratio is
9.4×10⁻⁷, a factor of 5 below 5×10⁻⁶, not five orders. The wake extent is ε_m·φ^(1−n), which goes to 0 for n < 1 as a
node empties: 2.87×10⁻⁸ at n = 0.5, φ = 10⁻⁶, and 2.87×10⁻¹¹ at n = 0, φ = 10⁻⁶. So the "smallest wake extent" has no
floor, and at n = 0 it equals the 16-year loss.

The note's §3.1 set the requirement as "q must resolve the slowest admitted rate ... to the authored precision (5×10⁻⁶
relative)", and the design never shows it is met. Per step the relative rounding error is 1/(2m). That exceeds 5×10⁻⁶
once k·Δt < 5.4×10⁻¹⁵ (k < 1.1×10⁻¹⁴ s⁻¹ at 0.5 s), and T_valid admits such rates because nothing bounds k from
below. The loss is still negligible in absolute terms (at most 2.7×10⁻¹¹ of extent over 16 years), so the conclusion
may stand, but the derivation as written is wrong.

**Fix (unverified):** state the bound as an absolute extent per unit time (q/2 per step), drop the "five orders" line,
and record that the note's relative requirement is replaced, with the reason.

### E3 SHOULD-FIX. deferred_extent.md::§3 "Mass" and "Between applications": the per-reaction mass term doesn't bound what a component has pending

The mass term fires when *some* reaction has D ≥ D_m. That bounds each reaction's removal at ε_m of its reactant.
`Chemistry` does not refuse two reactions on one reactant: `chemistry.py` checks one transition per (reactant, kind)
at L378, but nothing does the same for reactions. With R reactions on one component, that component can hold
R·ε_m pending. `compete.py` (n = 0.5, φ = 10⁻², two reactions each just under D_m) gives 5.74×10⁻⁵ = 2ε_m.

Chains also break the bound. A reaction's yield may be another reaction's reactant (only self-yield is refused,
L215), and then that component's φ rises when the first reaction applies. That falsifies the mass bound's premise "φ
only falls". A chain also makes a deferred application differ from the coupled history by a second-order term, so
"that, and only that, is the error this design admits" overstates what the design delivers. Neither structure appears
in the NIST set (`pmma_25R1.fds`: PMMA1 and PMMA2 each have one reaction yielding MMA gas), but the format allows both.

**Fix (unverified):** either sum the mass term over the reactions that share a reactant, or refuse shared reactants and
chains in chemistry v2. Then state the chain error, or show it is excluded.

### E4 SHOULD-FIX. deferred_extent.md::§3 "the thresholds are O190 R2's sources": ε_m changes scale without a new derivation, and the sleep it buys goes unquantified

The source derives ε_m as a fraction of the *sample's* mass: `MAX_TRUNCATED_MASS` is 5×10⁻⁴ of the 5.74% lost "of the
sample". The design instead applies it to what the node holds *of one component* (ρ_s0·φ). For `PMMA1` at 3.5% of the
mass that is 28 times tighter, and nothing records it as a decision. The CLAUDE.md bar rule says a bar is derived from
its source; tightening is allowed, but an unrecorded re-scaling is not a derivation.

The consequence is a cost the design never states. Suppose `PMMA1` had a deferred regime at 25 °C: m = 1.73×10¹²
quanta a step, so the mass wake fires every 306 steps (153 s), or every 500 steps at 20 °C. Each wake moves a pure
`PMMA1` node by up to 0.023 K, which breaks the bitwise thermal equilibrium that §4's entry needs, and the object has
to step until it re-settles. "A cold object sleeps" may mean a duty cycle, and the design says nothing about one.

**Fix (unverified):** state the scale ε_m is judged at and derive it at that scale. Give the wake period and the
re-entry cost for the cited set, or mark it "measured at 6.1".

### E5 SHOULD-FIX. deferred_extent.md::§3 "Heat": w_r uses |ΔH_r|, which is not "the most heat its pending extent can carry"

A reaction's heat is authored at `heat_reference_k`, and `fire_solid.md` §5.1 (O190 R4) closes heats with Kirchhoff,
so the heat at the node's T is ΔH_ref + ∫(Σy·c_p − c_r) dT. On the repo's own synthetic fixture
(`tests/fixtures/fire/chemistry.yaml`, `pyrolysis_like`: 4.0×10⁵ J/kg at 600 K, T_cut 400 K), the heat at 400 K is
5.10×10⁵ J/kg and at 300 K it is 5.155×10⁵ J/kg, 1.28 to 1.29 times |ΔH_r| (`kirch.py`). The products' sensible heat
also enters `pyrolysate_out`.

**Failure scenario:** a node in the deferred regime carries up to about 1.29·ε_T of pending heat, and §8's ε_T test
passes only because it computes the weight the same way.

**Fix (unverified):** define w_r from the largest |ΔH(T)| over the reaction's deferred range [T_valid, T_cut), or
cite which T §4.2's heat sink uses.

### E6 SHOULD-FIX. deferred_extent.md::§8: some of the listed tests can pass without the mechanism

- **"The ledger balances every step with pending heat booked":** the design never defines the pending-heat store's
  value (mass removed by the exact update at X = D·q, times ΔH at which T?). If the build computes that store as the
  ledger's residual, the test can't fail. Give its value independently of the ledger.
- **"Sleep on against sleep off ... over a cold object for 10⁶ steps":** an object in the inert regime passes this
  trivially, because nothing changes either way, and by E1 the cited `PMMA1` likely has no deferred regime at all. The
  test has to name a reaction with T_valid < T at T < T_cut and m > 0. It must also assert that at least one wake
  happens (at 25 °C a `PMMA1`-like rate gives about 3,000). 10⁶ steps also needs the `slow` mark.
- **Deleting the capacity threshold** turns a test red only in a case where D_m > 2⁶², which needs n > 1 on a nearly
  spent node (n = 10, φ = 10⁻³). Name that case. Each of the mass and heat thresholds likewise needs its own case
  where it binds first.
- **Missing tests:** T_valid ≥ T_cut (E1), and two reactions on one reactant (E3).

### E7 NIT. fire_solid.md::§4.2 frozen-T update: the formula the design applies "with X = D·q" is written in ρ, without ρ_s0^(1−n)

§4.2 writes ρ_new = max(0, ρ^(1−n) − (1−n)kΔt)^(1/(1−n)), with depletion time ρ^(1−n)/((1−n)k). For r =
A·(ρ/ρ0)^n·ρ0·e^(−E/RT), the update in ρ is ρ^(1−n) − (1−n)·ρ0^(1−n)·kΔt. The formula is right only if ρ means φ, and
it is singular at n = 1. The note's §2 carries the ρ_s0^(1−n) factor and the design's §1 uses φ, but §3 "Applying" says
"φ by §4.2's exact update". This predates the branch, but this design now makes it the only update.

**Fix (unverified):** write §4.2's update in φ and give n = 1's exponential.

### E8 NIT. deferred_extent.md::§6 Budget: "the cited PMMA sets' three reactions"

The NIST-StMU-FSRI input §4.6 runs (`<worktree>/../_tools/macfp_pmma/pmma_25R1.fds`) has two reactions: PMMA1 and
PMMA2 each with `N_REACTIONS=1`, and PMMA3 inert. Two gives 7.68 MB. The Aalto set isn't on disk to check. 11.52 MB
is correct arithmetic and errs high; cite where "three" comes from.

### E9 NIT. deferred_extent.md::§2: m's conversion and the per-step loss

- When k·Δt ≥ 0.5, k·Δt/q ≥ 2⁶³ and can't be held in an int64 (numpy's float-to-int64 conversion there is undefined).
  So "a single step whose m would pass 2⁶² applies at once" has to be decided in float, before the conversion, and
  that path applies k·Δt, not D·q. State it.
- "At most q/2 per step" ignores the float error of k·Δt/q. That error (about one ulp of k from `exp`) exceeds q/2
  once k·Δt > about 2.4×10⁻⁴.

### E10 NIT. Retire list, stale text, and commit claims

- **§5's retire list leaves out:** `Reaction.rate_per_s`, which returns 0.0 below `t_cut_k` (`chemistry.py` L219–225)
  while the deferred regime needs k below T_cut; `MASS_LOST_AT_300_S` and `_Cut`; and the home of ε_m's derivation,
  which today lives only in `MAX_TRUNCATED_MASS` and its comment, and that constant retires. Also stale:
  `fuel_fields.py` L33–35 ("§4.2's truncation bound ... are both this") and `fuel_catalogue.py`'s module docstring.
  The names §5 does list all exist.
- **The note (status: ruled) contradicts the design** in two places:
  - §3.5 says "The chemistry format does not change", but the design's §6 makes chemistry v2.
  - §2 says the room-temperature validation "becomes moot for loss", but the design's §5 says it "matters more".
- **Known gaps:**
  - `cutoff-heat-bound-is-per-kilogram-of-the-object` still has `closes_at` "until it is ruled", though it is ruled.
  - `fire-s-cutoff-...-kinetics` has `closes_at` "the owner's ruling on §9", which O194 R4 has already given, while the
    design's §5 keeps the gap open for T_valid's citations.
- **Commit dd2ff9d** doesn't mention its cut to `fire_model.md` §3.1. The cut deletes "derives Arrhenius A and E",
  apparently to stay under the word budget.

## What I checked

- **Diff:** the full branch diff against origin/main (6e48771), and all three commit messages.
- **Code:** `fuel_catalogue.py` (the constants, `_cuts_negligible` and `_truncated`), `fuel_fields.py`, `chemistry.py`
  (REACTION ranges: n in [0, 10]; `rate_per_s`; the transition and self-yield checks; the v0 refusal), and the fixture
  chemistry.
- **Designs:** `fire_solid.md` §1.1, §4.2, §4.6 and §5.1, and `fire_model.md` §6.2 and §8.2.
- **Decisions and gaps:** O179, O190, and the four known gaps.
- **Prior review:** `reviews/fire_data/delta_physics.md` D2, which is the source of `PMMA1`'s A and E. I also checked
  `PMMA1` against MaCFP's `pmma_25R1.fds`.
- **Recomputed:** every number in §2, §3, §6 and §9.
- **Not checked:** the Aalto set, and any Maxim claims (none are made).
