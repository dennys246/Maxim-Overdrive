## Physics: fold status of round 1 at a1b591d (read from the tree, not from fold.md)

I read the round-1 report (`physics.md`) in full, then `fire_solid.md` §1.2, §3–§4.6 and §6, `world_model.md` §1.1, §3
and §8, the plans `6_0b_fuel_objects.md` and `6_1_solid.md`, `torch_pilot.md` (TP2, §9), the known gaps, B30,
`data/materials/chemistry.yaml` on main and on draft PR #175 (`origin/phase1/validity-floor`, 291f337), and O208 (CS-S6,
a660b28; the text read as a draft, unchanged). I checked the fold's FDS features in
`_durable/fire_solid_review/scratch/fold/features.txt` against §4.6's spread table (they agree). I ran one script (method under "P-S9's model" below): a 1D
implicit model of §3.2's 25 mm contact skin over a column of concrete cells (k 1.4 W/m·K, α 6.8×10⁻⁷ m²/s, the values
that give the design's 39·ΔT at 600 s), under two readings of the skin's unspecified far-node coupling, at 0.2, 0.1 and
0.05 m (P-S9). No 6.1 code exists yet (`core/solid.py` is absent), so "fixed" below means the design's contract answers
the finding and a build plan carries the test that holds it; no row depends on chemistry code, and each holds on main
a1b591d and on #175 alike (neither `chemistry.yaml` holds a PMMA or pine set; those are 6.1's fixtures).

### Status table

