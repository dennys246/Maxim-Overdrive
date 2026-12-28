# Physics and resolution: paper round 1 on 5b PR (3b)'s owner-section edits (6599d348)

I read the charter, the O274–O279 records, every owner section the diff touches (bodies §8.2 and §11, sem_stimuli §2.3, §3.1 and §7.4, sim_core §5.1 and §9, tile §2.1 and §2.3), the edited checklist items, the new Known gap and lesson 99. I used python3 for arithmetic only. That included a two-node toy (scratchpad `p3b_sim.py`, `p3b_join.py`) using §11's moved illustrative constants: core 231.7 kJ/K, skin 13.3 kJ/K, perfusion 20 W/K, surface 30 W/K, M 80 W, T_a 15 °C, 600 s. The toy's results come from my scheme and initial conditions, not from the branch's code.

## Recomputed tile §2.1 figures

- 84.6 × 2,980 = 252,108 J/K. "252 kJ/K" is correct.
- 0.98·σ·(310.15⁴ − 288.15⁴) × 2.007 m² = 263.1 W, so "about 260 W" is correct as arithmetic. With the old ε and area (0.95, 1.9 m²) it is 241 W, matching the old "240 W". PHYS-5 below questions the inputs.
- 9.3 kW / 252.1 kJ/K = 2.213 K/min, so "+2.2 K/min" is correct.
- 1.0 kW / 252.1 kJ/K = 0.238 K/min, so "+0.24" is correct for 1.0 kW. But 1.0 kW is itself rounded from 2.1 × 0.5 = 1.05 kW, which gives 0.250 K/min (see PHYS-6).

## Findings

**SHOULD-FIX PHYS-1: bodies.md §11, the core-node bar.** §11 says the bar "is derived for warmth's partitioned scheme (O277's one-tick exchange lag)". But the only bar it states is still the single-step first-order term (Δt/2)·∫|T″| dt, and nothing has been derived for the partitioned scheme. The checklist even says the derivation comes later, "before measuring". The defect is that this formula is not a bound for a lagged scheme: the lag adds a splitting term, roughly the coupling times one step times the rate of change of the skin, and the formula has no such term.
- Toy result at 0.2 s. Tissue runs first and lands last tick's exchange; warmth then updates the core with backward Euler against the new skin and writes the exchange. The core error against the closed form, as a fraction of the core bound, is 0.82× with initial core/skin 37/37 °C, 0.96× at 37/35, 1.16× at 37/33 and 1.55× at 36/30. A variant with an explicit core update exceeds the bound in all four cases (up to 2.5×). Joint backward Euler stays within it, at about 0.2×.
- The lag is also undefined: one tick, or one law step. §11 refines "the law's step apart from the 0.1 s tick through `simcore.verify`". If the lag stays at one 0.1 s tick while the step is refined below it, the error has a floor and "observed order 1" cannot be reached. In my toy, where the lag scales with the step, order 1 does hold.
- Failure scenario: correct code fails the stated bar, and the only routes to green are loosening it (forbidden) or a re-derivation after measuring (B30 forbids that too).
- Fix (unverified as wording; the toy supports the substance): state that the partitioned scheme carries its own term, as "a higher-order scheme" already must, and that the lag is one law step. Remove "It is derived" until the derivation exists.

**SHOULD-FIX PHYS-2: bodies.md §8.2 and O277 C1/C3, energy in flight in `warmth.skin`.** With the one-tick lag, warmth debits the core at tick n and tissue credits the skin at n+1, so one tick of perfusion (less evaporation) sits in `warmth.skin` across every tick boundary. The design states `tissue.skin` as "saved and digested" but gives `warmth.skin` no save or digest status, and no value at `join`. `contact_exchange`, the precedent §8.2 cites, is explicitly "saved" (sim_core §5.1). Three ways this fails:
- **Join.** The applier writes `tissue.skin` at the steady profile, but `warmth.skin` starts at 0. On the first tick the skin gets no perfusion and steps down by P·Δt/C_skin, about 80 W × 0.1 s / 13.3 kJ/K = 6.0 × 10⁻⁴ K (toy: −5.99 × 10⁻⁴ K after 1 s, persisting). That breaks the PH2-N3 check ("doesn't move in its first second") at any tolerance below that.
- **Save and load.** A checkpoint that drops `warmth.skin` loses P·Δt per body. The restored run then diverges from the continuous run, breaking replay bit-identity, and the ledger is short.
- **Leave and ledger timing.** `leave` drops the in-flight energy. And "booked when it lands" means the `bodies` ledger cannot close at a tick boundary unless the in-flight term counts as a store.

Fix (unverified): declare `warmth.skin` saved and digested, give it a defined value at `join` (the steady exchange), and book in-flight energy as held.

