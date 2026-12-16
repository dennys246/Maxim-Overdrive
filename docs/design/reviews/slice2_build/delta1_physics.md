# Slice 2 build, delta round 1: Physics and resolution

Reader: Physics and resolution lens. Diff: f576dac against fc818ac. Source: NIST's CFAST Technical Reference Guide
(`cfast_tr.pdf`, `.worktrees/_tools/papers/`), §3.3 to §3.4, read through pdftotext. Experiments ran on an export of
f576dac under the scratchpad with `<worktree>/.venv/bin/python`. The worktree was not touched apart from this file.

Counts: 1 BLOCKER, 1 SHOULD-FIX, 1 NIT.

## BLOCKER

**DP1. `room.py::draws`, with the intake moved over the fire's axis: the fan takes all or nearly all of the fire's
convective power for the whole burn. The books close only because the clamp is binding, and the room, the rack and the
alley's cells all moved far from the numbers the rulings were made on.**

`draws` charges the fan `ṁ_fan c_p ΔT(point)`: every kilogram the fan takes is assumed to be at the intake point's
excess. Before the fold the intake was 0.3 m off the axis and the 1/e radius was too narrow (0.12), so the point read
226 K at peak and the fan drew about 113 kW (round 1's PH5, "about 38%"). The fold put the intake on the axis
(`alley.py::INTAKE_M` = (3.0, 2.3, 2.6), over the contents' centre) and widened σ to 0.14. The point is now the
centreline, about 590 K at peak, and `0.5 × 1005 × 590 ≈ 296 kW` is the whole convective power (288 kW). The
`min(f.convective_w, …)` clamp then decides the answer.

Measured over a lit dumpster (no douse, fan on, 720 s):

| t (s) | P (kW) | Q_c (kW) | drawn (kW) | share | to the cells (kW) | room (°C) | rack (°C) |
|---|---|---|---|---|---|---|---|
| 30 | 47.5 | 33.3 | 33.3 | 1.000 | 0.0 | 22.1 | 40.0 |
| 90 | 411.6 | 288.1 | 285.8 | 0.992 | 2.3 | 61.8 | 42.4 |
| 240 | 331.9 | 232.3 | 227.7 | 0.980 | 4.6 | 199.6 | 80.3 (trips) |
| 510 | 210.0 | 147.0 | 145.1 | 0.987 | 1.9 | 269.1 | 163.9 |
| 690 | 144.2 | 100.9 | 100.9 | 1.000 | 0.0 | 257.5 | 200.6 |

The clamp binds (the whole of Q_c drawn) on 1,738 of the 7,200 burning ticks, and the share never drops below 0.978.
After 120 s with the fan on, the hottest cell in the alley is 21.6 °C, and the air at the player's chest beside the
fire is 20.0005 °C. With the fan off, the same run gives a hottest cell of 168.6 °C. So a burning 400 kW dumpster with
the fan on leaves the alley's cells cold. The room peaks at 269 °C (it reached 105 °C at 420 s before the fold). The
rack trips at 239 s, not 436 s, and is baked to 200 °C, down for the rest of the fire.

Why this is wrong physics, not tuning. At the intake's height the plume carries far more mass than the fan takes. By
Heskestad's entrainment (CFAST TR eq. 3.17, total power at peak 412 kW, z − z0 = 1.48 m), ṁ_e is 1.45 kg/s. The fan's
0.5 kg/s is a third of the plume's mass. Taking that third at the centreline's temperature assumes the fan pulls only
core gas at the core's peak. Even a fan that took exactly the hottest third of a Gaussian plume (σ_u = 1.1 σ_ΔT,
eq. 3.25) would collect about 60% of Q_c (my estimate, density ignored, unverified). A well-mixed sample collects 34%.
Neither comes near 99%. The clamp was meant as a never-exceeded guard, but it is the operating point here: a bound
standing in for the law, which is the band-aid the standards name.

Why it is a BLOCKER. It is wrong on the shipped path. Every fire the fan sees loses its cells' heat, so a player's
heat debt near a fire depends on a switch in another room. Owner rulings O134 (3) and (4) were made on the "about
38%" figure. Nobody measured the two together or reported the result to the owner. The fold's commit message quotes
none of these numbers, and the week-1 exit numbers in the earlier commit messages (trip at 436 s, room 105 °C at
420 s) no longer hold. `test_every_joule_of_the_plume_lands_once_in_the_cells_or_the_room` asserts only
`drawn > 0.1 × Q_c`, so it passes at 99%.

Fix (the law is the author's to choose; the numbers below are measured, the choice is unverified): bound each fire's
draw by the share of the plume's mass the fan takes, as a mixed sample: `min(ṁ_fan c_p ΔT(point), Q_c · min(1,
ṁ_fan / ṁ_e(z − z0)))`, with ṁ_e from CFAST TR eq. 3.17 (cited). I planted exactly that in `draws` in the export and
reran the same scenario. The share runs 0.34 to 0.47 over the burn. The cells get 189 kW at peak. The room is 105 °C
at 330 s and peaks at 121.5 °C. The rack trips at 414 s. Those numbers are close to the week-1 tuning the owner saw.
Whatever law is chosen, add a test that holds the share below a cited bound at the dumpster's peak, so that a 99% draw
goes red. Report the before and after numbers to the owner, because rulings O134 (3) and (4) rest on them.

## SHOULD-FIX

**DP2. `sim.py::Sim.intake_c` and `sim.py::_ventilate`: two intake temperatures, and the client and the Observer
read the one the room never integrates.** `_ventilate` feeds the room `outdoor + Σdrawn / (ṁ c_p)`, which is the
clamped draw. `Sim.intake_c()` (read by `view.py` for the client's `intake_c` and by `metrics.py:74`) recomputes the
unclamped `room.intake_c`. Measured: at 30 s the client shows 100.7 °C while the room is fed 86.2 °C. At 630 to
690 s the client shows 250.6 against 249.5 and 224.5 against 220.8. `test_slice2_room_readers.py` pins the client's
`intake_c` to `sim.intake_c()`, the same wrong source, so it can't see the split. Under DP1's fix the gap becomes
589 against 217 °C at peak. Fix: one owner. The intake's temperature is what the fan's air carries, `outdoor +
Σdrawn / (ṁ c_p)`, computed once per tick in `_ventilate` and stored. `intake_c()` returns it, and with the fan off it
returns what the fan would draw (call `draws` without the flag). Add a reader test that compares it with the value the
room stepped on. *Unverified.*

## NIT

**DN1. `room.py` module docstring, "The books": "Every joule of a fire's convective power lands once, in the cells or
in the room."** The room receives `ṁ c_p (T_in − T_room)`. The remainder of the draw, `ṁ c_p (T_room − T_out)`,
leaves with the room's exhaust and is exported from the world. That accounting is right, but the sentence says
otherwise. Fix: "in the cells, in the room, or out with the room's exhaust".

## Fold status: round 1's Physics findings (read from the tree at f576dac)

| Finding | Status | Evidence |
|---|---|---|
| PH1 1/e radius | fixed | `WIDTH = 0.14`, cited to eq. 3.24, matches the PDF. `test_the_excess_falls_off_sideways_as_cfasts_gaussian` takes 0.14 from the source, not from `room.WIDTH`, and σ uses `T0 = T∞ + ΔT0` as eq. 3.24 does. |
| PH2 wall plume | fixed | The dumpster spans y 2.0 to 2.6 m, and the wall's face is at 3.6 m, so the gap is 1.0 m, more than D = 0.78 m. σ at the intake is about 0.36 m at peak, so the plume's 2σ edge clears the wall by about 0.6 m. `test_the_dumpster_stands_off_the_wall_under_the_ducted_intake` pins the gap. DP1 is a consequence of the move. |
| PH3 flame / cap | fixed | The 900 K comes from CFAST eq. 3.22 (`min(900 K, …)` on ΔT0) and is cited. The docstring now says the far-field form is used inside the mean flame, bounded only by the cap. CFAST's flame-height restriction (eq. 3.19) is on entrainment, so "like CFAST" stands. Note that the duct's end is inside the mean flame at peak (L = 1.81 m against 1.60 m), as the docstring allows. |
| PH4 below origin | fixed | `r <= D/2` reads the cap and anything further reads 0. Tested at 0.31 m and at 38 m. |
| PH5 books | fixed (the books), superseded by DP1 (the draw law) | The debit is on the shipped path. Planted: removing `- drawn_w` in `_apply` turns `test_every_joule…` red, and restoring it turns it green. The draw it debits is wrong (DP1). |
| PN1 hardcoded 0.7 | fixed | `Plume.power_w` carries the total. `test_the_virtual_origin_reads_the_total_power` varies the share. |
| PN2 summed plumes | fixed | `intake_c`'s docstring marks it gamey. The commit message lists PN2 as not folded, but the tree has the fix. |
| PN3 one ray | deferred | NIT. Trigger: week 2's stall placement test must check the dumpster-to-stall ray's margin. |
| PN4 splitting error | rejected (NIT, accepted) | With no envelope, τ_room = C/(ṁ c_p) = 398 s against dt = 0.1 s. The argument stands. Untested. |

## Checked and found sound

- **The room without an envelope.** The algebra is right: `T_eq = T_in + P/(ṁ c_p)`, `τ = C/(ṁ c_p)`, and the
  sealed branch is exact. With the fan off and no fire, the room only warms, at the rack's 3 kW / 200 kJ/K =
  0.9 K/min. The rack trips once the room passes about 60 °C (the rack runs 20 K over its air). The room then creeps
  toward 80 °C but cannot pass the rack's own trip temperature, so the AI gets its hand back every 30 s. No lock.
- **The trip leaves the fan.** `fan_running()` is gone. `_ventilate` uses `fan_on`, and
  `test_a_tripped_rack_leaves_the_fan_running` checks the stepped value against the closed form. Re-arming while the
  air holds the rack over its trip temperature is the stated behaviour, and the rack recovers once the fan cools the
  room after the fire.
- **The 900 K cap on the summed excess**, and its sharing among fires (`draws`' `scale`), conserve the capped total
  (`test_two_plumes_past_the_cap_share_it_by_their_excess`).
- **Ordering.** `_ventilate` now runs before `_apply`, on this tick's decisions. The rack and the room still step once
  per tick with the fires held over it. `Ignite(0.0)` passes `_within`'s inclusive lower bound, so a fully drawn fire
  is not refused.
- **Tests.** `test_slice2_room.py`, `test_slice2_sim_room.py` and `test_slice2_rack.py` pass in the export: 30 passed.
