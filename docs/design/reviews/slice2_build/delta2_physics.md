# Slice 2 build, delta round 2: Physics and resolution

Reader: Physics and resolution lens. Diff: b0d95db against f576dac, chiefly `spikes/slice2/slice2_server/room.py`,
`sim.py`, `data/room.yaml` and their tests. Source: NIST's CFAST Technical Reference Guide, §3.3 to §3.4 (eqs. 3.17 to
3.25), read as extracted text. Experiments ran on a `git archive` export of b0d95db under `<scratchpad>` with the
worktree's `.venv` and `PYTHONDONTWRITEBYTECODE=1`. The worktree was not touched apart from this file.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 3 NIT.

## Formulas checked against the source

- **Eq. 3.17** (`room.py::_entrained`): `0.196 (g ρ²/(c_p T))^(1/3) Q_c^(1/3) (z−z0)^(5/3) (1 + 2.9 Q_c^(2/3) /
  ((√g c_p ρ T)^(2/3) (z−z0)^(5/3))))`. The code matches term for term, with the convective power and the virtual
  origin from the total power, as the guide says. `height <= 0` returns 0.
- **Eq. 3.19** (`room.py::flame_height_m`): `L/D = −1.02 + 3.7 Q*^(2/5)`, `Q* = Q/(ρ c_p T √(gD) D²)` from the total
  power. Matches (`√g · D^2.5` is `√(gD) D²`).
- **Below the flame** (`room.py::plume_flow_kg_s`): `ṁ(z) = ṁ(L) z/L`, z measured from the fuel. Matches the guide.
  It is continuous at the tip (the `else` branch reads `_entrained(L)` there). A negative `L` (Q* below about 0.04)
  never satisfies `0 < z < L`, so small fires use eq. 3.17 directly. Correct.
- **Zero power**: `_entrained` gives 0 flow, `_share` gives 1, and the draw is `1 × 0 = 0`; `draws` already returns
  zeros when the summed excess is 0. No division by zero anywhere on that path.
- **Units**: watts, kg/s, K, m throughout; the share is a dimensionless ratio of mass flows.

## Measured on the shipped path

