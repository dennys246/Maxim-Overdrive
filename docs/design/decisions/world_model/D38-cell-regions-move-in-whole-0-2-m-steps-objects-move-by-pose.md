---
version: 1
id: D38
slug: cell-regions-move-in-whole-0-2-m-steps-objects-move-by-pose
title: Cell regions move in whole 0.2 m steps; objects move by pose later (owner, 2026-11-25, `reviews/kinematics/rulings.md` KR1–KR4).
date: '2026-11-25'
who: owner
owner_section:
- log: world_model
  path: docs/design/world_model.md
  cell: refines D32
---
**Cell regions move in whole 0.2 m steps; objects move by pose later (owner, 2026-11-25, `reviews/kinematics/rulings.md` KR1–KR4).** A movable cell region translates along one axis in whole steps of 0.2 m, so every move is a whole number of cells on every grid and carries every cell's state verbatim (`kinematics.md` §4). It lands as K1, after step 5b. Slice 2's door slides; its dumpster, fuel and so an object, waits for K2. When the object store is available (S1, then K2), moves of any distance by pose are taken up, and K2's review revisits the step. This answers D32's "how a body hands back to cells" for cell regions only, kinematically; D32's dynamics stay open.
