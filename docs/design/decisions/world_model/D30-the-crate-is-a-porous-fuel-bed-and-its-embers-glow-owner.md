---
version: 1
id: D30
slug: the-crate-is-a-porous-fuel-bed-and-its-embers-glow-owner
title: The crate is a porous fuel bed, and its embers glow (owner, 2026-11-18, after the delta review).
date: '2026-11-18'
legacy:
  rows:
  - log: world_model
    position: 11
who: owner
owner_section: []
amends:
- D29
---
**The crate is a porous fuel bed, and its embers glow (owner, 2026-11-18, after the delta review).** A lone solid 0.6 m block goes out in open air: its faces lose ~63 kW at 600 °C against a ~58 kW mean release, and glow needs char oxidation (`reviews/tile_v1/delta_physics.md` DPH-B1, DPH-B2). A real crate is slats around air. So step 6 models it as fire engineers model fuel beds: each cell holds a fuel volume fraction and a surface area per volume, its burn driven by heat reaching that surface; and char oxidation makes the embers glow. Step 6 becomes 6a open-air loss, 6b the surface skin, 6c the porous fuel bed, 6d char oxidation. Sub-cell recession of solid fuel moves to Phase 2. This amends D29.
