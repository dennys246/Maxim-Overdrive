---
version: 1
id: O226
slug: destroyed-mass-goes-to-a-world-level-ledger-before-6-0b
title: "Destroyed mass goes to a world-level ledger, built in its own step before 6.0b (owner, 2026-12-19)."
date: '2026-12-19'
who: owner
owner_section:
- log: world_model
  path: docs/design/world_model.md
  cell: cites §2
---
**Destroyed mass goes to a world-level ledger, built in its own step before 6.0b (owner, 2026-12-19).** Source: the
known gap `destroyed-solid-mass-leaves-the-books` (`phase1/destroy-mass`): `MaterialGrid.destroy` books destroyed solid
mass nowhere, against §2's "mass is never silently deleted" (D22's foundation), because D26 moved the zones its fines
species lives in to Phase 2 and no Phase 1 destination was chosen. The coordinating session recommended a small step of
its own before 6.0b; the owner: "Agreed overall with your recommendations" (2026-12-19, relayed by the coordinating
session). This record is the ruling. - **The step:** the mass ledger step, `phase1/mass-ledger`, before 6.0b (whose
plan changes `grid.py`, `topology.py` and `damage/`). Destroyed mass becomes a counted world-level total, written by a
declared writer inside the step's window (`sim_core.md` §5.1), saved and in the tick digest; Phase 2's zones later split
it by place. - **Its gates:** the strict red gates of `destroyed-solid-mass-leaves-the-books` and
`destroying-a-cell-removes-its-heat` name this step and flip in it. - *(author's reading:)* what the total is made of is
not settled by this ruling. Physics B4 of `reviews/world_model/physics.md` (open, O203) refuses §2's fines-in-the-gas
reading and proposes an inert debris pool carrying mass, enthalpy and a fragment size in metres; that one pool would
also close the heat gap. The step's brief settles it, and §2's sentence is edited there, not here.
