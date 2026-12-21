---
version: 1
id: a-step-down-or-a-spawn-near-a-cell-face-depends-on-the-grid
slug: a-step-down-or-a-spawn-near-a-cell-face-depends-on-the-grid
title: Planning down a step, or a spawn's clearance, near a cell face depends on the grid.
date: '2026-12-19'
kind: physics
gate: 'none inside the band; tests/test_rest_cross_grid.py holds a planned walk to never stranding a body at every grid'
closes_at: 'not scheduled: O252 R1 and R2 keep both tests on cells, as O224 R1 keeps walking'
---
**A step down or a spawn near a cell face depends on the grid.** O252 R1: a plan, and each step along one, keeps to
where the disc has support no more than the 50 mm foot clearance below the feet, so a planned walk never drops a body
into a hole it can't step out of. A floor's top rounds to a cell face, so a step down within a coarse cell of 50 mm may
be walkable at one grid and not another. Measured (2026-12-19, a slab under the spawn, tops 0.01 to 0.40 m above the
floor, cell-aligned below): planning down disagreed only for steps of 0.06 to 0.10 m. A spawn's clearance is checked on
cells too: a spawn 0.11 to 0.14 m above a 0.2 m face (a 0.53 m floor top, delta 2 Physics N-2) is refused `space_taken`
at 0.2 m and builds at 0.1 and 0.05 m.
- **What planning doesn't cover:** a held `move` still walks a body off a ledge, and nothing climbs back up more than
  the foot clearance. At 0.05 m a crater's rim has slivers the plan's 50 mm samples miss, so a body following a plan
  past one stops on the rim, blocked, where the coarser grids arrive
  (`tests/test_rest_cross_grid.py::test_a_planned_walk_past_a_crater_never_strands_the_body_in_it`).
