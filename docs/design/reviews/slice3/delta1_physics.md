# Slice 3 plan: Physics and resolution, delta round 1 (2026-12-07)

Lens: Physics and resolution. Diff under review: `git diff 04ae842..c9aef60` (`docs/plans/slice3.md`, and the
author's fold record `docs/design/reviews/slice3/fold.md`). Round-1 report: `physics.md` in this folder. The owner's
ruling (2026-12-07) that needs bite through fast-forwarded rests, nothing scaled, is taken as decided; only how the
plan applies it is reviewed.

**What I ran.** (1) A hand script that drives slice 1's real `spikes/slice/slice_server/heat_debt.step` with
`spikes/slice/data/body.yaml`, Overdrive held in still air at 20 °C, scaling `coolant_refill_kg_s` from 1.0 to 0.0
in steps of 0.01, at 0, 1, 2 and 4 kW/m² of radiation, and counting the coolant the body supplies up to the trip.
(2) Hand arithmetic in Python for the room, the intake, the stores and the skin. Both marked **[run]**. **[memory]**
marks a constant quoted from memory, to be checked against a source before it goes into data. I also read
`spikes/slice/slice_server/fire.py` (`_skin_rate`, `ambient_c`) and `sim.py` (`air_mean_c`).

## Status of round 1's findings (set by this reader, from the tree at `c9aef60`)

| Id | Status | Evidence |
|---|---|---|
| P1 | fixed | §3.5 adds the data ramp clip((X−0.10)/0.05) from `states_of_matter/physics.md` (matches its gas-phase row), so no fire burns at 8%. CO₂ dose and heat harm (§3.4) give harm bands, and CO is named as cut. Air waits for K1 (ruling 2). What remains is new text, filed as Q1, Q2 and N4 |
| P2 | fixed | §3.3 couples dehydration to `coolant_refill_kg_s`. 0.1 g/s × 3,600 = 0.36 L/h, as stated. The resting loss is stated, and the 45-minute claim is gone. [run] trip time falls monotonically as the refill falls, with no inversion at 0.01 resolution at any of the four fluxes: 167.7 s at full refill, 148.5 s at half, 133.6 s at zero (still air); 98.2, 91.3 and 85.4 s at 2 kW/m². A comparison argument backs this: lower refill means coolant ≤ in every state, so evaporation ≤ and core ≥ until the first trip. §5 tests it |
| P3 | fixed | The "15% in six minutes" claim and the burn-through vent are gone. A fan-on state is stated. The 19.7% can't be reproduced without the fire's power and the fraction basis (Q1) |
| P4 | fixed | §3.5 states mass fractions at constant pressure, well mixed, with closed forms at constant temperature. Water vapour is still unstated, and mass fractions make the ramp phase non-linear. Filed as Q1, in text the fold added |
| P5 | fixed | Products now come from the total heat release: [run] 390 K × 1,005/0.7 × (44/32)/13.1 MJ × (28.96/44) = 3.87%. It is 3.67% at the plan's own 0.95 mol/mol (Q1) |
| P6 | fixed | §3.2 pays each strike's 120 kJ + 6 kJ from `M`, and §5's books say "strikes are paid". Efficiency is filed as N1 |
| P7 | fixed | §3.4 linearises radiation and evaporation, so the exponential closed form is the code's. The cyberware's heat reaching the skin is a declared divergence (§3.9), not a coupling, so there's no two-node system to solve. Each radiant area is counted once |
| P8 | fixed | §3.4 adds a hand node with a smaller capacity, a 12–16 °C threshold **[memory: finger-skin dexterity loss about 15 °C, consistent]** and a margin band |

NITs P9 (§3.2 names muscle versus liver), P10 (0.95 mol/mol in data) and P12 (outside water booked once, §3.3) are
taken in the tree. P11 is moot (nothing is scaled).

## Checks of the fold's physics (my arithmetic, [run])

- **Room species, isobaric, constant T.** At constant P and T the moles are fixed, so the natural closed form is in
  mole fractions: dX/dt = −ṅ_O₂ f(X)/n − (X − X_in)/τ, which is linear in X in each piece of the ramp. In mass
  fractions, the ramp's argument X needs the mean molar mass, which drifts as CO₂ builds up (28.96 → about 30.4
  g/mol at 10% CO₂). The ODE is then about 5% non-linear, and an "exponential" closed form isn't exact (Q1).
