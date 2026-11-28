---
version: 1
id: D34
slug: sub-cell-solids-get-a-contract-owner-2026-11-22
title: Sub-cell solids get a contract (owner, 2026-11-22).
date: '2026-11-22'
legacy:
  rows:
  - log: world_model
    position: 15
who: owner
owner_section:
- log: world_model
  path: docs/design/world_model.md
  cell: cites §1.1
---
**Sub-cell solids get a contract (owner, 2026-11-22).** Thin parts that aren't fuel, such as a steel sheet, a glass pane or a load-bearing wooden leg, have no representation. §1.1 allows sub-cell geometry only as fuel objects, never structure, and `place` voxelizes by cell centre. So an object made of thin parts is refused as `too_small` depending only on where it lands, even at the truth grid. Measured 2026-11-22 at the scene offset (0.503, 0.503, 0.003) m: a wooden footstool with 4 cm parts and a glass aquarium on a steel stand are refused at 0.1 m, and a steel locker of 1 cm sheets at 0.05 m. A design for sub-cell solids is written and reviewed before code, in the Structure and motion research line, joined with D31's open contract for thin structural members. Until it lands, the spec generator spike scores `too_small` as a world outcome, never a generator failure (plan §5), and no stage-2 reward is built.
