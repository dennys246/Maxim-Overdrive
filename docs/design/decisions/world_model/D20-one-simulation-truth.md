---
version: 1
id: D20
slug: one-simulation-truth
title: One simulation truth.
date: '2026-11-16'
legacy:
  rows:
  - log: client_rendering
    position: 8
    status: restates world_model §0; also in `decisions/world_model.md`
    ruling: Rigs are rendering tiers only; every tier receives the same 0.1 m channels
  - log: world_model
    position: 1
who: owner
owner_section:
- log: world_model
  path: docs/design/world_model.md
  cell: cites §1
also_in:
- client_rendering
---
**One simulation truth.** Every machine simulates the same world at the same resolution. The truth is 0.1 m base cells (§1). Rigs become rendering tiers only.
