# Slice 2 build, delta round 3: Physics and resolution

Reader: Physics and resolution lens. Diff: ea40925 against b0d95db, chiefly `spikes/slice2/slice2_server/room.py`,
`alley.py`, `__init__.py`, `test_slice2_room.py`, `test_slice2_sim_room.py`, `test_slice2_room_readers.py` and the
rebuilt fixture `session_slice2-log-4.jsonl`. Source: NIST's CFAST Technical Reference Guide, §3.3 (eqs. 3.17 to
3.19), read as extracted text. Experiments ran on a `git archive` export of ea40925 under `<scratchpad>` with the
worktree's `.venv` and `PYTHONDONTWRITEBYTECODE=1`; mutants and the planted fix each in their own copy. The worktree
was not touched apart from this file.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 2 NIT.

**A correction to delta 2 first.** DS1 below is a flaw in the fix I proposed for DQ1 and marked verified. I checked
the share at intakes from 0.05 m to the tip and saw it constant, and took that as the point; I did not check it
against the very assumption I wrote down for it ("the heat released below z shrinks with z as the mass does"). The
author folded it as proposed, so the defect is mine as much as the fold's.

## Formulas checked against the source

- **Eq. 3.18** (`room.py::virtual_origin_m`, `_q_star`): the guide's `z0/D = −1.02 + 1.4 Q*^(2/5)`, `Q* = Q / (ρ∞ c_p
  T∞ √(gD) D²)`, "defined in terms of the total heat release rate". The code matches: `√g · D^2.5` is `√(gD) D²`, the
  total power is used, and `flame_height_m` now reads the same `_q_star`. Units: W / (kg m⁻³ · J kg⁻¹ K⁻¹ · K · m^½
  s⁻¹ · m^(5/2)) is dimensionless. At 412 kW, z0 = 0.147 m (was 0.127 m from the handbook's dimensional form, DQ4).
- **z0 below the tip always.** `L − z0 = D · 2.3 Q*^(2/5) > 0` for any `Q > 0`, so the flame tip is always above the
  virtual origin and `ṁ(L) > 0` whenever `L > 0`. When `L ≤ 0` (small fires), `max(z, tip)` is the intake itself and
  the old rule applies unchanged. So `_share` divides by zero nowhere new.
- **In flame, the drawn heat is independent of the power.** Inside the flame the draw is `Q_c ṁ_fan / ṁ(L)`. With
  eq. 3.18 and 3.19 on one Q*, `L − z0 ∝ Q^(2/5)`, so `ṁ(L) ∝ Q_c^(1/3) Q^(2/3) (1 + const)`: proportional to `Q_c`
  at a fixed radiant share and diameter. The draw is then a constant, and so is the intake: on the shipped run it
  reads 207.3 °C flat from 90 s to 150 s while the fire falls from 412 to 379 kW. That is a correct consequence of
  Heskestad's tip entrainment scaling with `Q_c` (about 1/(ṁ(L) c_p) ≈ 187 K of excess per unit share), not a bug;
  noted so nobody files the flat HUD line as one.
- **Zero power**: `_q_star` is 0, `plume_excess_k` returns 0, `draws` returns zeros; with a zero fire beside a live
  one, the zero fire's part of the flow is 0 and its draw is 0 (`min(…, 0)`). Measured: `draws([zero, live])` gives
  `(0.0, 63.6 kW)`, the live fire's draw alone.
- **A fire with zero excess at the intake** beside one with excess: its part of the fan's flow is 0; the other gets
  the whole fan. Measured: identical to the live fire alone (63,556 W both ways).
- **At the tip**: `max(z, tip)` is continuous there, and so is the draw (0.3269 just below, at and 0.3247 just
  above the tip of a 288 kW fire).

## Measured on the shipped path

Lit dumpster, no douse, fan on, 730 s, at ea40925: the rack trips 413.4 s after lighting (414.7 s at b0d95db), the
room peaks at 122.5 °C at 591 s (121.6 °C at b0d95db). The intake is inside the mean flame for 728 of 7,299 burning
ticks, as before. The share at 120 s is 0.341, as the commit message says (0.340). The fold's net effect is small
because DQ1 (a lower share inside the flame) and DQ4 (z0 2 cm higher, so less entrained mass and a higher share
above it) pull in opposite directions; both are right on their own terms.

## Can the tests fail

Mutants, each in its own export, against the three room modules (34 pass unmutated):

| Mutation | Red |
|---|---|
| `_share` back to the mass at the intake (DQ1 reverted) | yes, 3 tests |
| the fan's whole flow to each fire (DQ2 reverted) | yes, 2 tests |
| the flow split by count, `flow / len(fires)`, not by excess | yes, `test_two_plumes_past_the_cap…` only |
| z0 back to `0.083 Q^(2/5) − 1.02 D` (DQ4 reverted) | yes |
| `_q_star` on the convective power | yes, 3 tests |
| eq. 3.18's 1.4 as 1.5 | yes |
| the tip read without `base_z_m` | yes, `test_at_its_peak…` only |

The by-count mutant is caught by one test only, and only because its two fires differ; the new DQ2 test uses two like
fires and cannot tell the split by excess from a split by count. Not a finding: one red test suffices.

## SHOULD-FIX

**DS1. `room.py::_share`: inside the flame, once the fan's flow exceeds the plume's mass at the intake, the fan is
credited with more heat than the module's own assumption says was released below the intake. An intake within about
half a metre of the fuel of the dumpster's peak fire takes a third of it; one under the fuel takes a third too.**

The module docstring states the rule: below the flame tip the plume's mass shrinks as `ṁ(L) z/L` "and so, gamey, does
the heat released below z". Under that assumption the plume at height `z` carries `Q_c z/L`. When `ṁ_fan ≥ ṁ(z)` the
fan takes the whole plume there, which carries `Q_c z/L`; it cannot carry `Q_c ṁ_fan / ṁ(L)`, which is larger exactly
when `ṁ(z) < ṁ_fan`. The code takes `min(1, ṁ_fan / ṁ(L))` at every in-flame height, so the draw stays at the tip's
value all the way down to the fuel, and (because `max(z, tip)` holds for any z) below it.

Measured, a 288 kW-convective fire (`_fire(288e3)`, L = 1.88 m, ṁ(L) = 1.53 kg/s, fan 0.5 kg/s), intake on the axis
at height h over the fuel's top:

| h (m) | −0.30 | 0.00 | 0.05 | 0.30 | 0.60 | 1.00 | 1.88 |
|---|---|---|---|---|---|---|---|
| ṁ(h) (kg/s) | 0 | 0 | 0.041 | 0.244 | 0.489 | 0.814 | 1.530 |
| drawn / Q_c, shipped | 0.327 | 0.327 | 0.327 | 0.327 | 0.327 | 0.327 | 0.327 |
| drawn / Q_c, the stated assumption | 0 | 0 | 0.027 | 0.160 | 0.320 | 0.327 | 0.327 |

At h = 0.05 m the shipped rule is 12 times what the stated model allows; an intake 0.3 m under the fuel's top (inside
the dumpster) draws a third of the fire. The cells over the fire lose that heat, which is DP1's failure in a smaller
form. Not on the shipped path: at the shipped intake (1.6 m over the fuel) ṁ(z) ≥ 1.3 kg/s at the peak, well over the
fan's 0.5 kg/s, so the two rules agree there. The trigger is an intake lower than about 0.55 m over a fire of this
size (the crossover is where `ṁ(z) = ṁ_fan`, i.e. `z = L ṁ_fan/ṁ(L)`), which the stall and later slices may bring.
`test_inside_the_flame_the_fan_takes_no_more_than_at_its_tip` pins the over-credit at h = 0.05 m and 0.3 m: it
asserts equality with the tip's draw at heights where the stated model gives less.

Fix (verified): take the smaller of the fan's flow and the plume's mass at the intake, over the mass at the intake or
the tip, whichever is higher:

```python
plume = plume_flow_kg_s(fire, max(at.z_m, tip_z_m), ambient_k=ambient_k)
here = plume_flow_kg_s(fire, at.z_m, ambient_k=ambient_k)
return 1.0 if plume <= 0.0 else min(1.0, min(flow_kg_s, here) / plume)
```

Above the tip `here == plume`, so it reduces to the current `min(1, ṁ_fan/ṁ(z))`; inside the flame it is
`min(z/L, ṁ_fan/ṁ(L))`; `plume <= 0` keeps today's behaviour below the virtual origin of a fire with `L ≤ 0`. Planted
in an export: the table's last row is reproduced to four places at every height; the shipped run is unchanged (trip
413.4 s, room peak 122.50 °C at 591 s, and the committed fixture still replays to its end digest under `MAXIM_OVERDRIVE_ALL_TIERS=1`, so the fix needs no
fixture rebuild. Two tests go red under the plant, both rightly: the DQ1 test (above), and
`test_a_fan_bigger_than_the_plume_takes_the_whole_fire_and_no_more`, whose intake (0.3 m over the virtual origin of a
10 kW fire) is inside its flame, where the stated model gives `Q_c z/L` = 0.75 `Q_c`, not the whole fire; its intake
should move above the tip. The DQ1 test's in-flame heights below the crossover should then assert `Q_c · z/L`, and one
assertion below the fuel's top (draw 0) would pin the second half.

## NIT

**DN1. `test_slice2_room.py::test_the_fans_flow_is_counted_once_however_many_fires_share_it` and `room.py::draws`'s
docstring present the split as the right answer, but it is a gamey rule that now under-counts co-located fires.** Two
co-located 140 kW-convective fires, intake on the axis at 3 m, fan 0.5 kg/s: the pair draws 28.5 kW, what one alone
draws, as the test asserts. Merged into one fire of twice the power over twice the area (delta 2's construction, still
unverified as the right merger), the draw is 41.9 kW: the pair is now 32% under it, where before the fold it was 40%
over. The books are sound either way (each draw ≤ its `Q_c`, the sum ≤ the fan's `ṁ c_p ΔT`). Fix: mark the split
gamey in the docstring, as the in-flame rule is, and word the test's docstring as the rule's invariant ("counted
once"), not as physics ("what one alone would"). *Unverified.*

**DN2. `room.py` module docstring, "What the fan draws": "the share is taken against the flame tip's flow, the one
ratio both shrink by".** Correct only while the fan takes part of the plume (`ṁ_fan < ṁ(z)`); see DS1. If DS1 is
folded, the sentence should say the fan takes the plume's mass at the intake or its flow, whichever is less, over the
tip's.

## Fold status: delta 2's Physics findings (read from the tree at ea40925)

| Finding | Status | Evidence |
|---|---|---|
| DQ1 the whole fire in the flame | fixed | `_share` reads `plume_flow_kg_s` at `max(at.z_m, tip)`; at h = 0.05 m the draw is 0.327 of `Q_c`, not 1.0. Reverting it turns 3 tests red. The remainder (the share stays at the tip's value where the plume at the intake is lighter than the fan's flow) is DS1, a new finding against my own proposed fix, not a reopening of DQ1. |
| DQ2 the fan's flow counted per fire | fixed | `draws` passes `flow_kg_s * e / total` to `_share`; two like fires sum to one's draw. Reverting turns 2 tests red. The split's physical bias is DN1. |
| DQ3 stale text, `intake_c` without callers | fixed | `alley.py`'s comment and the module docstring point at `draws`; `room.intake_c` and its test are gone; `git grep` finds no caller (`Sim.intake_c` is the sim's own reader). |
| DQ4 two forms of Q* | fixed | `virtual_origin_m` is eq. 3.18 on `_q_star`, shared with `flame_height_m`; the test writes eq. 3.18 out; the old form, the convective power and a 1.5 coefficient each turn it red. |
| Round-number band (not counted) | fixed | `0.25 < share < 0.5` and `1.0 < ṁ < 3.0` are gone beside their exact pins. |
| PN3 one ray (round 1) | deferred, unchanged | Trigger: week 2's stall placement test. |
| PN4 splitting error (round 1) | rejected, unchanged | Argument stands. |

## Checked and found sound

- **The books.** Each draw is `min(share · Q_c, ṁ_i c_p ΔT_capped · e_i/Σe)` with `share ≤ 1`, so no fire gives more
  than its `Q_c` and the cells never get a negative power; the parts of the fan's flow sum to the fan's flow, and the
  sensible terms sum to at most `ṁ c_p · min(900 K, Σe)`, the fan's air at one plume's cap. `Sim._ventilate` (not in
  the diff) still derives the intake from `Σ draws / (ṁ c_p)`, so the room receives exactly what the fires lost.
- **Several fires with zero summed excess**: `draws` returns zeros before any division by `total`.
- **The fixture** is rebuilt at the same `slice2-log-4` with a new end digest; the replay at ea40925 matches it
  (`test_the_committed_session_log_still_replays` under `MAXIM_OVERDRIVE_ALL_TIERS=1`: 1 passed). Its version-naming question is the Wire lens's, not this one's.
- **The DX4 test** (`test_before_its_first_tick…`) pins the intake before the first tick at the outdoor air, which is
  what `_intake_c`'s initialiser sets.
