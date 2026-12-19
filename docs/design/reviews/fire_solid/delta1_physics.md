## Physics: delta round 1 on the amendment at 4f9dfe0b (diff 82452e6..4f9dfe0b)

I read `git diff 82452e6 4f9dfe0b` in full (`fire_solid.md`, the 6.0b, 6.1 and step 9 plans, `checklists.md`, O215–O220),
`amendment.md`, my prior round `status_physics.md`, `world_model.md` §1.1, §3 and §8, and `data/materials/core.yaml`.
Statuses come from the tree, not from amendment.md's "Where" column. I ran three scripts with the worktree's venv (numpy
2.5, scipy 1.18); method under "To rerun". (1) `skin.py`: P-S9's 1D model with the skin on top of the cell, at 25 mm,
50 mm, O217's 3√(α·1,500 s) and 100 mm, dx 0.2/0.1/0.05 m, t = 600, 1,500 and 3,600 s, for P-S9's concrete (k 1.4,
α 6.8×10⁻⁷) and the shipped one (k 1.7, α 8.05×10⁻⁷). It reports the flux, the stored energy and the top cell's
temperature against the closed forms. `finite.py` runs the same model on a 0.4 m body with an insulated back.
(2) `heater.py`: §6's non-uniform heater row with a convex, a concave and a linear 25 → 50 kW/m² profile over 0.3 m,
exact averages against centre sampling, two ignition-time models, and three planted defects, at ℓ = 0.02 and 0.01 m.
(3) `flame.py`: a 1D in-depth-absorbing solid run as §6's flame-path row, checked against the semi-infinite closed form
for an exponential source, with two planted defects (q''_fl at the surface; convection kept on while flaming).

### Status table

| Id | Status | Evidence |
|---|---|---|
| P-B2 | open | Half fixed. `fire_solid.md` §6 line 431 now puts the gradient "along the strips' length", which answers the axis half: in `heater.py` an off-by-one index (clamped) and a halved area transfer turn the row red in 5 of 6 and 6 of 6 configurations. **The quadratic doesn't catch centre sampling**, which the row (line 431) and `6_1_solid.md` item 7 ("indexing, area transfer and centre sampling each turn it red") both claim. For any quadratic, the exact segment average minus the centre value is c·ℓ²/12. A monotone quadratic from 25 to 50 kW/m² over 0.3 m has c = 25/0.3² kW/m⁴ at most, so the difference is 9.26 W/m² at ℓ = 0.02 m and 2.31 W/m² at 0.01 m, 0.04% of the smallest flux (measured, and equal to the formula). The 25/50/75% times moved by at most 0.14 s against a bar of max(1 s, 5%). With centre sampling planted, halving passes and the run also matches the exact-average reference, in all four quadratic configurations. Two more gaps. 0.3 m is a whole number of both 0.02 and 0.01 m segments, so §1.2's remainder segment never appears. And with equal-area strips, an indexing bug that permutes segments (a cyclic shift) leaves every area-quantile time unchanged (measured). **Failure scenario:** 6.1 samples the heater at segment centres; the gate stays green and the shipped code breaks CLAUDE.md's "never by whether the cell centre is inside" rule unseen. A smooth profile at 0.3 m scale can't separate the two; that needs structure at segment scale, such as a step inside a segment (unverified). |
| P-B3 | open | Half fixed. The site is now contract: `fire_solid.md` §4.4 lines 232–233 put the flame flux "in depth with the heater's κ (O220)"; §6 line 432 and `6_1_solid.md` item 4 add the flame-path gate; §4.6 line 299 points to it. `flame.py` confirms the reference is a real closed form when the absorption is Beer–Lambert, the solid is inert and semi-infinite, and losses are off. The solver matched T_s(0,t) = (q/k)[2√(αt/π) − (1 − e^{κ²αt}erfc(κ√(αt)))/κ] within 2.8×10⁻⁴. It also confirms the row can fail for a misplaced deposit: q''_fl at the surface moved T_s by 25.6 K. **The row can't fail for "convection left on"**, its second named failure and P-B3's own failure scenario. The row runs with "losses off", so h_c = 0 before and after the flash, and a solver that keeps convection on while flaming multiplies zero. Measured: with that defect planted, the full run equals the superposed run to 3.9×10⁻¹² K. **Failure scenario:** 6.1 keeps h_c on while flaming. Every §6 row stays green, the error is fitted into q''_fl, and TP2 then applies it to every flaming part. A check that can fail exists, verified in `flame.py`: run with a constant h before the flash (still linear) and require that, after the flash, the stored-energy gain equals the absorbed input. That gave 1.000000 correct against 0.880 with the defect planted (the ratio is blind to the surface deposit, so it adds to the superposition check rather than replacing it). |
| P-S9 | fixed | §3.2 lines 174–177 and O217: the skin is at least 3√(α·1,500 s) deep, on top of the cell. Its far node couples to the cell mean. §6 line 434 checks k·ΔT/√(παt) at 600 and 1,500 s against a derived bar, and `6_0b_fuel_objects.md` item 2 carries the convergence study against that closed form. Flux reproduced (fraction of the closed form at 0.2/0.1/0.05 m): 25 mm on top 0.673/0.752/0.859 at 600 s, P-S9's exact numbers; 50 mm at 1,500 s 0.880/0.916/0.959 (the author's 0.88, 0.92, 0.96); 95.8 mm 1.0001 at 600 s and 0.9998/0.9999/0.9999 at 1,500 s, within 0.02% as claimed; 100 mm 1.000. On the shipped concrete (104 mm) the results are the same to four places. The flux defect P-S9 named is gone. The placement's other effect, on the cell field, is a new finding (NF-D1). |
| NF1 | open | As P-B2: the quadratic leaves centre sampling within 0.14 s of the exact average (measured), so the row still can't detect it. |
| NF2 | fixed | §4.4 lines 232–233: q''_fl is absorbed in depth with the heater's κ (O220). It is one site for both fluxes, and κ → ∞ gives pine's surface absorption (§4.1). The §6 flame-path row detects a surface deposit (25.6 K, measured). |
| NF3 | fixed | `6_1_solid.md` item 7 now lists "§4.5's 1.1·m''_ext margin" among the bars to derive before measurement, never wider without the owner's ruling, or to put on B30 in 6.1's commit. That answers the failure scenario (nothing asked 6.1 to derive it). The number in §4.5 stays round until then, as for §6's other old bars. |

