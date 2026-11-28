---
version: 1
id: region-breached-picks-its-axis-from-cell-extents-so-the-axis
slug: region-breached-picks-its-axis-from-cell-extents-so-the-axis
title: '`region_breached` picks its axis from cell extents, so the axis can change with the spacing.'
date: unknown
legacy:
  position: 15
  group: '**Known gaps (tracked, not gated yet):**'
kind: physics
gate: tests/test_damage.py::test_a_hole_through_the_thinnest_authored_axis_is_a_breach_at_every_rig
closes_at: step 8a (`phase1/fuel-surface`)
---
**`region_breached` picks its axis from cell extents, so the axis can change with the spacing.** It tests for a hole
along `argmin` of the region's index extents, with ties going to x. A 0.6 × 0.6 × 0.55 m box at (0.5, 0.5, 0) has
extents [2, 2, 2] at 0.2 m, so x, and [5, 5, 4] at 0.1 m, so z. For furniture whose thinnest axis is z, "breached"
means a burned path from the legs' slice to the top's. The fix is `world_model.md` §1's breach by remaining
thickness in metres, at step 8a (`phase1/fuel-surface`). Red gate:
`tests/test_damage.py::test_a_hole_through_the_thinnest_authored_axis_is_a_breach_at_every_rig`.