- **Ramp.** clip((X−0.10)/(0.15−0.10), 0, 1) matches the source row. Sealed, at 100 kW with n = 1,497 mol, the ramp
  phase decays toward X_lo with τ = 0.05·n/ṅ_O₂ = **314 s**, so 15% → 12% takes 287 s after the 6.2 minutes to
  reach 15% (N4).
- **Fan-on O₂.** At 0.5 m³/s (20.8 mol/s) and 100 kW, the mole deficit is 1.15 points, giving **19.80%**. 19.70% needs
  about 110 kW. The plan names no fire power. As a mass fraction the deficit is 1.27 points from 23.2%, so "19.7%"
  can only be a mole fraction (Q1).
- **Intake.** 3.9% CO₂ checks at χ_c = 0.7 and 1 mol/mol. It is 3.7% at the plan's 0.95 (Q1). The invariant behind
  it is about **0.0099% CO₂ per kelvin** of intake excess (Q2).
- **Energy books.** `M`: 6.8 MJ / 1.2 kW = **94 min** of held Overdrive, or 6.8 MJ / 126 kJ = **54 strikes**. `L`:
  2 mg/kg/min × 80 kg × 17 kJ/g = **45.3 W**, and 1.7 MJ / 45 W = **10.5 h**. The gut: 1 g/min × 17 kJ/g = 283 W.
  Overdrive's O₂: 1.2 kW / 20.9 kJ per L **[memory]** = **3.44 L/min**, as §3.9 states. Each sum in "drawn from `M`
  = Overdrive heat + strike energy + strike heat" closes against `heat_debt` (1,200 W in through `step`, 6 kJ
  through `add_heat`) and the 120 kJ the world receives. Conservation holds. The efficiency it implies does not (N1).
- **Water books.** Body supply to the coolant up to a trip is 15.7 g at full refill [run], and refill continues after
  the trip until the 30 g buffer is full. Over a shift, `D` is therefore dominated by the resting loss (0.1 L/h
  **[memory: insensible about 0.7–0.9 L/day plus urine about 1.5 L/day, so about 0.1 L/h, consistent]**). Thirst at
  0.8 L takes 8 h of rest, so "rest without drinking and you wake thirsty" holds only for rests of about 8 h, which
  is Q3 of §10. Food water isn't booked (N3).
- **Linearised skin and hand nodes with a held core.** Exact for the code, and the exponential holds piecewise
  between film-dry events. As a validation error: linearised about 33 °C, radiation is within about 10% to 60 °C
  skin. Evaporation, through p_sat **[memory: 5.0 kPa at 33 °C, 9.6 at 45 °C, 19.9 at 60 °C]**, is 12% low at 45 °C
  and 35% low at 60 °C. That matters only where heat harm is decided (Q3).
- **Fast-forwarding.** Running the same `step` at the same 0.1 s tick, unpaced, keeps the physics bit-identical by
  construction, provided nothing reads wall time (§3.7 says ticks). Stability: every new node's time constant is
  far above 0.1 s. Room τ ≈ 60–72 s, oxygenation about 30 s, the cyberware's fastest rate about 0.003/s (module
  docstring). A wet hand node of about 700 J/K with about 10 W/K of loss has τ ≈ 70 s, a sketch with **[memory]**
  sizes. Explicit Euler is fine. 8 h is 288,000 ticks, about 4.8 min at 1 ms per tick. The physics is identical, but
  one input is not held through the rest: night (Q5).

## New findings (text the fold added or changed)

