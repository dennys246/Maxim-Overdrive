---
version: 1
id: O216
slug: a-fuel-insertion-lands-at-the-end-of-its-batch
title: "`fire_solid.md`: An accepted fuel object lands at the end of its batch, like an imagined object's cells; nothing is pending between batches (owner, 2026-12-18)."
date: '2026-12-18'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_solid.md
  cell: "§1.4"
---
**`fire_solid.md`: An accepted fuel object lands at the end of its batch, like an imagined object's cells; nothing is pending between batches (owner, 2026-12-18).** Source: the fire_solid amendment's contract choices (C1–C6, sent to the owner through the coordinating session), after the status pass on `reviews/fire_solid/fold.md` (O208); the owner: "yes, accept all six, and check the fire note first" (2026-12-18, relayed). This record is the ruling. - **The rule:** an accepted object is a Topology request applied at the end of its batch (`sim_core.md` §5.1: one record's apply, or construction), inside the tick's one window. Checks run against the tables plus the batch's earlier accepted requests. Nothing is held between batches, so no `pending` table is digested or saved. A `kindle` later in the same tick sees the object. - **Why:** `fire_solid.md` §1.4's "own window, between physics steps" was false against `simulation.py::_run` (records, then physics, in one window per tick), and the drain point was unnamed, so two readings gave different outcomes for an `imagine` then a `kindle` (Determinism FS-B2). Options not taken: draining at the physics step (objects wait up to 4 ticks, `pending` is state) or at the end of the apply phase.
