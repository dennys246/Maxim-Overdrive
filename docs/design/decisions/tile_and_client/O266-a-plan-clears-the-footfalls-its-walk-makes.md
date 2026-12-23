---
version: 1
id: O266
slug: a-plan-clears-the-footfalls-its-walk-makes
title: 'A planned walk past a crater arrives at 0.05 m as at the coarser grids: a plan clears the footfalls its walk makes (owner, 2026-12-21).'
date: '2026-12-21'
who: owner
owner_section:
- log: tile_and_client
  path: docs/design/tile_and_client.md
  cell: §2.3
---
**A planned walk past a crater arrives at 0.05 m as at the coarser grids: a plan clears the footfalls its walk makes
(owner, 2026-12-21).** Source: the owner, in step 5b PR (3)'s kickoff: fix the walking, never the test, and flip the
strict red gate `tests/test_rest_cross_grid.py::test_a_planned_walk_past_a_crater_arrives_at_0_05_m_as_at_the_coarser_grids`.
At 0.05 m the body ended at (1678, 2495, 400) mm instead of (2600, 2000, 400) mm: a crater's rim had a 32 mm stretch
without support that pruning's 50 mm samples straddled and a 140 mm footfall landed on. The mechanism is the author's,
built in 5b PR (3a):
- **R1.** A plan tests the positions the motion step will stand the body on: each footfall from one point to the
  next at the posture's step, the last landing on the target. Pruning keeps a segment only if every footfall on it is
  walkable, and the walk grid opens a leg only if every footfall on it is, so the grid is keyed by step as well as
  height. Sampling every 50 mm is gone. The first leg, from the body's own position, and the last, into a target off a
  node, are checked only by the motion step, which replans (the 3a review's Physics N1).
- **R2.** A posture's step is at least 2 mm (`bodies.md` §3.2): below that a diagonal step rounds to zero and a
  footfall never moves; a footfall that stays put is an engine error that raises.
