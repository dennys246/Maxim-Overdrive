---
version: 1
id: D35
slug: sub-cell-solids-three-answers-before-the-design-owner-2026
title: 'Sub-cell solids: three answers before the design (owner, 2026-11-22).'
date: '2026-11-22'
legacy:
  rows:
  - log: world_model
    position: 16
who: owner
owner_section:
- log: world_model
  path: docs/design/world_model.md
  cell: refines D34
---
**Sub-cell solids: three answers before the design (owner, 2026-11-22).** Answering the survey's questions (`../research/subcell_solids/survey.md` §5): (1) a part is a sub-cell object when its thinnest dimension is under a metric threshold set in data, proposed 0.4 m, two cells of the 0.2 m coarsest verification grid. It is never this run's spacing, so a spec gets one representation on every rig; most furniture, panes, doors and pipes become objects. (2) Objects keep analytic primitives in metres, the spec's boxes and cylinders, with a lumped or 1-D thermal model chosen by Biot number; per-object local voxels are a possible later kind, for fracture. (3) One store with fuel objects, with a `role` (fuel, structure, inert), so a leg that burns and a leg that carries load are one object. The design revises `fire_solid.md` (§1.3, §2, §3.1) and is reviewed before code.
