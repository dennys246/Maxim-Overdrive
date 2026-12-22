---
version: 1
id: the-debris-pool-never-cools
slug: the-debris-pool-never-cools
title: The debris pool never cools
date: '2026-12-19'
kind: physics
gate: 'none: a model limitation (validation), not a verification miss; the ledger meters the pool''s J every tick'
closes_at: Phase 2's zones, which hold the pool per zone and exchange its heat with the zone's gas and floor (O249)
---
**The debris pool never cools.** Destroyed solid mass and its sensible heat go to an inert, world-level debris pool
(`world_model.md` §2, O249) that exchanges heat with nothing in Phase 1: a crate burned at 542, 660 and 1,065 °C (the
hottest destroyed cells, 500 kW for 180 s at 0.2, 0.1 and 0.05 m, measured 2026-12-19 on eff62f1a and dfc76eea) keeps that heat in the pool for
the rest of the run, where real rubble would warm the floor and the room. The pool's J is relative to 0 °C
(`heat.heat_energy_j`'s reference), so rubble re-materialised from it in Phase 2 starts from the same reference. The
books stay exact; only where the heat sits is wrong. Phase 1's world box is insulated anyway (`heat.py`), so nothing
leaves the world either way.