**Q1 SHOULD-FIX (`docs/plans/slice3.md::§3.5`, the room zone, the ramp, the fan-on figure, the CO₂ bands): the
fraction basis is unstated at every threshold, and the closed form depends on it.** The zone carries mass fractions,
but the ramp's 10% and 15% (CFAST, a volume fraction), the 19.7%, the 3.9% at the intake and the "from about 3%"
air-hunger band are all mole fractions in their sources. Applied to the mass fraction as written, the ramp's 15%
is X = 13.4% by mole [run], so the fire burns about 1.5 points lower than cited. A 3% CO₂ band by mass is 2.0% by
mole, so air hunger is felt at two-thirds of its sourced level. As noted above, mass fractions also make the ramp
phase non-linear, so the closed form §5 tests isn't exact for the code. The 19.7% has no stated fire power (it
fits about 110 kW by mole), and the 3.9% assumes 1 mol CO₂ per mol O₂ while the same section fixes 0.95 (3.7%).
Water vapour (about 0.67 mol per mol O₂ for CH₁.₄O₀.₆ by stoichiometry [run]) is still unstated: whether it is
carried changes the venting at constant P and the inspired mole fractions. *Failure scenario:* the build carries
`Y_O2` and compares it with `0.15` from `physics.md`. The ramp test passes against a closed form written in the same
wrong variable, and the room fire outlives its cited limit. Or the closed form is written in X, the code runs in Y,
and the test fails by about 5% in the ramp phase, after which someone widens its band. *Fix, unverified:* carry
mole fractions (n is fixed at constant P and T, and the ODE is then linear in each piece). Alternatively, state the
conversion at every threshold. State whether H₂O is carried. Give the room fire's power beside 19.7%. Write the
intake figure at 0.95.

