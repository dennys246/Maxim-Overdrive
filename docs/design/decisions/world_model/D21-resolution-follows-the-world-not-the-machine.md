---
version: 1
id: D21
slug: resolution-follows-the-world-not-the-machine
title: Resolution follows the world, not the machine.
date: '2026-11-16'
legacy:
  rows:
  - log: world_model
    position: 2
who: owner
owner_section:
- log: world_model
  path: docs/design/world_model.md
  cell: cites §1.2
---
**Resolution follows the world, not the machine.** Refinement, if added, is decided from world state, the same on every machine. A machine's time budget may coarsen or sleep only regions where the outcome is provably unchanged; otherwise the world dilates and says so (§1.2).
