---
version: 1
id: walking-near-a-body-s-width-depends-on-the-grid
slug: walking-near-a-body-s-width-depends-on-the-grid
title: Walking through a gap within 0.2 m of a body's width depends on the grid.
date: '2026-12-19'
kind: physics
gate: 'none: inside the band nothing holds the grids to one outcome; outside it tests/test_walk_cross_grid.py does'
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
