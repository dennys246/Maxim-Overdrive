---
version: 1
id: fuel-objects-lie-along-x-y-or-z-only
slug: fuel-objects-lie-along-x-y-or-z-only
title: Fuel objects lie along x, y or z only
date: '2026-12-24'
kind: physics
gate: tests/test_scene_fuel.py::test_a_leaning_stick_enters_the_scene
closes_at: 'the first content that needs a tilted fuel object, or `subcell_solids.md`''s `pose` leaving identity (D32), whichever is first (O267)'
---
**Fuel objects lie along x, y or z only** (O267). A rod's axis is ±x, ±y or ±z and a slab's edges lie along the axes;
anything else is refused `bad_axis`, so no stick leans on a wall and no plank lies tilted. The reason is the overlap
rule: `fire_solid.md` §1.3 judges overlap exactly in integer µm with a 1 mm tolerance, and only axis-aligned pairs have
an exact form (a box's intervals, a disc's distance to a rectangle, parallel or crossed cylinders). A general test (a
separating-axis test for slab pairs, a GJK/EPA-style depth with a rod) was estimated at 400 to 600 more lines and a
stated numerical error for the 1 mm rule. The scene format keeps its axis vectors, so lifting the rule needs no format
break.
