---
version: 1
id: fires-diverge-across-rigs-mid-burn-so-fire-outcomes-don-t
slug: fires-diverge-across-rigs-mid-burn-so-fire-outcomes-don-t
title: Fires diverge across rigs mid-burn, so fire outcomes don't yet keep the verification rule.
date: unknown
kind: physics
gate: tests/test_act_validation.py::test_the_fiercest_allowed_fire_has_the_same_outcome_at_every_rig_on_every_turn
closes_at: 6.1b, the torch pilot (TP6), deletes its gate (`docs/roadmap.md`)
---
**Fires diverge across rigs mid-burn, so fire outcomes don't yet keep the verification rule.** Measured at the
largest fire actions allow (500 kW, 0.3 m radius) on the 3×3×2 m crate scene, recording crate integrity every 6 s: the
0.2 and 0.1 m spread first exceeds 0.1 at 114 s (0.743 / 0.630) and peaks at 0.259 (2026-11-22; the 0.19 recorded
before was stale). Older three-rig figures, in 6 s turns: it narrows near turn 30 only because the curves cross, and
from about turn 30 the fuel gap takes over (at 40 turns, integrity 0.02 / 0.26 / 0.34 and peaks of 620 / 1.4×10⁵ /
1.4×10⁵ °C). Smaller radii or more power diverge sooner: at a 0.2 m radius the onsets are 11 / 8 / 7, and at 1 MW
integrity at turn 30 is 0.00 / 0.26 / 0.34. `temperature_max` diverges too (540 / 614 / 978 °C at turn 27). **The
cause is measured:** the crate's mean temperature agrees between laptop and rig to within 1 °C through turn 22, so the
crate's heat content agrees, but the degradation driver (the mean of the excess of each cell's temperature over the
limit, in `damage/thermal.py`) is 1.3–1.5× larger at rig. The law does converge, slowly (integrity at turn 22 is 0.703
/ 0.567 / 0.514, roughly first order), but the coarse rig sits far off, because a threshold is applied to cell means
(CLAUDE.md, "Reconstruct, decide at the point, integrate upward"). Scaling the rate by cell size would make the gate
pass and is a band-aid; the law itself is held by a closed-form test at every rig
(`tests/test_validation.py::test_thermal_degradation_follows_its_closed_form_at_every_rig`). The fix is the Phase 1
fuel model, with burning as a rate driven by heat content. Its red gate checks the spread on every turn for 60 turns. Until
then, `ignite`'s ceilings in `data/world/actions.yaml` (at most 500 kW, a radius of at least 0.3 m) keep fires at the
powers this physics has been measured at; they make no claim about agreement across rigs.
- **On `kindle`** (O260 R1, 2026-12-22; on the crate's top face): the spread first exceeds 0.1 at turn 25 and
  peaks at 0.296 at turn 34; a cell passes 2000 °C from turn 34 at 0.2 m and turn 20 at 0.1 m, where the gate fails.