| Id | Status | Evidence |
|---|---|---|
| P-B1 | fixed | §4.4 "Hysteresis": the loader refuses m''_ext ≥ m''_flash, so a flash starts at m'' ≥ m''_flash > m''_ext and cannot be put out the next step; q''_fl with convection off only adds heat, so a reflash must climb the whole band. The data support the order for pine (flash ≥ 1.5–1.8, flame-out 0.78–1.33 g/m²s, §4.4's table). §4.4 requires ≤ 1 flash per part; §6 "Flash at 0.5 s and 0.25 s steps" with its deletion proof. The refusal is 6.1's to build (`6_1_solid.md` item 4); 6.0a's loaders hold no flash or extinction field today. |
| P-B2 | open | Half fixed. Coupling frequency moved to §6 "Coupling frequency" on the floor scene, 0.5 s against fixed 0.05 s substeps (a named run, not heat's dx-dependent count), with "> 10% of the slab's heat" so deleting coupling fails; `6_1_solid.md` item 7 carries it. **Segment halving is not fixed as written:** §6 line 436's "0.3 m slab under a linear 25 → 50 kW/m² heater" never says the gradient runs along the slab's length. §1.2's strips span the slab's width, so a gradient across the width gives every strip the same average and halving changes only the summation order, which is the original defect. Even along the length, a linear flux makes centre sampling identical to the exact average (NF1), so one of the row's three named failures can't show. Failure scenario: 6.1 builds the heater across the width (the text allows it), the row passes whatever the segment code does, and an indexing or area-transfer bug ships. |
| P-B3 | open | Fixed in part: §4.6 now verifies against the gasification inputs as shipped (25, 50 kW/m²), in-depth absorption is in §4.1, 65 is named as unverified, `STRETCH_FACTOR` and `T_END` match, and the tolerance comes from FDS's spread. **Left:** the flame path (q''_fl's step at flash and convection switched off) has no verification reference. §4.6 says so ("neither is the flame path"), the fold says "no 6.1 gate", `6_1_solid.md` items 5 and 8 don't carry one, and no known gap records it. CLAUDE.md: verification is never deferred without a named step that carries it. Failure scenario below. |
| P-S1 | fixed | §4.5: t_ig is MaCFP's first crossing of 24 kW/m² (the script's line quoted), the model's Q'' is defined while flaming (m''·ΔH_c,eff over the flaming area per sample area, ΔH_c,eff from the fit fluxes), and sustained flaming is a second, ungraded number. |
| P-S2 | fixed | §4.5 "Fixed, not fitted": kinetics, ΔH_r, k, c, ε, κ from one set calibrated without cone data (PMMA NIST-StMU, named; pine named before the fit, with a stated fallback). Free: 2 (PMMA) and 4 (pine) against 4 and 6 features, and "a fit that breaks this doesn't run". m''_ext held out for PMMA (§4.4); seeds and held-out spread (§4.5 fitter); NIST gasification validation first (§4.5 last bullet, §6 row). |
| P-S3 | fixed | §4.4: m''_ext taken first from the fit fluxes' flame-outs (30, 60), the graded 25 kW/m² values a cross-check, and the fallback names its leak. §4.5: sustain gated at min m'' over the window ≥ 1.1·m''_ext; the property set and its calibration data are named. The 1.1 is an underived round number (NF3). |
| P-S4 | fixed | §4.4: convection off while flaming, q''_fl "as a gauge would read it", re-radiation kept. §4.5: the range is now attributed correctly (L1 §6's recommendation; the only data McKinnon's cardboard, flagged as fitted), and PMMA's reverse fit, "both must pass", tests the constant across fluxes. The range still has no PMMA or wood source; that is flagged, not hidden. Where q''_fl is absorbed is unstated (NF2). |
| P-S5 | fixed | §4.5 "Windows": pine from 0 until the data's MLR first falls below 2.7 g/m²s, graded on MLR; PMMA to the data's peak time. §4.2: char oxidation off, windows end before it. ΔH_c,eff from the fit fluxes only (§4.5 t_ig bullet). |
| P-S6 | fixed | §4.1 "Back face: per dataset", the gasification backing named as that apparatus's and cone backings listed by lab; §4.5: back-face features graded per lab with its backing or reported ungraded, never against a mixed envelope. |
| P-S7 | fixed | §4.3 "The step": once per 0.5 s physics step, independent of dx and heat's substeps; dt, dt/2, dt/4 in §6; a pre-registered fallback, tolerance never widened. §4.6: the shipped 0.5 s meets the FDS tolerance against FDS at 0.01 s. Carried by `6_1_solid.md` items 3, 7, 8. The fixed physics step exists in the core (`config.py`, `stepping.py::substep_loop`). |
| P-S8 | fixed | §4.2 drops law (a); §4.3 writes the regression rule (thickness scales with Σρ_i/ρ_i,virgin; below 1% the surface node merges into the next as exact sums); §6 "Nodes halved, on R0's and R1's classes and times" names pulsing as its failure. Carried by `6_1_solid.md` item 7. |
| P-S9 | open | §3.2 replaces the cell mean with a 25 mm skin whose far node couples to the cell mean. At 600 s the true profile reaches 2√(αt) ≈ 40 mm, so the far boundary still sees the cell and the contact flux still depends on dx. My model: 0.67 / 0.75 / 0.86 of 39·ΔT at 0.2 / 0.1 / 0.05 m (far node to cell centre through dx/2), 0.70 / 0.87 / 1.26 (skin inside the cell's top 25 mm); a 50 mm skin gives 0.996–0.998 at every dx (unverified against the real law, which §3.2 and world_model §3, §8 don't specify). §6's "within 3% of 39·ΔT at each dx" can't pass, and the straddle's "within 5% of 0.05 m" fails at 0.2 m by about 22% under the first reading. `6_0b_fuel_objects.md` item 2 already concedes the plateau and demotes 39·ΔT to "a model check per dx" with a bar derived from the far-boundary error, so the design's §6 row is wrong and the plan accepts the dx dependence rather than removing it. Depth is contract (it's in §3.2), so this can't be deferred as mechanism. |
| P-N1 | fixed | §4.5's table: "Both must pass" for PMMA's forward and reverse fits; "once per material" is gone. |
| P-N2 | fixed | §4.5 fitter: "A fit at a range's edge is a flagged pass that goes to the owner." |
| P-N3 | fixed | §4.4 "Pilot": the spark adds no energy and has no ledger line; §5.4's input is `incident_absorbed` from the harness and the torch. |
| P-N4 | fixed | §4.4: the 2.7–8.3 band is named as V7 1's CLT band and dropped for pine's own flame-outs; PMMA's m''_ext is unset and held out. §4.5: PMMA at 50 kW/m² is two labs (DBI_Lund, ULSTER), results per lab. |

**Counts:** 13 fixed (B1, S1–S8, N1–N4), 0 deferred, 0 rejected, 3 open (B2, B3, S9).

**The open BLOCKER, P-B2 (segment halving can still be built unable to fail).** §6's non-uniform heater row names no gradient axis. Built across the width, every strip is identical and halving passes whatever the segment code does; built along the length with a linear flux, centre sampling still matches the exact average. It blocks 6.1's test, not 6.0b's code (6.0b builds segments but not the heater test).

**The open BLOCKER, P-B3 (flame path unverified).** The flame path differs from the verified heater path in three
ways: a step in boundary flux at flash, the convective loss switched off, and a deposition site §4.4 doesn't state
(NF2). Suppose 6.1 keeps h_c on while flaming, or puts q''_fl at the surface node while the heater is absorbed in depth.
Every §6 test still passes: the FDS cases have no flame, the closed forms run with losses off and constant flux, and
dt halving is self-convergence. The error is absorbed into the fitted q''_fl, so R0 and R1 can grade well while q''_fl,
which torch_pilot TP2 applies to every flaming part from 6.1b on, carries the bug. It blocks 6.1's verification, not
6.0b's code: 6.0b builds no solid. A reference exists without new data: with losses off and constant k and c,
conduction is linear, so a flux step at a prescribed t_flash is the closed form superposed and shifted (unverified; I
didn't run it). Physics report B3's stepped-`EXTERNAL_FLUX` FDS case is the other one.

**P-S9's model, to rerun it.** A 1D column per unit area, backward Euler, a dense solve, dt 0.05 s to t = 600 s.
Concrete: k = 1.4 W/m·K, α = 6.8×10⁻⁷ m²/s, ρc = k/α. The closed form is kΔT/√(παt) = 39.10·ΔT W/m². Contact is ideal:
there is no film coefficient h. The surface is held at ΔT = 1 K through a conductance k/(h_n/2) to the first skin node,
and the reported flux is that conductance times (ΔT − T_first node). The skin is 25 mm in 50 equal nodes (h_n = 0.5 mm)
linked by k/h_n, its capacity ρc·h_n per node. Beneath it, grid cells of size dx run to 1 m depth, each of capacity
ρc·dx, linked by k/dx. The far skin node links to the first cell centre through k/d, with one of two readings of §3.2:
(A) d = h_n/2 + dx/2, the skin outside the cell; (B) d = h_n/2 + max(dx/2 − 25 mm, 10⁻⁹ m), the skin inside the cell's
top 25 mm, the cell keeping its full capacity. Results, as a fraction of 39.10·ΔT at 0.2 / 0.1 / 0.05 m: (A) 0.673 /
0.752 / 0.859; (B) 0.702 / 0.868 / 1.256; the cell mean with no skin, 0.35 / 0.66 / 1.06. Checks: 200 skin nodes and
dt 0.01 s both leave (A) at 0.05 m at 0.859, so the miss is the model's, not the step's. Under (A), a 50 mm skin
(100 nodes) gives 0.996 / 0.997 / 0.998 and a 100 mm skin 1.000 at every dx.

### New findings

**NF1. SHOULD-FIX. `fire_solid.md::§6` "Non-uniform heater": the linear heater can't detect centre sampling.** The
exact average of a linear flux over a segment equals its value at the segment's centre, and that includes the
remainder segment. A solver that samples the heater at each segment's centre gives exactly the same per-segment flux
as the exact average, so the test passes. The row lists "centre sampling" among its failures, and CLAUDE.md's "deposit
by exact average or overlap, never centre" is the rule it claims to guard. Its other failures (indexing, area
transfer) are visible only if the gradient runs along the strips' length, which the row doesn't say (P-B2). Verified by algebra; nothing run.

**NF2. SHOULD-FIX. `fire_solid.md::§4.4` "While flaming": q''_fl's absorption site is unstated.** §4.1 absorbs the
heater in depth (κ 2,620 m⁻¹ for NIST-StMU-FSRI, about one first node); §4.4 doesn't say whether the flame's flux goes
in depth with κ, at the surface, or split between radiative and convective parts. Failure scenario: two builders
reading the same §4.4 fit different q''_fl to the same PMMA data, and since q''_fl is a contract value 6.1b and 6.2
reuse on every flaming part (torch_pilot TP2), the difference spreads beyond the cone. No §6 row would tell them apart
(P-B3).

**NF3. NIT. `fire_solid.md::§4.5` "Sustain is gated with a margin": 1.1·m''_ext is a round number.** The design came
after the 2026-11-21 three-kinds rule (bars derived from the source's error), but the 1.1 isn't derived (m''_ext's own
scatter is 0.78–1.33 g/m²s across five runs, §4.4's table), isn't on B30, and isn't among the round bars
`6_1_solid.md` item 7 tells 6.1 to derive (those are §6's). Failure scenario: 6.1 builds the gate at 1.1 because
nothing asks it to derive the number.
