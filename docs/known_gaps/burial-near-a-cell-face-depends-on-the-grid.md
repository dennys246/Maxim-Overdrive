---
version: 1
id: burial-near-a-cell-face-depends-on-the-grid
slug: burial-near-a-cell-face-depends-on-the-grid
title: Whether an imagined solid buries an item or blocks a body near a cell face depends on the grid.
date: '2026-12-23'
kind: physics
gate: 'none: inside the band nothing holds the grids to one outcome, and the tests stay outside it (O263 R4)'
closes_at: 'unscheduled: B28, voxelizing by volume overlap, is the root fix; no step schedules it yet'
---
**Burying an item or a body near a cell face depends on the grid.** O262 refuses an `imagine` whose cells would hold
a resting item's point or block a standing body (`body.stage2.room_for`). The cells an imagined box paints are chosen
by cell centre, so within about half a coarse cell of an authored face the decision changes with the grid. O263 R4
records it as a binary outcome near a threshold: `tests/test_rest_cross_grid.py` holds every grid to one decision
only when the authored faces fall on cell faces.

Measured by the 3a review's Physics reader (SF-2) with that test's scene: a 0.4 m concrete box, the extinguisher at
(3000, 1200, 400) mm, a runner at (600, 2000, 400) mm with a 250 mm disc.

| box min corner (m) | against the item or body | 0.2 m | 0.1 m | 0.05 m |
|---|---|---|---|---|
| (3.05, 1.0, 0.4) | west face 50 mm clear of the item's point | refused | refused | applied |
| (3.02, 1.0, 0.4) | 20 mm clear of the item's point | refused | refused | refused |
| (2.65, 1.0, 0.4) | holds the item's point by 50 mm | applied | applied | refused |
| (0.87, 1.9, 0.4) | 20 mm clear of the body's disc | refused | applied | applied |

So a box that misses an item can be refused at every grid, an item the authored box holds is unprotected at 0.2 and
0.1 m, and a body's clearance is judged differently by grid. Judging exact geometry was rejected (O263 R4): a box
could then be accepted and still turn the item's cell solid on a coarse grid.
