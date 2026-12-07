# Slice 3 plan: Physics and resolution review (2026-12-07)

Lens: Physics and resolution. Document: `docs/plans/slice3.md` at `7ff3ecc` (`git diff origin/main...HEAD`).
Evidence read: `CLAUDE.md`; `docs/code_review.md`; `spikes/slice/slice_server/heat_debt.py`, `sim.py` (strike and
heat-debt call sites), `spikes/slice/data/body.yaml`, `spikes/slice/tests/test_heat_debt.py`;
`docs/design/reviews/slice2/physics.md` (C1–C7, R1–R6); `docs/plans/slice2.md`;
`docs/design/research/states_of_matter/physics.md` (the combustion row of its table).

**What I ran.** (1) A hand script that drives slice 1's real `heat_debt.step` with the data in `body.yaml`, holding
Overdrive in still air at 20 °C, and books body water as Δcoolant + evaporated (outside the puddle). (2) Hand
arithmetic in Python for the room, the intake and the stores. Both are marked **[run]** below. **[memory]** marks a
constant quoted from memory, to check against a source before it goes into data.

## Verdict

2 BLOCKER, 6 SHOULD-FIX, 4 NIT. **The energy store's arithmetic is right. The water chain and the air hazard are
not.** The water chain doesn't do what §3.4 says. The body supplies coolant at 0.1 g/s, not 0.6 g/s. Lowering the
evaporation cap can make the cyberware trip *later*. And in play like slice 1's, the body loses no water at all. The
air hazard as written needs a constant-power fire to keep burning below the oxygen level where a wood fire goes out,
and the room's heat would trip the cyberware minutes before the O₂ mattered. The repository's own research already
says how fire should depend on oxygen.

## Calculations

**C1 [run] The room's oxygen.** The room is 3 × 4 × 3 m = 36 m³ (slice 2 C6). n = PV/RT = 1,497 mol at 20 °C,
which holds 314 mol O₂ = **10.0 kg** (43 kg of air). The plan's "about 10 kg" is right. A 100 kW fire at 13.1 MJ/kg
O₂ (Huggett, verified in `states_of_matter/physics.md`) uses 7.63 g/s = 0.239 mol/s of O₂. Sealed, with total
moles held constant and 1 mol CO₂ per mol O₂:

| X_O₂ | time | CO₂ |
|---|---|---|
| 18% | 3.1 min | 3.0% |
| 15% | **6.2 min** | 6.0% |
| 13% | 8.3 min | 8.0% |
| 10% | 11.4 min | 11.0% |

So "about 15% in about six minutes" holds **only with the fan off and the room sealed**. With the fan at slice 2's
0.5 m³/s (20.8 mol/s of exchange), τ = V/Q = 72 s, and the steady deficit is 0.239/20.8 = **1.15 points**. O₂
settles near 19.8% and CO₂ near 1.2% within about four minutes, and never comes close to 15%.

**C2 [run] The same fire's heat in the same room.** The room's air alone holds 43 kg × 1,005 J/kg·K = 4.4×10⁴ J/K,
so it heats at **2.3 K/s** at first. With the fan (ṁc_p ≈ 600 W/K) and the envelope (UA ≈ 100 W/K, slice 2 C6
**[memory]**), the steady excess is 100 kW / 700 W/K = **143 K**, reached with τ ≈ 60 s. The walls' capacity slows
this, but even so, the room is far above anything slice 1's cyberware or skin survives well before the 6 minutes
that C1 takes.

**C3 [run] The intake's products.** At the intake, the plume's mixture carries Q_c = ṁ c_p ΔT, while its products
come from the whole heat release Q = Q_c / χ_c. The excess mole fraction of CO₂ (and the O₂ deficit, almost the
same) is X ≈ ΔT·c_p·(Q/Q_c)·(44/32)/13.1 MJ·(28.96/44):
- with χ_c = 1 (every watt convective): **0.69%** at ΔT = 100 K, which is the plan's figure;
- with slice 2's convective share χ_c = 0.7: **0.99%**.