**Counts:** 3 fixed (P-S9, NF2, NF3), 0 deferred, 0 rejected, 3 open (P-B2, P-B3, NF1).

### New findings

**NF-D1. BLOCKER. `fire_solid.md::§3.2` "The skin" (O217's "on top of the face's cell"): under a contact the cell
field stays near ambient, against the closed form, and no §6 row reads it.** With the skin on top, the heat that
crosses the contact is held in the skin (Δ(skins)) and reaches the cells only through the far node, about 96–104 mm
of material away. The real top cell is the first 0.05–0.2 m of the body itself. Measured top-cell temperature as a
fraction of ΔT, against the exact mean of the erfc profile over that cell (`skin.py`, P-S9's concrete, 0.2/0.1/0.05 m):
600 s, 0.000/0.000/0.000 against 0.114/0.228/0.437; 1,500 s, 0.001/0.002/0.007 against 0.180/0.356/0.598; 3,600 s,
0.012/0.035/0.078 against 0.279/0.510/0.726. The shipped concrete is the same within 0.03. The flux and the total
energy are right (E/E_cf = 1.0000 to 1,500 s); where the energy sits is wrong. That breaks world_model §3's "integrate
upward": the cell mean is no longer the integral of the reconstructed profile over the cell. O217's "Cost, named" books
the doubled capacity but doesn't name this. **Failure scenario:** a slab burns on a concrete floor for 1,500 s with its
underside at about 500 K above ambient. The true top 0.05 m averages about 300 K above ambient, past `core.yaml`'s
`degrade_above_c: 300` for concrete; the model's cell rises about 3.5 K. Every consumer that reads cells sees a cold
floor: today's damage law, heat's lateral conduction, region reductions and NPC sensors. Every §6 contact row passes,
because the contact closed form (line 434) checks flux only and the straddle (line 433) checks total floor heat. This
is a verification miss against a closed form on a field the world reads, shipped by 6.0b. It isn't a future bar. A
§6 row that grades the cell means under a contact against the erfc profile's cell averages would go red today (measured
above). Whether to keep the placement, with this as a named Known gap and a strict red gate, or to place the skin
inside the cells, is the owner's call; I propose no design.

**NF-D2. SHOULD-FIX. `fire_solid.md::§6` "Flame path" (and `6_1_solid.md` item 4): the conditions that make the reference
a closed form are incomplete.** Superposition and the closed form hold only for a linear, inert problem: no reactions
(Arrhenius is non-linear, and pyrolysis at flash is normal), losses off, constant k and c, and in-depth absorption
that is a fixed source profile. The row states the last three but not "inert". §4.1 implements FDS's "two-flux" model;
if that carries in-depth emission (σT⁴ inside the solid, which I didn't check in the Technical Reference Guide), losses
off must switch it off too, or the problem isn't linear. The row also says "against the heater solution", which can be
read as our own solver's heater run. That is a superposition self-check, exact to 4×10⁻¹² K for any linear scheme
(measured), not a closed form; O220's title says "closed form". **Failure scenario:** 6.1 builds the row as a
self-superposition on a reacting slab and calls it verification. The row then either can't pass (non-linear), or passes
while proving only that the operator is linear. Naming the closed form (§3's formula above, or the finite-slab series)
and "inert" closes it.

**NF-D3. SHOULD-FIX. `fire_solid.md::§6` "Non-uniform heater" and `6_1_solid.md` item 7: correct code can fail the row's
bar, and the bar's derivation doesn't name the cause.** A segment flips whole, so an area-quantile time is quantised to a
segment, an error first-order in ℓ. In `heater.py`, correct code under the concave profile with a 10 kW/m² critical flux
gives 52.74 s at ℓ = 0.02 m against 50.18 s at 0.01 m for 75% ignited area, 5.1% against max(1 s, 5%). The other three
configurations pass, with margins of 2–3%. Item 7 does say to derive this bar from the scheme's error; it should name the
segment quantisation (about ℓ·|dt_ig/dx| at the quantile) as that error, or the derived bar comes from the conduction
scheme and the row flakes with the material. Unverified on the real solid; the models are t_ig = C/(q − q_cr)².

**NF-D4. NIT. `fire_solid.md::§3.2` and O217: t_h = 1,500 s is the cone's longest run, not the longest contact in the
world.** Past it, the dx dependence O217 removes comes back: flux 0.971/0.981/0.992 of the closed form at 3,600 s
(0.2/0.1/0.05 m, measured). A slab burning on a floor isn't bounded by §4.6's run length. If 1,500 s is meant to bound
world contacts, the design should say so. Otherwise the error past t_h belongs in a Known gap with these numbers.

**NF-D5. NIT. `fire_solid.md::§3.2` "Why" and "about 96 mm for concrete": the numbers are for a concrete the game
doesn't ship.** 96 mm and 39·ΔT come from k 1.4 W/m·K and α 6.8×10⁻⁷ m²/s (P-S9's model). `data/materials/core.yaml`'s
concrete is k 1.7, ρ 2,400, c 880: α 8.05×10⁻⁷, a skin of 104 mm and 43.6·ΔT at 600 s. The rule is stated in α, so
nothing breaks, but a builder who takes "96 mm" as the number sizes the shipped concrete's skin 8% short. Steel in the
same table needs 0.42 m, deeper than a minimal 0.4 m steel feature. `finite.py` shows the flux unaffected to 1,500 s
and +7% at 3,600 s on a 0.4 m steel plate, so it only matters past t_h.

**Out of my lens, seen in the diff (for the Executor reader):** `6_1_solid.md`'s exit test is broken. The amendment
reflowed its fenced block into five prose lines (`` ```bash set -e test -f … ``), so it no longer runs as a script and its
comments now swallow commands. I didn't check O218's coupled-solve numbers beyond the flux-once half (the object at 458.5 K
and 79.2 kJ/m² reproduce with the skin node frozen at ambient). A coupled backward-Euler solve is an M-matrix, so its
bounded result is a property of the scheme, not an accident of the capacities tried.

### To rerun

Scripts and outputs are in `_durable/fire_solid_delta1/delta_physics/` (`skin.py`, `finite.py`, `heater.py`,
`flame.py`, each `*_out.txt`); they are not committed. Method:
- **skin.py:** P-S9's model. A unit-area column; backward Euler with dt 0.05 s and a banded solve; the surface held at
  ΔT = 1 through k/(h_n/2). Skin nodes are about 0.5 mm, linked by k/h_n with capacity ρc·h_n. The far skin node links to
  the first cell's centre through k/(h_n/2 + dx/2), reading A (on top). Cells of dx, linked by k/dx, run to 1.5 m. The
  outputs are the flux over k/√(παt), the stored energy over 2k√(t/(πα)), and the top cell's T against the mean of
  erfc(z/2√(αt)) over [0, dx].
- **finite.py:** the same model on a 0.4 m body with an insulated back, against a 1 mm no-skin grid.
- **heater.py:** segment edges at multiples of ℓ from the origin, the last segment the remainder. Exact averages come
  from each profile's antiderivative; ignition is t_ig = C/(q − q_cr)² with t(25 kW/m²) = 150 s and q_cr of 0 or 10
  kW/m². The ignited area grows by whole segments. The pass test is |Δt| ≤ max(1 s, 5%), at ℓ = 0.02 against 0.01 m and
  against the exact-average reference. The planted defects are centre sampling, a cyclic index shift, an off-by-one
  index (clamped) and area × 0.5.
- **flame.py:** PMMA-like k 0.2, ρ 1,200, c 1,400, κ 2,620 m⁻¹, 30 mm deep, nodes of 20 µm, dt 0.05 s. Absorption per
  node is the exact Beer–Lambert overlap. The heater is 25 kW/m², q''_fl 15 kW/m² from t = 60 s, run to 120 s. Checks:
  the heater run against the closed form; the full run against the heater run superposed and shifted (both the solver's
  own and the closed form); and the energy ratio with h = 10 W/m²K before the flash.
