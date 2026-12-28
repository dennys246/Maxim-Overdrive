# Physics and resolution: delta round on 5b PR (3b)'s fold of paper round 1

I read `fold.diff` (the text under review), the fold table, my round-1 report, and the owner sections as they stand
in the exported tree: `bodies.md` §3.1, §8.2 and §11; `sem_stimuli.md` §3.1, §4.1 and §7.4; `tile_and_client.md`
§2.1 and §2.3; O274, O277 and O279; the two Known gaps the diff touches; lesson 99; and the checklist items. I used
python3 for arithmetic only. No git, no network, and no papers read. The statuses below are mine, set from the tree
(O25).

## Status of round-1 findings

| Finding | Status | Evidence read in the tree |
|---|---|---|
| PHYS-1 (bar not derived for the partitioned scheme) | **fixed** | `bodies.md` §11 now reads "a higher-order or partitioned scheme (the exchange's one-step lag, §8.2) states its own term before measuring". "It is derived" is gone. §8.2 says "the coupling lags one law step"; O277 amendment 2a says "the lag is one law step, not one tick, so it shrinks as the step is refined". The checklist's core-node item says "refined with the step and its own term derived before measuring". Order 1 is reachable under this contract (my round-1 toy, where the lag scales with the step). |
| PHYS-2 (energy in flight) | **fixed** | §8.2 **exchanges**: "an initial per archetype; saved and digested". §8.2 warmth paragraph: "an exchange in flight counts as held". O277 C5 agrees. The checklist has plants for a zero exchange at join and for dropping the exchange from the checkpoint. The ledger bookkeeping closes: core −P and evaporation −E are booked at the write, P−E is held in flight, and the skin gains P−E at landing, so the net is −E. The join half adds a new defect (N1 below). |
| PHYS-3 (W under cadence N) | **fixed** | §8.2: "J landed per writer step". O277 amendment 2b. Checklist plant: "a cadence-N writer's exchange lands all its energy". |
| PHYS-4 (residual and its gate) | **fixed** | O274 is amended: irradiance is "its own named, unfunded signed term, so the `bodies` ledger closes and its residual stays a bug detector". §11's Conservation bullet and the checklist have the plant "double perfusion near a flame goes red". The red gate is world plus bodies in a named fire scene with a derived tolerance. The gate's balance is incomplete as written (N2). |
| PHYS-5 (full-area radiation) | **fixed** | O279 amendment 4. Tile §2.1 says "(derived; full-area radiation unsourced, O279)". The unsourced-values gap lists "the radiating area". §11's validation is against de Dear's whole-body h_r of 4.5 W/m²·K. Leftover (NIT, unchanged from round 1): the "about 260 W" figure is still taken at 37 °C, the core temperature, not the skin's. The validation bar itself has new problems (N3). |
| PHYS-6 (ε coverage; absorptivity 1.0) | **open, in part** | Fixed: tile §2.1 tags ε **S** and now uses ε. 18.5 × 0.5 × 0.98 = 9.07 kW, so "9.1 kW" is right, and 9,065 / 252,108 × 60 = 2.16 K/min, so "+2.2" is right. 2.1 × 0.5 × 0.98 = 1.03 kW and 0.2449 K/min, so "1.0 kW" and "+0.24" are right. Not fixed: the fold table says ε's coverage beyond 14 μm "is O279's gap's to carry". But neither O279 nor `known_gaps/warmth-s-unsourced-body-values.md` mentions the band, and neither mentions short-wave absorptivity toward a flame (10–18% of a 1100–1300 K flame's emission lies below 2 μm). The author's claim is not in the tree. It stays a NIT. |
| PHYS-7 (h_c per point) | **deferred** (set by me; the author had "open") | Reason: this is a validation miss that only the built plant can measure. §11 already requires "per-point convection ... against cited human data", and de Dear 1997 has per-segment values to compare against. Trigger: 3b's build step, the per-point convection validation. A miss ships as a Known gap with its number. |
| PHYS-8 (linearised vs exact secant) | **fixed** | O277 C4: "the exact secant per point (amendment 4)". §8.2: "the exact radiative secant per point against a fixed reservoir". The checklist's plant ("one fixed at rest") now matches. |
| PHYS-9 (lesson 99's 3×) | **fixed** | Lesson 99: "2.9× the convective loss, though with radiation the dry loss ... was 1.6× (566 W against 353 W, derived)". I recomputed both: old values (h 10, ε 0.95, 1.9 m²) give 566.3 W; new values (3.4, 0.98, 2.007 m²) give 353.4 W; the ratio is 1.60. The consequence sentence says 1.6× and is marked "a prediction". The title's "up to 3×" is about the numbers (10 against 3.4), so it is still true. |
| PHYS-10 (top test's completeness) | **fixed** | Tile §2.3: "Steps, re-rests, posture changes and join placements each refuse or hold on it". The checklist makes `room_for`'s assertion conditional on tests of all three vertical moves. |
| PHYS-11 ("computed once" and the lag dropped) | **fixed** | §8.2: "that perfusion less the point's evaporation, computed once. Tissue lands it at its next step, so the coupling lags one law step". `sem_stimuli.md` §4.1: "a body law lands their exchanges one law step late". |

**Totals:** 8 fixed, 1 open in part (PHYS-6), 1 deferred (PHYS-7). No finding was rejected.

## Recomputed figures in the diff

- **Tile §2.1:** 9.1 kW (+2.2 K/min) and 1.0 kW (+0.24 K/min) are correct; see PHYS-6. "About 260 W": 0.98·σ·(310.15⁴ − 288.15⁴) × 2.007 m² = 263.1 W, so the arithmetic is correct.
- **Checklist, "12 bodies on a 1 m ring create about 111 kW":** 12 × 9.3 kW = 111.6 kW. That is my round-1 figure, at absorptivity 1.0. At the tile's corrected 9.07 kW per body it is **108.8 kW**, which is 46% of the 234 kW radiant output, not 48% (N5). The ring count holds: 2π × 1 m / 0.5 m = 12.6.
- **Checklist, basal "45 W/m² over tile §2.1's 2.0 m² would be 90 W":** 45 × 2.0 = 90 W, so this is correct.
- **de Dear's h_r of 4.5 W/m²·K, against what the contract builds:** full-area radiation with the exact secant and ε 0.98 gives h_r = εσ(T_s² + T_a²)(T_s + T_a):
  - 5.87 W/m²·K at 34 °C skin and 15 °C air;
  - 6.01 at 34 °C and 20 °C;
  - 6.13 at 34 °C and 24 °C.

  The validation the fold writes therefore misses by **1.30× to 1.36×**, and that is known now, before any code runs (N3).

## New findings

**SHOULD-FIX N1: `bodies.md` §8.2 (warmth paragraph) and O277 C1/C5. The join-time steady solve changes the skin's stored energy, and no ledger term books it.**
- **What the fold says.** Amendment 5 has the applier write the archetype's initial `tissue.skin`. Tissue's first step then "solves the steady skin profile for the initial exchange".
- **The defect.** That solve replaces the stored skin temperatures. The energy change is Σᵢ Cᵢ·(T_solved,i − T_init,i). It is not a flux, and none of the signed terms in the ledger (one per term, "derived and not saved") books it. The contract does not say whether the ledger's baseline is taken before or after that first step.
- **Size.** The checklist puts the tissue node at about 72 kJ/K (unverified). A 1 K mean difference between the archetype's initial and the solved profile is then 72 kJ. That is a quarter of a basal hour (80 W × 3,600 s = 288 kJ), against a ledger tolerance that the checklist wants derived from rounding.
- **Failure scenario.** The ledger-closes test goes red on every join. If the builder quietly re-baselines after the first step, a real step-1 bug (for example, the zero-exchange plant landing in the ledger's window) is hidden instead.
- **Fix (unverified).** State in §8.2 that the ledger opens at the stores after tissue's first step, so the solve is initialisation, not a flux. Alternatively, book a named join term.

**SHOULD-FIX N2: O274 and `bodies.md` §11 (Conservation). The red gate's balance omits the boundary terms, so it can never flip at 6.1b.**
- **What the contract says.** "World plus bodies, without that term, is a strict red gate ... naming 6.1b's flame model (the χ_r split) as the step that flips it."
- **Two outflows that are in neither the world nor the bodies:**
  - Each skin point's convection and radiation go to a **fixed reservoir** (PH2-S1, `data/world/tissue.yaml`), not into cells.
  - Evaporation's latent heat goes nowhere, since the world has no vapour field (`known_gaps/sweat-evaporates-whatever-the-air-holds.md`).
- **Consequence.** World plus bodies is short by these terms whatever 6.1b does. The shortfall raises the same `AssertionError` as the irradiance imbalance.
- **Failure scenario.** At 6.1b the χ_r split lands, but the gate stays expected-failing, so the strict xfail never flips. Worse, a builder who tunes the scene until it does flip has fitted the tolerance to the reservoir loss. This is the "green without reaching its bar" case CLAUDE.md forbids. It also matters that bodies don't shade and overdraw stays "booked unfunded" after 6.1b (`sem_stimuli.md` §3.1), so a scene whose bodies overdraw the flame's share never flips either.
- **Fix (unverified).** Name the reservoir exchange and the latent loss as boundary fluxes in the gate's balance. Also require that the named scene not overdraw the radiant share.

**SHOULD-FIX N3: `bodies.md` §11 (Validation), O279 amendment 4 and the unsourced-values gap. The h_r bar has no tolerance, no conditions and no area basis, and its miss is already computable.**
- **No tolerance.** CLAUDE.md requires that a bar written from now on be derived from its source's error (here de Dear's measurement scatter) and written before the measurement. The fold writes "validated against ... 4.5 W/m²·K" with no tolerance, so whether the outcome is a miss is undefined.
- **No conditions or area basis.** h_r depends on the skin and air temperatures (5.87 to 6.13 W/m²·K across the plausible pairs above). The comparison must run at de Dear's chamber conditions and on de Dear's area basis: whole-body nude area, with self-view already folded into h_r. Neither is stated.
- **The miss is known now.** The full-area model gives about 1.3× de Dear's value at any plausible conditions. CLAUDE.md asks that a gap carry its numbers. The unsourced-values gap lists "the radiating area" but not the predicted overstatement of radiative loss (about 1.3×). Tile §2.1's "260 W" is overstated by that same factor.
- **Failure scenario.** At build, any tolerance chosen after seeing the 30% gap either swallows the gap, which loosens a band, or is chosen to fail, which makes it a round number. Either way the outcome bar is written after the measurement.
- **Fix (unverified).** State the bar's conditions, area basis and scatter-derived tolerance in §11 or the checklist now. Put the computed 1.3× into the gap.

**NIT N4: `bodies.md` §8.2. "Tissue's first step on a body" is not tied to saved state.**
- **The defect.** The steady solve fires once per body, but nothing in the contract says what marks a body's first step across a checkpoint. It could be the join tick, a saved flag, or something else.
- **Failure scenario.** A save taken in the tick after a join's records are applied, but before tissue steps, is restored. Tissue then solves (or doesn't) differently from the continuous run, and replay bit-identity breaks.
- **Also deferred: the join data test's conditions.** The archetype's initial exchange per point is steady only at one T_a and one set of initial effectors. The per-point split depends on the radiative secant, so it depends on T_a. The data test ("holds to warmth's steady value") must therefore name the `tissue.yaml` reservoir it holds against, and the core's balance (Σ perfusion = M) at the initial core.
- **Status.** Deferred to 3b's build step. Trigger: the checkpoint test restoring at the join tick, and the join data test. Both are mechanisms only code can check.

**NIT N5: `docs/plans/checklists.md` (Warmth's plant, O274 item). The "about 111 kW" figure is stale.**
- It is 12 × 9.3 kW, at absorptivity 1.0, which the same fold corrected in tile §2.1 to 9.1 kW per body. The consistent figure is about 109 kW (46% of the radiant output).
- Failure scenario: the Known gap copies 111 kW as its number, contradicting tile §2.1's owner figure.
- The gap's number is to be measured anyway, so this only matters if the figure is copied.

**NIT N6: `bodies.md` §8.2 (exchanges). How a landed exchange spreads over tissue's substeps is unstated.**
- Tissue substeps over (T−1, T] (`sem_stimuli.md` §4.1). "J landed per writer step" does not say whether tissue applies the J as one impulse on its first substep or as constant power across the tick's substeps.
- Energy is conserved either way. But the partitioned scheme's error term, which §11 requires before measuring, differs between the two.
- Deferred to 3b's build step. Trigger: the derivation of the partitioned term. It must name the choice it derives for.

## Not found

- No figure the diff states is wrong apart from N5.
- No unit error. Exchanges are J per landing, `tissue.skin` is K and h_c is W/m²·K, consistent across §8.2, O277 and tile §2.1.
- No cross-grid obligation made impossible. Tissue and warmth read no cells, and the radiation and contact cross-grid tests are unchanged.
- I did not check word budgets, and I did not read de Dear 1997. Its 4.5 W/m²·K and its area basis are as the fold reports them, at the abstract.