The dilution argument is right: heat and species are carried by the same entrained mass, and they spread about
alike (a Lewis number near 1). But the figure leaves out the radiated share.

**C4 [run] Slice 1's heat-debt node as the water source.** `heat_debt.step` refills coolant at
`coolant_refill_kg_s` = 0.1 g/s outside the puddle, clamped at `coolant_kg` = 30 g. Evaporation runs at up to
0.6 g/s only while the 30 g lasts, then at whatever the refill provides. With Overdrive held in still air:

| `evap_max_kg_s` | trips at | evaporated | body water drawn |
|---|---|---|---|
| 0.6 g/s (shipped) | 167.7 s | 45.7 g | 15.7 g |
| 0.3 g/s | **176.0 s** | 46.5 g | 16.5 g |
| 0.15 g/s | 102.6 s | 13.8 g | 9.2 g |

Over an hour of Overdrive at slice 1's free-play rate (0.2 s held a minute), and over an hour idle, the body loses
**0.0 g**: the core never reaches `boil_c` (45 °C), so nothing boils and nothing refills. The steady ceiling on body
water is 0.1 g/s, so 2% of 80 kg (1.6 kg) takes **4.4 h** of continuous boiling, not 45 minutes.

**C5 [run] The energy store.** 100 g × 17 kJ/g = 1.7 MJ; at 1.2 kW that is **23.6 min**. Absorption at 1 g/min ×
17 kJ/g = **283 W**. Both match the plan. [memory] Liver glycogen of about 100 g and glucose absorption of about
1 g/min (SGLT1; about 1.5 g/min with fructose) are textbook values. Slice 1's Overdrive strike delivers 120 kJ to the
world (`body.yaml` `overdrive_energy_j`) plus 6 kJ of heat (`overdrive_heat_j`). At 126 kJ a strike, **13.5 strikes
empty a faithful `E`**.

## Findings

**P1 BLOCKER (`docs/plans/slice3.md::§3.6`, Breathing and its collapse band; `§5` room O₂ tests): the air hazard
needs a fire to burn where a wood fire goes out, and heat comes first anyway.** Slice 1's fire burns at a power set
by its fuel budget, which has no oxygen term (`fire.py` `power`: growth × burn rate × area × ΔH). The repository's
own research puts combustion's oxygen limit in data: HRR falls from X_hi = 15% to X_lo = 10%, with both sources cited
(`states_of_matter/physics.md`, the gas-phase combustion row). Under that ramp, the room's fire chokes on its way
from 15% to 10%. Below about 13%, the hypoxia that collapses a person is reached only by an unphysical fire, or not
at all. **[memory]** Serious impairment usually starts around 10–12% O₂.

Failure scenarios:
- With the plan as written, the week-1 test "a linear fall with it off" passes, and a 100 kW fire keeps burning at
  8% O₂ and collapses the player. That breaks one truth, and S3-4's faithfulness with it.
- With the ramp added, the collapse band becomes unreachable, so the floor item "air in the room" (§7) has no harm
  band.
- In either case, C2's room heat trips the cyberware or chills nothing, minutes before O₂ reaches 15%. The player
  learns "low O₂ kills in fires" from a sim where heat was what actually mattered. In real compartment fires, CO
  and heat incapacitate, and CO is cut (§3.6).

*Fix, unverified:* make combustion in the room O₂-limited with the data ramp physics.md already fixes. Then either
let the air need's harm come from a hazard that reaches it (a room that is not on fire, with O₂ displaced or the
fan reversed), or keep only the CO₂ warning band in this slice and say that air's harm band waits for CO in
Phase 2. Also state that the body in the room reads R1's room temperature, so heat is a hazard in the same room
(slice 2 P6 left two airs open).

**P2 BLOCKER (`§3.2` item 3, `§3.4`, `§4` week 1 exit): the water chain doesn't work as written.** Three defects, each
shown by C4 [run]:
1. The 45-minute figure uses the evaporation cap (0.6 g/s), but the body supplies coolant only at the refill rate
   (0.1 g/s). The rest comes from the 30 g reservoir. The right time is 4.4 h of continuous boiling, 6× longer.
