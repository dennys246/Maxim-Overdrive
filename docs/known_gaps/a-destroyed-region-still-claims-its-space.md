---
version: 1
id: a-destroyed-region-still-claims-its-space
slug: a-destroyed-region-still-claims-its-space
title: A destroyed region still claims its space
date: unknown
kind: physics
gate: 'none: no strict red gate in tests/ names this gap (counted at R3, 2026-11-28)'
closes_at: 'Phase 6''s CSG footprints (roadmap, moved there by D26; world_model.md §5): step 6a built the region id array, which alone does not close it'
---
**A destroyed region still claims its space,** for strikes and for imagined objects alike (`spec.place` refuses
a new object inside a burnt-out crate's old box). A crate burned to nothing still owns its authored box: a strike there
is "on the crate", and `ignite` puts the fire into air. "Gone" only means a later paint took every cell.
Step 6a built ownership per cell (`region_id`, `sim_core.md` §7), and it does not close this gap: destroyed cells stay
owned, because a region's integrity and breach are read over them, and reach and `imagine`'s space are still judged
from the authored bounding box. `docs/design/world_model.md` §5 owns the fix, each region's authored shape as an exact
CSG in metres, which D26 moved to Phase 6 with the CSG footprints.