Lit dumpster, no douse, fan on, 720 s (the same scenario as delta 1's DP1 table):

| t (s) | P (kW) | Q_c (kW) | L (m) | intake in the flame | ṁ_plume (kg/s) | share | room (°C) | rack (°C) |
|---|---|---|---|---|---|---|---|---|
| 30 | 47.5 | 33.3 | 0.25 | no | 0.80 | 0.628 | 21.7 | 40.0 |
| 90 | 411.6 | 288.1 | 1.69 | yes | 1.47 | 0.341 | 38.4 | 41.2 |
| 240 | 331.9 | 232.3 | 1.49 | no | 1.36 | 0.368 | 88.1 | 55.7 |
| 510 | 210.0 | 147.0 | 1.11 | no | 1.19 | 0.421 | 120.3 | 88.1 |
| 690 | 144.2 | 100.9 | 0.84 | no | 1.07 | 0.467 | 120.0 | 100.0 |

The rack trips 414.7 s after lighting; the room peaks at 121.6 °C at 591 s. These match the numbers delta 1's planted
fix gave (105 °C at 330 s, peak 121.5 °C, trip at 414 s). The share is 1.0 for the first 130 ticks (13 s), as the
commit message says. The intake sits inside the mean flame for 728 of the 7,299 burning ticks (73 s around the peak).

## Can the tests fail

Eight mutants, each in its own scratch copy, run against `test_slice2_room.py`, `test_slice2_sim_room.py` and
`test_slice2_room_readers.py` (32 pass unmutated). Every one went red:

| Mutation | Red |
|---|---|
| `draws` back to `min(f.convective_w, …)` (no mass cap) | yes |
| `_share` without `min(1, …)` | yes |
| in-flame branch without `× above_base / tip` | yes |
| in-flame branch disabled | yes |
| eq. 3.17 without its `(1 + tail)` term | yes |
| `flame_height_m` on the convective power | yes |
| `_ventilate` debits the draw with the fan off | yes |
| `Sim.intake_c` back to the unclamped `room.intake_c` | yes |

## SHOULD-FIX

**DQ1. `room.py::_share` (through `plume_flow_kg_s`'s in-flame branch): inside the mean flame the fan is credited
with `Q_c · ṁ_fan / ṁ(z)`, the whole fire's convective power over a mass that shrinks to zero at the fuel. The lower
the intake, the larger the share, up to the whole fire: DP1's failure comes back for any intake within about 0.55 m of
the fuel.**

The mixed-sample cap rests on the energy flux through the plane at `z` being `Q_c` (CFAST's §3.3 statement, `Q_c +
ṁ_e c_p T_l`). That holds above the flame, where combustion is done. Inside the mean flame the guide supplies only the
entrainment rule (`ṁ(L) z/L`); it says nothing about the energy, and the heat released below `z` is less than `Q_c`.
Pairing the full `Q_c` with the in-flame mass makes the share grow as `L/z` as the intake drops.

Measured, a 412 kW fire (L = 1.69 m, ṁ(L) = 1.55 kg/s, fan 0.5 kg/s), intake on the axis at height h over the fuel:

| h (m) | 0.05 | 0.30 | 0.60 | 1.00 | 1.60 | 2.00 |
|---|---|---|---|---|---|---|
| drawn / Q_c | 1.000 | 1.000 | 0.910 | 0.546 | 0.341 | 0.264 |

At h = 0 and below the fuel's top (`_entrained` returns 0 flow, so `_share` returns 1) the fan also takes the whole
fire. So a fan just over a fire takes 100% of its heat, and the cells over it get
nothing, the same physics DP1 named. On the shipped path the intake is at 1.6 m and inside the flame only near the
peak, so the over-draw is about 6% (0.341 against 0.322 at 90 s) for 73 s. The trigger is any intake lower than
`alley.py::INTAKE_M`, or a bigger fire under it (L grows as Q^(2/5)), which the stall and later slices may bring.
`test_the_plume_carries_heskestads_entrained_mass…` pins `plume_flow_kg_s` (correct as the guide's mass), but no test
holds the draw's share at an intake inside the flame, and `test_at_its_peak…` at tick 1200 (in the flame, L = 1.65 m)
pins the overstated share.

Fix (verified numerically; the physical assumption is mine, not CFAST's): share the fan's mass against the flame tip's
flow when the intake is inside the flame, i.e. in `_share` use `plume_flow_kg_s(fire, max(at.z_m, fire.base_z_m +
max(0, L)))`. That is the same linear-in-height assumption the guide makes for mass, applied to the heat released
below `z`, so the two cancel and the share is constant below the tip. Planted in an export: the share is 0.322 at every
h from 0.05 m to 1.60 m, and 0.264 at 2.0 m (unchanged above the flame). The shipped run moves little: trip 414.7 s →
417.1 s, room peak 121.56 → 121.31 °C. Two tests go red under it, as they should, because they pin the current rule:
`test_at_its_peak_the_fan_takes_its_share_of_the_plumes_mass_not_the_whole_fire` (expects `fan / ṁ(z)`) and
`test_two_plumes_past_the_cap_share_it_by_their_excess_each_within_its_mass` (its intake at 0.8 m is in the flame).
Whatever rule the author chooses, add a test that an on-axis intake low in the flame takes no more than the tip's
share. If the author keeps the current rule, the docstring of `draws` should say it credits the whole `Q_c` inside the
flame and name the low-intake limit.

## NIT

**DQ2. `room.py::draws`, `_share`: each fire's share is the whole fan's flow over its own plume's flow, so with two
plumes at the intake the fan's mass is counted once per fire.** Two co-located 200 kW fires, intake on the axis at
3 m, fan 0.5 kg/s: the draws sum to 51.6 kW (shares 0.18 each). Treated as one 400 kW fire over a disc of twice the
area (my construction, unverified as the right merger), the mixed sample is 36.8 kW, so about 40% over. The `ṁ c_p
ΔT` term still caps the sum at 900 K of excess. Not on the shipped path: the pallet's plume reads zero at the intake.
`test_two_plumes_past_the_cap…` codifies the per-fire rule. Fix: note it next to `intake_c`'s "plumes don't add"
gamey remark, or split the fan's flow among the fires by their excess. *Unverified.*

**DQ3. Stale text after the fold.** `alley.py`'s comment over `INTAKE_M` says "What the fan draws is the plume's air
at this point (`room.intake_c`)", and `room.py`'s module docstring opens on "the plume that the fan's intake draws
from" with only the point excess described. The fan's air is now the mass-capped draw, a mixed sample at about 195 K
excess at peak against a 590 K centreline. `room.intake_c` has no caller left outside its own test
(`test_the_intake_adds_every_fires_plume_and_caps_the_sum`). Fix: point both at `draws`, and drop `room.intake_c` or
say what still reads it.

**DQ4. `room.py`: two forms of Q* in one module.** `flame_height_m` computes Q* from the module's ρ, c_p and the
passed ambient; `virtual_origin_m` uses the dimensional `0.083 Q^(2/5)` (standard air). At 412 kW they give z0 =
0.127 m (code) against 0.147 m from eq. 3.18 with the module's own constants. A 2 cm shift in z0 moves ṁ at the intake
by about 2%. Fix: compute z0 from eq. 3.18 with the same Q* as `flame_height_m`, and update the handbook-factor test.
*Unverified.*

The new bound `0.25 < share < 0.5` in `test_at_its_peak…` is a round-number band, which the standards no longer
allow for a new bar; its exact assertion (`share == fan / ṁ`) carries the check, so the band adds little. Left to the
author, not counted.

## Fold status: delta 1's Physics findings (read from the tree at b0d95db)

| Finding | Status | Evidence |
|---|---|---|
| DP1 the fan takes the whole fire | fixed | `draws` caps at `Q_c · min(1, ṁ_fan / ṁ_plume(z))` with eq. 3.17; the share is 0.34 to 0.48 once established; the cells get about 190 kW at peak. Removing the cap turns `test_at_its_peak…` and `test_the_fan_never_takes_more…` red. The in-flame remainder is DQ1, a new finding, not a reopening. |
| DP2 two intake temperatures | fixed | `_ventilate` computes `_intake_c` once from the draws, `room.step` and `Sim.intake_c()` read it, and with the fan off it reports what the fan would draw while the debit is zeroed (`taken`). Reverting `intake_c()` to `room.intake_c` turns the books test's "one intake" assertion red. |
| DN1 books docstring | fixed | "in the cells, or in the fan's air, which heats the room and leaves with its exhaust." |
| PN3 one ray (round 1) | deferred, unchanged | Trigger: week 2's stall placement test. |
| PN4 splitting error (round 1) | rejected, unchanged | Argument stands; τ_room ≈ 400 s against dt = 0.1 s. |

## Checked and found sound

- **The books.** `_apply` debits `drawn_w` from the convective share; `_ventilate` returns zeros with the fan off, so
  the cells get all of `Q_c` (asserted). `zip(..., strict=True)` holds since `drawn` has one entry per burning
  decision. The draw never exceeds `Q_c` (share ≤ 1), so `Ignite` never sees negative power.
- **Ordering.** `_intake_c` is set before `room.step` on the same tick; before the first tick it is the outdoor air;
  with no fire `draws([])` returns `()` and the intake reads outdoor.
- **room.yaml** changed a comment only ("its time constant about 7 min"): τ = 200 kJ/K / (0.5 × 1005) = 398 s. Right.
- **Tests.** The three room modules pass in the export: 32 passed.
