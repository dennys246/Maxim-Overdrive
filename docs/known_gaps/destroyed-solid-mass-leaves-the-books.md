---
version: 1
id: destroyed-solid-mass-leaves-the-books
slug: destroyed-solid-mass-leaves-the-books
title: Destroyed solid mass leaves the books.
date: '2026-12-19'
kind: physics
gate: tests/test_destroyed_mass.py::test_a_strike_keeps_the_mass_it_destroys_on_the_books
closes_at: the mass ledger step (phase1/mass-ledger), before 6.0b (O226)
---
**Destroyed solid mass leaves the books.** `world_model.md` §2 says mass is never silently deleted (D22's
foundation): a strike that destroys solid mass moves it to the zone's fines species, "so the ledger is exact from day
one". The code doesn't: `MaterialGrid.destroy`, which Topology calls for both of its destroy requesters
(`damage.loads`, the strike, and `damage.thermal`), sets the cells to air at integrity 0 and books their mass nowhere.
No zone, fines species or mass ledger exists in `src/`.

**Why it was never built:** D22 (2026-11-16) wrote the rule; D26 (2026-11-17) moved zones and combustion per zone to
Phase 2, so the destination the rule names has no Phase 1 form, and no Phase 1 substitute was chosen. `world_model.md`
§10 still lists "Fines from destroyed mass" in row 8b, which D26 retired. The object-side contracts already have a
Phase 1 form for energy (`removed_with_mass`, `tile_and_client.md` §5.4; `removed_kg`, `fire_solid.md`), but not for
cell mass.

**Measured** (2026-12-19, on e48e5176, the determinism scene's 0.6 m wood crate, 129.6 kg):
- one strike at the energy limit and 0.2 m sigma destroys the whole crate: 129.6 kg (0.216 m³ × 600 kg/m³) leaves the
  books at 0.2 m (27 cells) and at 0.1 m (216 cells);
- a 500 kW fire alone over 180 s destroys cells thermally: 33.6 kg lost at 0.2 m, 81.6 kg at 0.1 m.

**A second finding, owned elsewhere:** those two numbers disagree 2.4× across grids, so thermal burn-through itself
breaks the verification rule, not only its accounting. That disagreement is
`fires-diverge-across-rigs-mid-burn-so-fire-outcomes-don-t`'s: the same scenario, already gated strictly, with its
cause measured there (`damage/thermal.py` applies its threshold to cell-mean temperatures, against world_model §3).

The loss only accumulates: nothing ever books it back, so a session's missing mass is the sum of everything destroyed.
The heat those cells held is lost the same way (`destroying-a-cell-removes-its-heat`).

**The fix** (O226) gives destroyed mass a booked world-level destination in the mass ledger step, written by a
declared writer inside the step's window (`sim_core.md` §5.1), saved and in the tick digest. Then `_booked_kg` in the
gate adds it, and the gate flips. What the total is made of (gas fines or an inert debris pool) is the step's brief's
to settle: world_model Physics B4, open under O203.
