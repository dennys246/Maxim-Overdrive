---
version: 1
id: an-aimless-strike-on-a-region-carved-hollow-lands-in-its-air
slug: an-aimless-strike-on-a-region-carved-hollow-lands-in-its-air
title: An aimless strike on a region carved hollow lands in its air.
date: '2026-12-22'
kind: physics
gate: tests/test_act_validation.py::test_an_aimless_strike_on_a_region_carved_hollow_lands_on_the_region
closes_at: per-cell ownership with authored geometry (design v2), unscheduled
---
**An aimless strike on a region carved hollow lands in its air.** A strike record with no `point_m`, which vocabulary
v1 carries as v0 did, aims at the region's authored centroid (`applier.py`, `_strike`). Air may carve into a named
solid, but its footprint and centroid stay the authored box's, so on a wall with a doorway through its middle the
strike lands in the doorway. Measured (2026-12-22, a 0.6 m concrete wall 3 m long with a 1 m doorway): the load lands
at (1.3, 1.5, 1.0) m, in air, at every grid. Split out of `a-region-carved-hollow-keeps-its-authored-centroid` (5b PR
(3a)), whose `ignite` half 6.1b deletes; this half stays open after 6.1b. Per-cell ownership with authored geometry
(design v2) is the fix, as for the fire.