**SHOULD-FIX PHYS-3: O277 C3 and bodies §8.2, an exchange in watts versus cadence.** `warmth.skin` is a power (W), and tissue "sums every exchange registered into its field, then resets it" every tick. C3 is the general rule for any need: "A need declares exchange fields into a body-law field". A cadence-N writer debits its own store over N ticks but posts one wattage that tissue lands once for 0.1 s and then resets. That under-delivers the energy by a factor of N.
- Failure scenario: §11's own plant, "a cadence-N law", or any future need at cadence > 1 that writes an exchange, creates or destroys (N − 1)/N of the exchanged energy. The ledger term "booked when it lands" records the shortfall as real.
- Fix (unverified): make the exchange's unit J per landing, or require the writer's cadence to match the reader's.

**SHOULD-FIX PHYS-4: O274, sem_stimuli §3.1 and the checklist, the residual and its gate.**
- **The claim.** "Every watt a body absorbs is created" is correct, given that `HeatSource` deposits all its power into cells and bodies don't shade. But the imbalance is in the world-plus-bodies balance, not in the `bodies` ledger. If irradiance is booked as a signed term, the `bodies` ledger itself closes.
- **Magnitude.** At 1 m in the flaming phase, one body creates 9.3 kW: 1.2% of Q̇ and 4% of the 234 kW radiant output (χ_r 0.3 × 780 kW). Because bodies don't shade, it adds per body: 12 bodies around a 1 m ring (6.3 m of circumference at 0.5 m each) create about 111 kW, 48% of the radiant output. The Known gap needs that scenario dependence and must name its scenario.
- **The gate is ambiguous.** The checklist's existing plant "drop the metabolic source, and the `bodies` ledger's residual goes red" uses the same residual as an alarm. O274 makes that residual non-zero by design whenever a flame is present. A strict red conservation gate whose narrowest `raises=` is `AssertionError` stays "expected-failing" for any new conservation bug too. That is exactly the "green without reaching its bar" case CLAUDE.md forbids.
- Failure scenario: a dropped perfusion or evaporation term in a fire scenario hides inside the expected residual. The gate stays xfail and no test goes red.
- Fix (unverified): book irradiance as its own named, unfunded term. A passing test asserts the ledger closes when that term is counted. The strict red gate asserts that world plus bodies closes without it, in a named scenario with a derived tolerance.

**SHOULD-FIX PHYS-5: tile §2.1, the radiation figure and the per-point radiative sink over the full DuBois area.** "About 260 W" applies εσ(T⁴ − T_a⁴) to the whole 2.007 m², at 37 °C, which is the core temperature rather than the skin's.
- A standing body's effective radiating area is about 0.7 of the DuBois area, because limbs and trunk see each other. I recall de Dear 1997, the same source cited for h_c, reporting about 0.725 standing; that is unverified, I did not read it. At 0.725 the figure is 191 W; at a mean skin of 34 °C it is 224 W over the full area, or 162 W with the factor.
- Failure scenario: tissue's per-point radiation, summed over every skin point's area, overstates radiative loss by about 1/0.725 ≈ 1.38. The plant's idle steady state and the stand-in's set point are then calibrated to a cooling that doesn't exist, which is the very error lesson 99 warns about.

**NIT PHYS-6: tile §2.1 and O279, ε and absorption.**
- **ε used as total emissivity.** Steketee's 0.98 is spectral, over about 2 (or 3) to 14 μm, and is used as a total emissivity. Only 54% of a 310 K black body's emission lies in 2–14 μm (computed). The other 46% lies beyond 14 μm, where the cited value says nothing. The value is probably still high there, but it is unsourced over that band, and the table's "Steketee 1973" tag overstates its coverage.
- **Absorption of flame radiation.** 10% (at 1100 K) to 18% (at 1300 K) of the flame's emission lies below 2 μm, where skin absorptivity is lower and depends on pigmentation. So ε is not the flame absorptivity either.
- **The derived figure uses neither value.** "Absorbed over 0.5 m², 9.3 kW" is 18.5 × 0.5, i.e. an absorptivity of 1.0. The table's ε 0.98 would give 9.07 kW.
- **Rounding.** "+0.24 K/min" comes from 1.0 kW, itself rounded from 1.05 kW, which gives 0.25 K/min.

**NIT PHYS-7: tile §2.1 and the per-point convection reservoir, h_c 3.4.** de Dear's 3.4 W/m²·K is a whole-body mean for a standing manikin in still air, at that study's skin-to-air temperature difference. It is used at every skin point, in every posture, and beside a fire whose induced flow is not still air. The same study gives per-segment and seated values. Summed over the whole area the mean is consistent; per point (the head, the hands: thermo_skin pooling by region) it is not. §11's validation of "per-point convection" will meet this.

**NIT PHYS-8: O277 C4 versus the checklist, the radiation form.** C4 says "linearised radiation to a fixed reservoir". The checklist demands "the exact secant coefficient (plant: one fixed at rest)" go red. A linearisation fixed at 34 °C skin understates the exact flux by 3.0% at 40 °C, 5.5% at 45 °C and 12% at 60 °C (computed). An implementer following the decision record builds the thing the plant must catch. bodies §8.2, the owner section, states neither form.

