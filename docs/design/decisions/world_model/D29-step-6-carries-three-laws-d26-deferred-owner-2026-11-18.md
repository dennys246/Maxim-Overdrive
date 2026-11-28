---
version: 1
id: D29
slug: step-6-carries-three-laws-d26-deferred-owner-2026-11-18
title: Step 6 carries three laws D26 deferred (owner, 2026-11-18, after the tile spec's review).
date: '2026-11-18'
legacy:
  rows:
  - log: world_model
    position: 10
    status: amended by D30
who: owner
owner_section:
- log: world_model
  path: docs/design/world_model.md
  cell: cites §3, §8
amends:
- D26
---
**Step 6 carries three laws D26 deferred (owner, 2026-11-18, after the tile spec's review).** D26's claim that an open-air crate fire needs no Phase 2 physics was wrong (`reviews/tile_v1/physics.md` PH-B1 to PH-B3): the crate's ~1.6 GJ had no sink, a cell mean hides a glowing surface, and burn-away time doesn't converge without recession. So step 6 becomes 6a open-air heat loss on exposed faces, metered on the energy ledger; 6b the per-face surface skin (§3, §8's face table), which drives glow, crack and ignition by area; 6c sub-cell fuel recession. Zones, combustion products, phase change, CSG and the lab stay in Phase 2. This amends D26.
