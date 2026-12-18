---
version: 1
id: place-accepts-an-object-that-loses-most-of-its-geometry-or
slug: place-accepts-an-object-that-loses-most-of-its-geometry-or
title: '`imagination.judge` accepts an object that loses most of its geometry, or lies partly outside the world.'
date: unknown
kind: trust boundary
gate: tests/test_imagination.py::test_an_object_partly_outside_the_world_is_refused
closes_at: 6.0b for the bounds refusal (an object partly outside the world is refused, `docs/design/fire_solid.md` §1.3, as `outside_extent`, §5.3); S1 for the lost geometry (`docs/design/subcell_solids.md` §13)
---
**`imagination.judge` accepts an object that loses most of its geometry, or lies partly outside the world.** A wooden
table, with a 1.2 × 0.8 × 0.04 m top and four 0.05 m legs (0.0455 m³), placed at (0.5, 0.5, 0) in an empty scene,
voxelizes to 0.032 m³ at 0.2 m and 0.007 m³ at 0.1 m: its top vanishes at both spacings (spec generator spike review,
2026-11-22). `judge`, an `imagine` record's stage 2 and the judgement `imagination.validate` makes, refuses only an
object that covers no cell centre (`too_small`). It never checks the placed bounds against the grid, so a part below z =
0 is clipped silently: the gate's crate 0.3 m below the floor is accepted. At 6.0b an object partly outside the world
is refused (`docs/design/fire_solid.md` §1.3, as `outside_extent`, §5.3); the lost geometry waits on sub-cell solids'
S1 (`docs/design/subcell_solids.md` §13).
