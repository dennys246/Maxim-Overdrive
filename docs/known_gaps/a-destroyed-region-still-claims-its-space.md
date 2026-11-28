---
version: 1
id: a-destroyed-region-still-claims-its-space
slug: a-destroyed-region-still-claims-its-space
title: A destroyed region still claims its space
date: unknown
legacy:
  position: 10
  group: '**Known gaps (tracked, not gated yet):**'
kind: physics
gate: unknown
closes_at: 'unscheduled: per-cell ownership (design v2''s region id array) removes it, decided by the flames design; no step is named'
---
**A destroyed region still claims its space,** for strikes and for imagined objects alike (`spec.place` refuses
a new object inside a burnt-out crate's old box). A crate burned to nothing still owns its authored box: a strike there
is "on the crate", and `ignite` puts the fire into air. "Gone" only means a later paint took every cell. Ownership per cell (the region id array planned
for design v2) removes it. Decided by the flames design (after R0–R1); `docs/design/world_model.md` §5
disagrees.
