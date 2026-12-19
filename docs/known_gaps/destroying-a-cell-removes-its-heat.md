---
version: 1
id: destroying-a-cell-removes-its-heat
slug: destroying-a-cell-removes-its-heat
title: Destroying a cell removes its heat
date: unknown
kind: physics
gate: tests/test_destroyed_mass.py::test_a_strike_keeps_the_heat_it_destroys_on_the_books
closes_at: the mass ledger step (phase1/mass-ledger), before 6.0b (O226)
---
Destroying a cell removes its heat (it becomes air at air's heat capacity). Measured: a 5.4-minute crate-and-pallet
burn lost 42.2 of 84.0 MJ to 14 destroyed cells (commit 6e8f037). Gated 2026-12-19: after a 500 kW fire for 60
s on the determinism scene's crate, a strike at the energy limit loses 34.36 MJ above 0 °C at 0.2 and 0.1 m (29.96 of
the 30.00 MJ the fire added, and 4.40 MJ the crate held at its 20 °C start); a 1 MJ strike loses 15.86 / 16.04 MJ.
The gate covers strikes only; heat lost to destruction by fire, this gap's first measurement, is the mass ledger
step's case to add. The contract that books it is `tile_and_client.md` §5.4's `removed_with_mass`; the mass ledger
step builds it for cells (O226's author's reading).