2. "Past 2% the evaporation cap falls, so the cyberware trips sooner" is not monotonic. Halving the cap to 0.3 g/s
   delays the trip (176 s against 168 s). Only at 0.15 g/s does it come sooner. Outside the puddle, the refill is
   what limits boiling, not the cap.
3. At slice 1's free-play duty, the body loses no water in an hour, because the core never boils (`boil_c` 45 °C).
   `D` depends only on the cyberware. The body's own losses are left out: sweat, breath and insensible loss
   [memory: about 0.5–1.5 L/h in exertion, about 0.05 L/h at rest]. This is the same choice §3.3 makes for the
   resting energy draw, but §3.4 doesn't state it.

Failure scenario: week 1's exit "trips sooner when dehydrated" is wired as written, with `evap_max_kg_s` scaled by
dehydration. The scripted shift fails, or passes only at a cut deep enough to cross the non-monotonic region, and a
constant gets tuned until it does, unmarked.

*Fix, unverified:* let dehydration act on the refill drawn from the body (`coolant_refill_kg_s`), the rate that
actually binds. Write a test showing that the time to trip falls monotonically with `D`. Also state in the data
whether the body's own water losses are modelled, with their faithful rates and the scale beside them.

**P3 SHOULD-FIX (`§3.6` first item): "15% in about six minutes" needs its case.** C1 shows that this is the sealed,
fan-off case. With the fan on, the same fire settles near 19.8% O₂ in about 4 minutes. And the plan's first trigger,
"the wall burned through (R3)", opens a vent of its own. **[memory]** Kawagoe's ṁ ≈ 0.5·A·√H kg/s gives about
0.5 kg/s through a 1 m² hole 1 m high, comparable to the fan's 0.6 kg/s. "Without a door nothing else does" is
false once the wall is breached. Failure scenario: the designer tunes the drill around 6 minutes, and in play, with
the fan running or the wall breached, the air need never fires. Write the time for each vent state, and make the
breach a vent of the zone (slice 2 P12).

**P4 SHOULD-FIX (`§5`, room O₂ closed forms): the closed forms are real only under a stated gas model.** "Linear fall
with it off" and "exponential approach with the fan on" are both exact if total moles are conserved and the
temperature is ignored. But the room heats at 2.3 K/s (C2). Under the faithful isobaric case (expansion leaks the
mixture out), dX/dt = −ṅ_O₂/n(T): the fall is faster by T/T₀ and isn't linear. Combustion also adds about 0.83 mol
of H₂O per mol of O₂ for cellulose (C₆H₁₀O₅ + 6O₂ → 6CO₂ + 5H₂O), which dilutes the O₂ further while it stays
vapour. Failure scenario: the test passes against the constant-n formula, while the coupled room node (R1) runs
isobaric, or the other way round, and nobody can say which is the truth. *Fix, unverified:* state the model (n held
or isobaric, and whether water vapour is counted) in §3.6 as contract, and derive the closed form for that model;
isobaric with T(t) from R1's closed form is still integrable.

**P5 SHOULD-FIX (`§3.6` second item, `§5` "intake products against hand values"): the 0.7% leaves out the radiated
share.** Products scale with the whole heat release Q, temperature with the convective Q_c. With slice 2's χ_c = 0.7,
CO₂ is 0.99%, not 0.69% (C3 [run]). The conclusion holds (not an air threat), but a hand value written from §3.6
would bake in a 30% error. *Fix, verified by arithmetic (C3):* X = ΔT·c_p·(Q/Q_c)·(M_CO₂/M_O₂)/13.1 MJ·(M_air/M_CO₂),
with Q/Q_c taken from the fire's data.

