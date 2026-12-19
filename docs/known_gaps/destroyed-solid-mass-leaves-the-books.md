---
version: 1
id: destroyed-solid-mass-leaves-the-books
slug: destroyed-solid-mass-leaves-the-books
title: Destroyed solid mass leaves the books.
date: '2026-12-19'
kind: physics
gate: tests/test_destroyed_mass.py::test_destroying_keeps_the_mass_on_the_books
closes_at: the mass ledger step (phase1/mass-ledger), before 6.0b (O226)
---
**Destroyed solid mass leaves the books.** `world_model.md` §2 says mass is never silently deleted (D22's
foundation): destroyed solid mass moves to the zone's fines species, "so the ledger is exact from day one". The code
doesn't: `MaterialGrid.destroy`, which Topology runs for both destroy requesters (`damage.loads`, the strike, and
`damage.thermal`), sets the cells to air at integrity 0 and books their mass nowhere. No zone, fines species or mass
ledger exists in `src/`.

**Why it was never built:** D22 (2026-11-16) wrote the rule; D26 (2026-11-17) moved zones to Phase 2, so its
destination has no Phase 1 form, and none was chosen. `world_model.md` §10 still lists "Fines from destroyed mass" in
row 8b, which D26 retired. The heat half has an owner but no builder (`tile_and_client.md` §5.4's `removed_with_mass`;
`destroying-a-cell-removes-its-heat`); cell mass has neither.

**Measured** (2026-12-19, on e48e5176, the determinism scene's 0.6 m wood crate, 129.6 kg):
- a strike at the energy limit destroys the whole crate: 129.6 kg leaves the books at 0.2 m (27 cells) and 0.1 m (216);
  a 1 MJ strike leaves a rim standing and loses 33.6 kg;
- a 500 kW fire alone destroys cells thermally: 33.6 kg lost in 180 s at 0.2 m, 81.6 kg at 0.1 m.

The loss only accumulates: nothing books it back.

**A second finding, owned elsewhere:** the fire's two numbers disagree 2.4× at 180 s (1.6× at 150 s; nothing is lost
by 120 s), so thermal burn-through itself breaks the verification rule. That is
`fires-diverge-across-rigs-mid-burn-so-fire-outcomes-don-t`'s, gated strictly until 6.1b, its cause measured there
(`damage/thermal.py` thresholds cell-mean temperatures, against world_model §3).

**The fix** (O226): the mass ledger step books destroyed mass on a world-level total, through a declared writer inside
the step's window (`sim_core.md` §5.1), digested and checkpointed. `_booked_kg` in the gate then adds it, and every
case flips. The step adds the Hypothesis property over strikes, and its brief settles what the total is made of (gas
fines or an inert debris pool: world_model Physics B4, open under O203).
