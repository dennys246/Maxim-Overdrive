---
version: 1
id: fires-don-t-consume-fuel-once-nothing-solid-is-left-under-a
slug: fires-don-t-consume-fuel-once-nothing-solid-is-left-under-a
title: 'Fires don''t consume fuel: once nothing solid is left under a fire, it heats air.'
date: unknown
kind: physics
gate: tests/test_cross_tier.py::test_a_fire_that_has_burned_its_fuel_stops_heating
closes_at: 6.1b, the torch pilot (TP6), deletes its gate (`docs/design/torch_pilot.md` §9.4, `docs/roadmap.md`)
---
**Fires don't consume fuel: once nothing solid is left under a fire, it heats air.** Heat's deposit spreads a fire's
power over the solid cells its sphere overlaps, and falls back to the air cells when there are none. Air has about
1/1000 of wood's ρc, so the runaway is enormous. On the 3×3×2 m crate scene at 500 kW, radius 0.3 m: the crate goes and
a cell passes 2000 °C at 243 s at 0.2 m (201.5 s at 0.1 m); peaks reach 423,810 and 578,046 °C by 360 s (2026-11-22).
The snapshot clamps at 6000 °C; the heat still conducts. The fix is a fire that goes out when it has nothing to burn. It
blocks the exit test's "burn away", so it lands before the tile's crate scenario is gated. On generated objects (the
spec generator spike's M5: 100 kW, 0.3 m, 30 turns of 6 s, `docs/design/research/specgen_spike/stage1/world_side.md`,
2026-11-28, dev), the solid under the sphere is gone within 30 turns for 126 of 577 lit solid specs from the small model
under A3 and 183 of 732 from the reference model; from that turn the fire heats air. *Fixed 2026-11-15, the other half:*
power went into cells destroyed mid-turn (16,619 °C by turn 30); it is now recomputed after any substep that destroys
cells (peaks 538 °C at 0.2 m, 613 °C at 0.1 m). Guards:
`tests/test_heat.py::test_a_cell_destroyed_mid_turn_gets_no_more_source_power` and
`tests/test_cross_tier.py::test_a_fierce_fire_never_heats_any_cell_past_the_flame_temperature`.
- **On `kindle`** (5b PR (3a), O260 R1, 2026-12-22): the gate's fire is a 500 kW, 0.3 m pilot kindled on the crate's
  top face (`tests/_kindled.py`), since no v1 log carries `ignite`. A cell passes 2000 °C at 207.5 s at 0.2 m and
  126 s at 0.1 m; peaks reach 530,973 and 836,639 °C by 360 s.
