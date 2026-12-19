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
burn lost 42.2 of 84.0 MJ to 14 destroyed cells (commit 6e8f037). Gated 2026-12-19: a strike at the energy
limit on the determinism scene's crate, after a 500 kW fire for 60 s, loses 34.36 of the scene's 186.81 MJ above 0 °C
at 0.2 and 0.1 m. The mass ledger step books the destroyed cells' heat with their mass (O226).