**P6 SHOULD-FIX (`§3.2` item 1, `§3.3`, `§5` energy's books): "energy conservation is the link" leaves out strikes.**
The books test "drawn from `E` equals heat into the cyberware node" passes while each Overdrive strike creates
120 kJ of mechanical work in the world, and its 6 kJ of heat goes in through `add_heat`, outside `overdrive_w`. At a
faithful size, 13.5 strikes empty `E` (C5), against 24 minutes of held Overdrive, so strikes, not holding, would set
the energy need. Failure scenario: the books test is green, the chain claims conservation, and an Overdrive brawler
never gets hungry, although the energy they put into the world exceeds their store. *Fix, unverified:* state the
`E` cost of a strike (at least work plus heat, divided by an efficiency [memory: muscle about 25%]), or record that
the strike's energy is not booked, as a declared omission with its size. Make the books test sum every draw.

**P7 SHOULD-FIX (`§3.5`, `§5` "the skin node ... exponential approaches", `§10` Q5): the skin node's closed form and
coupling are not yet a contract.** An exponential approach is exact only for a linear node. Evaporation from a film
goes as a vapour-pressure difference, which is non-linear in T. Radiation to a night sky goes as T⁴. And the film
runs out, which makes the curve piecewise. Q5, whether the cyberware's `h_a_w_k (T − T_air)` loss heats the skin, is
also contract: today that loss goes nowhere (slice 2 P6's one-way books). With the coupling, skin and cyberware are
a two-node system, and its closed form is the coupled linear solution, not two exponentials. The fire's radiation
must also land on two areas that add up to the body's area facing the fire, not the cyberware's 0.3 m² plus a whole
skin. Failure scenario: tests pass on a linearised node the code doesn't run, or a fire's flux heats 0.3 m² twice.
*Fix, unverified:* decide Q5. Linearise evaporation and radiation about a stated point in data (then the closed form
is exact for the code), or test against a numerical reference. Add a books test, ΣCᵢΔTᵢ = ∫external terms, across
both nodes.

**P8 SHOULD-FIX (`§3.5` "below a dexterity threshold"): a threshold on a lumped mean where structure decides.** Manual
dexterity follows finger and hand temperature **[memory: loss below about 15 °C finger skin]**. Hands cool several
times faster than the mean skin, because of their small mass and large surface, and because vasoconstriction shuts
their blood flow first. A threshold on the node's mean is the body's version of "averaging then thresholding" (CLAUDE.md,
`world_model.md` §3). Failure scenario: wet hands in the rain lose dexterity in real minutes, while the mean skin
stays above its threshold, so the cue arrives late and N2 reads "unreadable" for a defect of the model. *Fix,
unverified:* give the hands their own small node (or a stated hand-to-mean offset in metres and seconds), and gate
the binary slowdown with a margin band, as the rule asks.

**P9 NIT (`§3.3` "hitting the wall"):** "the wall" is depletion of muscle glycogen ([memory] about 400 g, 6.8 MJ), not
liver glycogen. Liver depletion gives hypoglycaemia (light-headedness, confusion). Either is fine as fiction; name
which store `E` stands for and which symptom goes with it.

**P10 NIT (`§3.6`, 1 mol CO₂ per mol O₂):** this is right for cellulose. For wood (about CH₁.₄O₀.₆), O₂ per C ≈ 1.05,
so the ratio is about 0.95 [run, by stoichiometry]. Write the ratio in data with its source.

**P11 NIT (S3-4 with `§3.3` gut rate):** scaling a store's size while leaving its rates unscaled changes the ratios
between them. If `E` is scaled down by k, a quiet minute of eating (17 kJ) restores k× more of `E`'s range. Log the
derived ratio (meal minutes per full `E`) beside the scale, so N5's answer compares like with like.

**P12 NIT (`§3.1` vending machine, rain):** "each dispense costs rack heat" and the rain's skin-wetting rate need
their joules and kg/s in data. The puddle's 10 g/s goes into the coolant: say whether the same rain also feeds the
skin film, at what rate, so outside water is booked once.

## Counts

BLOCKER 2 (P1, P2), SHOULD-FIX 6 (P3–P8), NIT 4 (P9–P12).
