---
version: 1
id: place-accepts-an-object-that-loses-most-of-its-geometry-or
slug: place-accepts-an-object-that-loses-most-of-its-geometry-or
title: '`place` accepts an object that loses most of its geometry, or lies partly outside the world.'
date: unknown
legacy:
  position: 14
  group: '**Known gaps (tracked, not gated yet):**'
kind: trust boundary
gate: tests/test_imagination.py::test_an_object_partly_outside_the_world_is_refused
closes_at: step 5a, for the bounds refusal; the lost geometry waits on spec v1's sub-cell geometry, which has no step
---
**`place` accepts an object that loses most of its geometry, or lies partly outside the world.** A wooden table,
with a 1.2 × 0.8 × 0.04 m top and four 0.05 m legs (0.0455 m³), placed at (0.5, 0.5, 0) in an empty scene,
voxelizes to 0.032 m³ at 0.2 m and 0.007 m³ at 0.1 m: its top vanishes at both spacings. `place` refuses only an
object that covers no cell centre, and it never checks the placed bounds against the grid, so a part below z = 0
is clipped silently (spec generator spike review, 2026-11-22). The bounds refusal lands at step 5a, where `place`
becomes the `imagine` intent's stage 2; red gate:
`tests/test_imagination.py::test_an_object_partly_outside_the_world_is_refused`. Lost geometry waits on spec v1's
sub-cell geometry (`docs/design/fire_model.md`).
