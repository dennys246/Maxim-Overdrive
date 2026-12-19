# Slice 2 build, week 2 round 1: Physics and resolution

Reader: Physics and resolution lens. Diff: `git diff origin/main..HEAD` on `phase1/slice2` at 1aec19c (the stall as a
fuel object, the window, the tank and the AI's acts). Experiments ran on a `git archive` export of 1aec19c under
`<scratchpad>`, with the worktree's `.venv` and `PYTHONDONTWRITEBYTECODE=1`; each mutant in its own copy. The worktree
was not touched apart from this file.

Counts: 0 BLOCKER, 5 SHOULD-FIX, 4 NIT. One earlier finding's trigger was reached (PN3, below).

## What was measured

All open-air runs use `Fire` with the dumpster and the stall alone, `sight` always clear, stepped to the dumpster's
burnout; the edge is a 14-step bisection on how far east the stall is moved.

| Quantity | Value |
|---|---|
| Stall's nearest face to the dumpster's centroid | 0.800 m |
| Critical flux `Fire.critical_flux_w_m2("stall")` | 8,811 W/m² |
| `r_c` at `peak_power_w` (428.5 kW) | 1.0775 m |
| Dumpster's real maximum power | 411.6 kW (96.0% of peak), at t = 90.0 s |
| `r_c` at the real maximum | 1.0560 m |
| Measured edge, dt = 0.1 / 0.05 / 0.01 s | 0.96156 / 0.96153 / 0.96147 m |
| Edge with χ = 0.27 / 0.33 (±10%) | 0.912 / 1.008 m |
| Edge with ambient 10 / 35 °C | 0.953 / 0.976 m |
| Mutant: skin absorbs `q`, not `εq` | edge 1.014 m |
| Stall lights, open air (stall at 0.8 m) | 119.2 s |
| Stall lights, the alley (`NO_DOUSE`, the slow test's scenario) | tick 1191 (119.1 s), flux 14.75 kW/m² |

The skin is time-converged: the edge moves 0.1 mm from dt = 0.1 to 0.01 s. The alley's line of sight changes nothing
for the stall (one tick apart from open air, the kindle's commit). The three stall tests and the tank and window tests
pass (11 passed, `MAXIM_OVERDRIVE_ALL_TIERS=1`).

## Findings

**WP1 (SHOULD-FIX). `spikes/slice2/slice2_server/fire.py::Fire.critical_flux_w_m2` is untested; the stall test
re-derives the formula by hand.** `test_slice2_stall.py::_critical_distance_m` computes `q_c` itself and never calls
the method, and no other test asserts on it. The method is on the shipped path: `Sim._ai_step` divides by it for
`stall_threat`. Mutant (verified): drop the `/ p.emissivity` from the method's return. The whole slice 2 suite stays
green (522 passed, 2 skipped). Failure scenario: an edit to the method (or to `_skin_rate` without the method) makes
the AI's `stall_threat` 10% low or high, and the AI's `spray_dumpster` score moves with it, with nothing red. Fix
(verified numerically, not as a committed test): hold the method to the skin it describes. With the stall's skin at
its ignition temperature, `_skin_rate(stall, critical_flux_w_m2("stall"))` is 0.0 exactly, and at 0.99 `q_c` it is
−0.039 K/s; assert the first is zero to rounding and the second negative, and let `_critical_distance_m` call the
method rather than repeat it.

**WP2 (SHOULD-FIX). `spikes/slice2/tests/test_slice2_stall.py::test_nothing_beyond_the_bound_lights_and_the_stall_lights_at_a_margin`
cannot see a 5% error in the skin model, and the measured edge it is said to hold is held by nothing.** The test checks
three points: lights at 0.80 m, lights at 0.90 m, doesn't light at 1.0775 m. The real edge is 0.9616 m, so there is
0.12 m of slack above it and 0.06 m below it. Mutant (verified by the edge bisection): the skin absorbs the full flux
instead of `εq`; the edge moves to 1.014 m, all three points keep their outcome, the test stays green. `alley.py`'s
comment says "whose edge the fire's skin puts at 0.96 to 0.98 m ... (`tests/test_slice2_stall.py` holds all three)";
the test holds the bound and the stall's place, not the edge. Failure scenario: a change to the skin or the growth
law moves the edge by 5 cm either way and nothing turns red, while the stall's actual margin (0.16 m) shrinks by a
third. Fix (unverified as a test; the numbers are verified): bracket the edge by the scheme's error. The dt study puts
it at 0.1 mm; a bracket of lights at 0.955 m and doesn't light at 0.968 m is far outside that error and inside the
mutant's 5 cm. Correct `alley.py`'s comment to say which test holds what.

**WP3 (SHOULD-FIX). The margin is half a cell, "the error of a box authored on whole cells"; that is not an error the
outcome has.** `Fire` reads the stall's box bounds as floats; nothing about the fire's distance passes through cells,
and a box on whole 0.2 m cells is also whole at 0.1 and 0.05 m, so no grid quantizes the stall's position. The only
part of the outcome that passes through cells is the one ray, and it clears (WP-PN3 below). So the 0.1 m bar names a
source that contributes nothing, which CLAUDE.md calls a round number ("derived from its source's error ... never a
round number"). The sources the outcome does have are: the explicit-Euler skin, 0.1 mm (measured); and the gamey
tunables, which move the edge by ±5 cm for ±10% in χ and by −0.9/+1.4 cm over ambient 10–35 °C (measured). The stall as
placed (0.16 m inside the edge) is robust to all of those; the bar written for it just doesn't say why. Failure
scenario: a later tuning pass reads "half a cell" as the safety the design needs, tightens the placement to it, and a
radiant fraction of 0.27 (inside the 0.2–0.4 range published for wood fires) leaves the stall unlit. Fix (unverified):
state the margin as a design margin against named tunables with their measured sensitivities (for example, "survives
χ down to the value at which the edge reaches 0.80 m"), and write the bar from that; or, if the half cell stays,
name it a design choice, not an error.

**WP4 (SHOULD-FIX). `spikes/slice2/slice2_server/tank.py::sprayed_room_c`: on the shipped constants the clamp binds
for every room under 60.1 °C, so the "exact" balance the docstring states is exact almost nowhere the game would use
it, and what the clamp hides is a steam mass the room can't hold.** The clamp acts when `T0 < T_w + f m L / C` =
15 + 0.1·40·2.257e6/2e5 = 60.1 °C. The room runs at 20–26 °C, and the rack nears its trip when the room nears 60 °C
(its 20 K offset), so the room head always lands on the clamp: at 60 °C the formula gives 14.92 °C, clamped to 15.0, a
45 K drop that throws away the remaining 0.03 MJ; at 40 °C it throws away 4 MJ of the 9 MJ the steam is booked to
take. The root is the fixed evaporated fraction: 4 kg of steam into the room's 36 m³ (the room's own comment), whose
air holds about 0.46 kg of vapour at saturation at 15 °C and about 1.1 kg at 30 °C (saturation vapour density 12.8 and
30.4 g/m³). So the spray books 4–9 times the steam the air can take, and the clamp is the band-aid that keeps the
result above the water's temperature. The Hypothesis property test (`test_the_room_head_conserves_energy_wherever_it_stays_above_its_water`)
checks the balance only where the clamp doesn't act, so it never sees this regime. The room head is out of reach on
the shipped values today (`test_the_room_head_is_out_of_reach_with_the_shipped_values`, week 3), which is why this is
SHOULD-FIX and not BLOCKER; it becomes one the moment week 3 brings the head into reach. Fix (unverified): bound the
evaporated mass by what the room's air can take up to saturation at the mixed temperature (one root solve, or a
fixed-point iteration on `T`), which removes the clamp; or keep the gamey fraction and say in the docstring and
`room.yaml` that the clamp binds below 60 °C and the head's effect is "chill to the water's temperature". Trigger if
deferred: week 3's change that puts the room head in reach.

**WP5 (SHOULD-FIX). `spikes/slice2/slice2_server/data_center.py::DataCenter.hear`: the talk's heat is per message,
with no rate, so the client's send rate is a heat source on the rack.** Every `say` within `hear_range_m` of the
camera makes the server add an `ask`, and `hear` adds `talk_heat_j` (6 kJ, 0.1 K) to the rack, whether or not a voice
answers (with no voice configured, no line is spoken and the heat is still booked). `intents.parse` bounds a say's
length (`MAX_SAY`), not how many arrive per tick. From its 40 °C start the rack trips at 80 °C after 2.4 MJ: 400 says,
which a scripted client (or a held key in a client that repeats) delivers inside one tick. Failure scenario: the
player trips the AI's rack, and takes away its hand on the fan and the tank, by talking at it, which no reply was
spoken for. The energy itself is conserved (it flows through `rack.step`'s shed into the room's air), so this is a
rate, not a books, defect. Fix (unverified): charge the talk when a reply is actually produced, at most one per tick or
per `cooldown_s`, and say in `ai.yaml` what the cost is for; the Trust lens may want the rate limit at the server too.

**WP6 (NIT). `test_slice2_stall.py`'s module docstring credits the gap between 1.08 m and the edge to the skin's lag
alone.** Measured: 1.0775 → 1.0560 m (2 cm) comes from the fire never reaching `peak_power_w`: by the end of growth it
has burnt 4% of its fuel and its area has shrunk with it (`(m/m0)^(2/3)`), so its maximum is 411.6 kW. The other 9.4 cm,
1.0560 → 0.9616 m, is the lag (the skin's time constant, about 2 kJ/m²K over 48 W/m²K, roughly 40 s, against a fire
that peaks at 90 s and then decays). Say both. Separately, the gamey 300 °C ignition puts the critical flux at 8.8
kW/m², below the about 12 kW/m² that slice 1's own test cites for wood (`test_slice2_fire.py`); the band is therefore
wider than a realistic one. That is the slice's choice; one sentence in `fuel.yaml` would keep it from being read as
fire's.

**WP7 (NIT). `test_slice2_stall.py::test_in_the_alley_the_dumpster_lights_the_stall_through_its_line_of_sight`:
900 < tick < 1500 is a round-number band.** Measured: the alley lights the stall at tick 1191, the open-air run at
119.2 s. The derived bar is the open-air run's tick, give or take the one tick of the kindle's commit; that also makes
the test say what it is for (the line of sight changes nothing here). As written, a 25% change in the fire's growth
passes.

**WP8 (NIT). `ai.yaml` and `ai.Perception.stall_threat`: "the flux that lights it" is the flux below which it never
lights.** At the real burn the stall lights only where the peak flux reaches about 10.6 kW/m², 1.21 `q_c` (the edge's
flux: 0.3 × 411.6 kW / 4π(0.9616 m)²). So `stall_threat` saturates at 1 while the stall is still safe for fluxes
between `q_c` and 1.21 `q_c`. As a value for the AI that is fine; the label should say "the steady flux that would
light it", or the threat should read the skin's own approach to ignition.

**WP9 (NIT). The window: `room.py`'s docstring still says conduction "through the 0.4 m wooden wall is left out";
1.92 m² of that span is now glass.** Glass is opaque to the ray (R5, `los.PASSING`), the room node takes nothing
through the wall, and the window is 0.4 m of glass, about 60 times the thermal mass of a real pane, for the thin-feature
rule. All three are rulings, and right for the slice. In reality the window is the main path into the room for a fire
outside it (a pane passes part of a flame's near-infrared and cracks at a few tens of kelvin across it). Say "the wall
and its window" in `room.py`, and record transmittance and the pane's conduction as a known gap or a cut-list entry with
R5 as its trigger, so the ruling's "for now" has an owner.

## Checked and found sound

- **Glass and line of sight.** `test_slice2_window.py` holds the glass on whole cells, two cells thick, only there,
  inside the data center's span; the ray stops at the glass and reaches the cell in front of it. The window is east of
  the dumpster and the stall's ray (y = 2.3 m, z = 0.7 m) passes nowhere near it.
- **The stall's geometry.** 0.6 × 0.6 × 0.8 m on whole cells; exposed area 2.28 m², peak 452 kW, under the 500 kW
  action limit; 8.64 kg of fuel. The closed-form bound is a true upper bound: the skin's rate falls as it warms and the
  real flux never exceeds the bound's, and the bisection confirms nothing lights beyond 0.962 m.
- **The tank's closed form** is the balance it claims wherever the clamp does not act (the property test, and my
  algebra). `spend` is once only; `decide` never offers a spray with the tank empty, so `_carry_out` ignoring `spend`'s
  return is safe today.
- **The acts' heat.** `_cost` adds `act_heat_j` (30 kJ, 0.5 K on 60 kJ/K) to the rack's core; the next `rack.step`
  computes its shed from that raised core, so the room receives the injected heat and no joule is lost between the two
  nodes. A tripped rack pays nothing (`decide` returns `down` before scoring; `hear` checks `tripped`). With
  `cooldown_s` 5 s the acts are bounded at 6 kW, and in practice fan switches and one spray.
- **`stall_threat`** is 0 when the stall is burning or burnt out (`Sim._ai_step`), reads the same face, sources and line
  of sight as the skin (`_flux_on`), and uses the same ambient as the skin.

## Earlier findings whose trigger this diff reached

| Finding | Status (reviewer's) | Evidence |
|---|---|---|
| PN3 (round 1) one ray per source and target; at week 2's stall placement, check that the dumpster-to-stall ray clears by a cell and say so in `los.py` | open | No test checks the ray's clearance and `los.py` has no sentence on the extended flame. The ray itself clears comfortably: it runs along y = 2.3 m and z = 0.7 m (mid-cell on both axes) through the dumpster's own cells and 0.4 m of air, 0.3 m above the floor, and the alley run lights the stall one tick from open air. Fold: a two-line assertion that every cell on `cells_on_segment` between the two objects is air with its neighbours in y and z, plus the `los.py` sentence. |