**SHOULD-FIX PHYS-9: lesson 99 overstates the cooling error.** "2.9× too fast a cooling" and "a body cooling 3× too fast" describe the convective coefficient ratio, not the body's cooling. Total dry loss at 34 °C skin in 15 °C air is 566 W with the old numbers against 352 W with the new: 1.6× (1.9× with a 0.725 radiation factor). Lessons are the evidence base for pushbacks to Maxim, and an overstated number there violates the brutal-honesty rule. The same cut applies to "2.9× too fast" in the evidence sentence.

**SHOULD-FIX PHYS-10: O276 and tile §2.3, the top test's completeness.** The predicate itself is sound. It is a binary geometric test on the authored extent in metres, independent of grid, not a threshold on a cell mean, so it does not conflict with reconstruct-then-integrate. But O276 turns `room_for`'s top-face skip into a loud assertion on the claim that "no standing body can now reach it". That holds only if every path that raises a head tests the top. §2.3 also lets bodies re-rest on topology changes (O224 R10, O237 R1), and posture changes and `join` placement move heads too; none of these is stated to apply the blocked predicate.
- Failure scenario: a client `imagine`s a slab under a body standing on a roof near the extent's top. Re-rest lifts the head above the top, and the next `room_for` asserts, crashing the server on client input.
- Unverified against the code. The contract should state that every vertical move (re-rest, posture, join) is refused or clamped by the same top test.

**NIT PHYS-11: bodies.md §8.2, a cut not on the coordinator's list.** The old warmth paragraph ended "So each store has one writer, and perfusion is computed once", and said that tissue resets the exchange "on its next step". Both are gone:
- "Computed once" (the same P debits the core and credits the skin) is now held only by §8.2's generic "ledgered antisymmetrically" and the checklist plant "compute perfusion in tissue too": a test without its design sentence.
- The lag itself is no longer stated in its owner section, §8.2. It appears only by reference in §11 ("O277's one-tick exchange lag") and in the decision record, which is the definition gap behind PHYS-1.

## Required check: the trimmed sentences

- **bodies §11, the worked figures moved to `reviews/bodies_code/pr3_heat/joint_scheme_figures.md`.** They were "Derived, for an illustrative body". No module depends on them: the checklist cites them as figures to re-derive and now points to the new file, and the plants (10× capacity, cadence-N) stay in the checklist. The rule words "bar" and "before measuring" stay in §11. Nothing that is contract left the design. The defect is the sentence that replaced them (PHYS-1).
- **sim_core §9, "loads (they never outlive their record)".** "Never" was removed, but the rule is still stated at its owner, sim_core §5.1 ("No load outlives its record."). Not dropped.
- **tile §2.3, the fuel-bed sentence.** "counts as solid while its remaining fuel fraction is above zero" became "is solid while any fuel remains". Same predicate; no rule word involved. The scoping "counts as" is lost, so it now reads like a statement about the cell's material rather than about the predicate (NIT). The threshold on a cell's mean fuel was already there before this edit and was not touched.
- **tile §2.1, "(2026-11-21)" and "therefore".** A supersession date and a connective; no rule. The Convection bullet still carries its date.
- **sem_stimuli §3.1, the overdrawn-absorption sentence.** "Absorption overdrawing a flame's share is a ledger residual, never a prorated flux" became "Overdrawn absorption is a residual, never a prorated flux". "Never" is kept, so the rule stands. But what is overdrawn ("a flame's share") is gone, and the word "residual" now collides with O274's residual in the sentence before it (NIT, and it feeds PHYS-4).
- **sem_stimuli §3.1, "245 kJ/K".** Replaced by "the tile's heat store", so the number now has one owner, tile §2.1, at 252 kJ/K, and the checklist points there too. No number lost.
- **sem_stimuli §3.1, "in the body law".** The stand-in's home now lives at bodies §8.2 ("its module holds the stand-in controller"), consistent with the step split in aae00927. No rule word lost.
- **Not on the list: bodies §8.2's "each store has one writer, and perfusion is computed once".** Rule words "each" and "once" were dropped (PHYS-11).

Every number another module depends on (252 kJ/K, h_c, ε, basal 80 W, member 8's dtype and order) is still in a design document. The figures moved to reviews/ are illustrations, not contract.

Not found: a save or digest status, or a `join` value, for `warmth.skin`; any statement of whether the lag is one tick or one law step; a derived error term for the partitioned scheme; a named scenario or tolerance for O274's gate; any design text requiring re-rest, posture change or `join` to pass the top test; an effective radiation area factor anywhere in the body's radiation contract; the irradiance Known gap itself (the checklist defers it to the build). I did not check the word budgets (outside my lens), and I did not read the cited papers, so the de Dear radiation area factor above is from memory and unverified.
