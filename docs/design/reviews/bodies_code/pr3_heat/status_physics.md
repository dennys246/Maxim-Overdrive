# Physics and resolution: O25 status check on 3b's fold of the delta round

I read the tree at the fold commit (`bodies.md` §8.2 and §11, O274, O277, the two Known gaps, the checklist's
"Warmth's plant" item, tile §2.1), the fold table's last section in `fold.md`, and my `delta_physics.md`. I used
python3 for arithmetic only. No git, no network. The statuses below are mine, read from the tree (O25).

## Statuses

| Finding | My status | Author's status | Evidence read in the tree |
|---|---|---|---|
| PHYS-6 remainder (ε beyond 14 μm; short-wave absorptivity) | **fixed** | fixed | The unsourced-values gap's title now ends "radiating area and emissivity band". Its bullet says: "ε 0.98 is Steketee's (1973, read secondhand) to 14 μm, yet about 47% of 34 °C skin's own emission lies beyond 14 μm, and 10–18% of a 1100–1300 K flame's below 2 μm, where skin absorbs short-wave at an unsourced value (derived fractions, Planck; PHYS-6)". Both fractions recompute (below). |
| N1 (the join solve's energy is unbooked) | **fixed** | fixed | §8.2: "the join's steady solve books a join term". O277 C5: "the join's steady solve is a join term". Checklist: "the join term closes the ledger at join (delta Physics N1)". |
| N2 (red gate can't flip) | **fixed**; the overdraw part is **deferred** (in the tree) | fixed (Q-A) | O274: "World plus bodies, without that term and with two named boundary outflows (the exchange with `tissue.yaml`'s fixed reservoir and sweat's latent heat, which reach no cell), is a strict red conservation gate". §11 says the same: "with the reservoir exchange and latent heat as boundary outflows". The overdraw part is deferred in O274 amendment 2: "Overdraw left unfunded after 6.1b is deferred, its trigger 6.1b's χ_r split". It has a name, a reason (6.1b's flame model is what gives a share to overdraw) and a trigger. |
| N3 (h_r bar: no tolerance, conditions or area basis; the miss already computable) | **fixed** | fixed | Checklist: "validated against de Dear 1997's whole-body h_r 4.5 W/m²·K (O279) at de Dear's conditions and area basis, its tolerance derived from de Dear's scatter before measuring (delta Physics N3), a Known gap if it misses (predicted 1.30–1.37×)". The gap carries "5.87 W/m²·K at 34 °C skin and 15 °C air, 6.16 at 25 °C air, 1.30× to 1.37× de Dear's, about 52 W too much loss at 15 °C". All of these recompute. |
| N4 (first step not tied to saved state; the join data test's conditions) | **fixed** for the first step. The data-test conditions stay **deferred** (my delta status, trigger in the tree), but their content isn't written | deferred to the build | O277 C1 (amendment 6, Q-C): tissue "on a body's join tick solves the steady profile ... no saved flag, no archetype initial". §8.2: "tissue, at step 3 of the join tick, solves the steady skin profile". Checklist: "a checkpoint taken on the join tick restores bit-identical (Wire W-2)". This is contract now, not deferred. The second half's trigger is in the tree: "a data test holds each archetype's initial exchange to warmth's steady value". That line doesn't name the `tissue.yaml` reservoir or the core balance Σ perfusion = M it holds against. This is one build-checklist line below. |
| N5 (111 kW stale) | **fixed** | fixed | Checklist: "12 bodies on a 1 m ring create about 109 kW at ε 0.98, 46% of the source's radiant output". |
| N6 (impulse vs spread over substeps) | **deferred** | deferred to the build | Checklist: "Deferred here by the delta round: whether a landed exchange enters at tissue's first substep or spread over the step, stated with the partitioned scheme's term (Physics N6)". Reason: a mechanism the derivation fixes. Trigger: the partitioned term's derivation, which §11 requires "before measuring". |
| PHYS-7 (for the record) | **deferred** (unchanged) | deferred to the build | Checklist: "per-point convection against de Dear's per-segment values (PHYS-7)". §11 Validation bullet. |

**Totals:** 6 fixed (PHYS-6, N1, N2, N3, N4's first half, N5) and 2 deferred (N6, PHYS-7). Two parts are also
deferred with their triggers in the tree: N2's overdraw and N4's data-test conditions. None is open and none
rejected. My statuses agree with the author's, except that I mark N4's first half fixed where the author has it
deferred (the Q-C ruling made it contract).

## Recomputed numbers

Inputs: ε 0.98, σ = 5.670374e-8, skin at 34 °C (307.15 K), A = 2.007 m². The radiative coefficient is
h_r = εσ(T_s² + T_a²)(T_s + T_a).

- **h_r at 15 °C air:** 5.868 W/m²·K, which is **1.304×** de Dear's 4.5. This matches the gap's 5.87 and 1.30×.
- **h_r at 25 °C air:** 6.163 W/m²·K, which is **1.370×**. This matches the gap's 6.16 and 1.37×. My delta had used 24 °C (6.133, 1.363×); the gap's choice of 25 °C is the right end.
- **Excess loss at 15 °C:** (5.868 − 4.5) × 2.007 × 19 = **52.1 W**. This matches "about 52 W".
- **Planck fraction of 34 °C skin's emission beyond 14 μm** (λT = 4300 μm·K): **46.7%**. This matches "about 47%".
- **Fraction of a flame's emission below 2 μm:** 10.1% at 1100 K, 14.0% at 1200 K and 18.3% at 1300 K. This matches "10–18%".
- **Ring:** 12 × 9.065 kW = **108.8 kW**. Against 234 kW (χ_r 0.3 × 780 kW, round-1 figure) that is **46.5%**. This matches "about 109 kW" and "46%". Tile §2.1's per-body figure also holds: 18.5 × 0.5 × 0.98 = 9.065 kW.

No number the fold added is wrong.

## BLOCKER

None. The contract conserves energy: the join term, in-flight exchanges counted as held, irradiance as a named
unfunded term, and two named boundary outflows in the gate. The O274 gate can now flip at 6.1b in a scene that
doesn't overdraw. Overdraw is the deferred case, and its trigger is that same step. I found no wrong number in the
contract.

## For the build checklist

- **N4's data test:** name the conditions it holds against: `tissue.yaml`'s T_a and h_c, the exact secant at that T_a, and the core balance Σ perfusion = M at the initial core. Then "warmth's steady value" is one value per archetype and reservoir.
- **Join term baseline:** with no archetype initial `tissue.skin` (Q-C), define the join term against a stated reference. That reference is the solved profile's stored energy as the body's opening content, against which the ledger opens. Otherwise the term's value is ambiguous, though energy is not at risk.
- **Tile §2.1's "about 260 W":** this is still at 37 °C (the core), not skin. The gap's full-area figure at 34 °C skin and 15 °C air is 224 W (5.868 × 2.007 × 19). This is the PHYS-5 leftover NIT, unchanged. Re-derive it when the plant's measured number replaces the prediction.
- **Choosing the named fire scene for the O274 gate:** check before writing the gate that its bodies' absorbed power stays under the flame's radiant share. Otherwise it won't flip at 6.1b, for the deferred overdraw reason.
