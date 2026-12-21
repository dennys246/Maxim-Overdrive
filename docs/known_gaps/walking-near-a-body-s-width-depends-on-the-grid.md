---
version: 1
id: walking-near-a-body-s-width-depends-on-the-grid
slug: walking-near-a-body-s-width-depends-on-the-grid
title: Walking through a gap within 0.2 m of a body's width depends on the grid.
date: '2026-12-19'
kind: physics
gate: 'none: inside the bands nothing holds the grids to one outcome; outside them tests/test_walk_cross_grid.py and tests/test_rest_cross_grid.py do'
closes_at: 'not scheduled: O224 R1 keeps blocking on cells; a blocked test on authored geometry would close it and needs its own rule for destroyed cells'
---
**Walking through a gap within 0.2 m of a body's width depends on the grid.** Tile §2.3's blocked predicate tests
the body's cylinder against solid truth cells. An authored edge between cell faces is rounded to a face, so each edge
of a gap moves by up to half a cell, and a gap's width by up to one: 0.2 m at the coarsest verification grid. O224 R1
keeps the cell test, where destruction lives, and bounds the disagreement instead.
- **The band:** grids may disagree for a gap within 0.2 m of the body's 0.5 m width (0.3 to 0.7 m). Outside it every
  grid agrees, which the gate holds at three offsets within a cell for 0.26, 0.3, 0.7 and 0.8 m gaps.
- **Measured** (2026-12-19, widths 0.26 to 0.80 m, five offsets each, at 0.2, 0.1 and 0.05 m): grids disagreed only
  from 0.46 to 0.56 m. A 0.56 m gap is shut at 0.2 m and open at 0.1 and 0.05 m at one offset (Physics F1), and a
  0.46 m gap, narrower than the body, is open at 0.1 m at three offsets.
- **Holes, by the same rounding** (O237 R1): a body stands on the highest support under its disc, so it drops into a
  hole only when the hole is wider than the disc. Grids may disagree for a hole within 0.2 m of the body's width,
  plus the 140 mm stride a walking body can overshoot; `tests/test_rest_cross_grid.py` holds them to one outcome at
  0.26, 0.3, 0.84 and 0.94 m. Measured (2026-12-19, holes 0.26 to 0.84 m, five offsets each, three grids): they
  disagreed only from 0.44 to 0.58 m.
- **Derived for the human's radius only** (delta Physics N3): the derivation leaves out the walk grid's 0.1 m node
  spacing, and a probe found a 0.75 m gap grid-dependent for a 275 mm radius. Each archetype's band is re-derived and
  measured at its radius.
- **Steps and spawns:** `a-step-down-or-a-spawn-near-a-cell-face-depends-on-the-grid`.