**Q2 SHOULD-FIX (`docs/plans/slice3.md::§3.5`, intake air and breathing): the plan presents CO₂ as the room's
hazard, but in this slice CO₂ can't arrive without lethal heat.** Heat and products ride the same entrained mass,
so intake air carries about 0.0099% CO₂ per kelvin of excess [run, from P5's formula]. The 3% air-hunger band
needs ≥ 300 K of intake excess, which C7's 390 K is. With the fan's 600 W/K, the room approaches the intake's CO₂
with τ = 72 s and reaches 3% at about 106 s [run]. By then its air is at roughly 150–330 K of excess, depending on
how much heat the walls take up early. **[estimate: the walls' early uptake of about 660 W/K is memory-sized.]**
Walls take up heat and no CO₂, so the room's ratio of CO₂ to ΔT is at least the intake's. A fire kindled in the
room is the same case (round 1's C1 and C2: 1.15% CO₂ against +143 K with the fan on). So every path to CO₂ warning
passes through heat that §3.4's harm band crosses first, and the CO₂ dose harm band is never the collapse cause. The
plan's "inside the band where air hunger is felt. A fan drawing from a fire fills the room with it" is true, but it
omits that 200 °C air comes with it. *Failure scenario:* N0 scores air as exposed, because the CO₂ warning was
crossed. N2's interview names "heat" or "the fire", and both are confounded. The verdict then reads "the air need
works", while no session could separate it from warmth, and the designer tunes `X_in` or the fan to pull CO₂ ahead
of heat, which breaks one truth. *Fix, unverified:* state the invariant and its consequence in §3.5 (the air need
is felt only alongside heat in this slice, and CO₂ harm is never reached first). Then either score air with heat in
N0 and N2, or name a hazard that reaches CO₂ or low O₂ without heat (none exists in the scene as planned). The cut
list's floor keeps "the room's air". Which option is a design call.

**Q3 SHOULD-FIX (`docs/plans/slice3.md::§3.4`, "Heat harm: skin above a pain band"): a threshold on a lumped mean
where depth structure decides.** Pain and burns follow the temperature at the basal layer, about 0.08 mm deep
**[memory, Henriques; pain near 44–45 °C there]**, which rises in seconds under a strong flux. A lumped skin node
sized for felt cold is a layer mean, millimetres thick, with a time constant of minutes. [run] With semi-infinite
skin (kρc ≈ 1.4×10⁶ J²/m⁴K²s **[memory]**), the surface rises 12 K in **1.6 s** at 10 kW/m² and in **26 s** at
2.5 kW/m². A 2 mm lumped node (7,700 J/m²K **[memory]**), with no losses at all, takes **9.2 s** and **37 s**. With
its core conductance and linearised losses it takes longer, and at low flux it may never get there. The pain cue is
therefore 1.4–6× late, and worse with a wet film, whose linearised evaporation is 35% low at 60 °C (above). This is
the averaging-then-thresholding the rule forbids (`world_model.md` §3), the heat-side twin of P8. *Failure
scenario:* the player stands 1 m from the stall at about 10 kW/m². Real skin would hurt in 2–3 s, the node warns at
about 10 s, and the margin band lets the harm band trip later still. N2 then reads "the burn cue was unreadable",
which is the model's defect, not the player's. *Fix, unverified:* decide burning on a reconstructed surface
profile. The semi-infinite solid's surface (or 0.08 mm) temperature under the absorbed flux, by Duhamel's integral
over q(t), is an exact closed form a test can hold. Size it in metres in data and gate the binary harm with its
margin, keeping the lumped node for cold only.

**Q4 SHOULD-FIX (`docs/plans/slice3.md::§3.2`, muscle glycogen `M`; `§4` week 1 exit): fatigue can't be exposed at
faithful size, and rests refill it.** BF1's split moved Overdrive's draw from `L` (1.7 MJ) onto `M` (6.8 MJ), four
times larger. `M` empties after 94 min held or 54 Overdrive strikes [run]. At slice 1's highest free-play rate
(13.1 s/min), 30 played minutes spend **6.9%** of `M` [run]. Unlike `L`, `M` isn't drawn at rest, and the plan
refills it "mostly during rests", so the owner's rests-bite ruling, which the fold relies on, works against fatigue.
That is faithful physiology **[memory: glycogen depletion after about 90–120 min of hard exercise]**, so the numbers
aren't wrong. The plan just doesn't state the consequence. *Failure scenario:* N0 scores fatigue *untested* in every
session by construction. Week 1's scripted exit "Overdrive empties `M`" needs 94 minutes of held Overdrive, or 54
strikes, and someone shortens it by lowering `M` or raising the draw, which is the scaling S3-4 forbids, unmarked.
*Fix, unverified:* write the arithmetic into §3.2 and state that fatigue is expected to be unexposed (N0 then
reports it honestly). Or name a faithful drain that reaches `M` within a shift, or cut fatigue from the floor. Which
option is a design call.

**Q5 SHOULD-FIX (`docs/plans/slice3.md::§3.1` "Night", `§3.8` rests): night as an initial condition doesn't last
through a rest, and the fire law keeps a 20 °C ambient.** "The alley's air cells start cold" leaves the solids, and
`fire.py`'s `ambient_c` (20 °C, the sink of `_skin_rate`), at the day value. Slice 1's air only conducts, and nothing
pulls the cells back down, so the air relaxes toward the solids during an hours-long rest. Over 8 h the diffusion
length is √(αt) ≈ 0.8 m **[α_air 2.2×10⁻⁵ m²/s, memory]**. The skin's air (`air_mean_c`, a 1 m sphere at chest
height, 1 m above the floor) warms through the very rest after which the plan promises "you wake cold". Meanwhile the
fuel skins lose heat to 20 °C air that isn't there, two temperatures for one alley (slice 2 P6's two-airs problem
again). The effect on ignition is small, about 2% on C5's critical flux at 5 °C [run, rough], but it breaks one
truth. *Failure scenario:* resting in the rain, the player wakes no colder than after a short rest, or warmer, so the
"earned" cold N5 asks about depends on rest length through a model artefact. A designer then lowers the start
temperature until it bites, unmarked. *Fix, unverified:* make night a boundary condition held through the rest (the
domain's boundary air and solids, and `ambient_c`, at one night temperature, in data). Or start every cell and
`ambient_c` at it, and show by a test that the sphere's mean drifts less than the cold band's margin over the
longest rest.

**N1 NIT (`§3.2`, strike books):** 120 kJ delivered for 126 kJ drawn is 95% efficient, while held Overdrive turns
1.2 kW entirely into heat. **[memory: muscle about 25%.]** Both are fiction for cyberware, so list the efficiency in
§3.9. Walking draws nothing from any store, yet slows when `M` is empty. State that as an omission.

**N2 NIT (`§3.2`, `L` lasts "about half a day"):** **[memory]** about 2 mg/kg/min is the total hepatic glucose output,
and after the first hours gluconeogenesis supplies roughly half of it. Liver glycogen lasts about a day unfed. Source
the share of the draw that `L` pays.

**N3 NIT (`§3.1`, `§3.3`):** items carry water, but §3.3 doesn't say whether eating an item lowers `D`. Water's books
should name every term: drink, food water, resting loss and body supply to the coolant.

**N4 NIT (`§3.5`, oxygenation bands):** under the ramp, a sealed room only approaches 10% (τ ≈ 314 s at 100 kW
[run]). Low-O₂ slowdown and collapse bands at or below about 11% are unreachable. State the bands with their
sources and check that each lies above X_lo plus its margin, or say that it is unreachable in this slice.

## Counts

Round 1: P1–P8 fixed (8). New: BLOCKER 0, SHOULD-FIX 5 (Q1–Q5), NIT 4 (N1–N4).
