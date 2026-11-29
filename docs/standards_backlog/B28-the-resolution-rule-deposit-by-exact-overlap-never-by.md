---
version: 1
id: B28
slug: the-resolution-rule-deposit-by-exact-overlap-never-by
title: 'The resolution rule: deposit by exact overlap, never by whether the cell centre is inside'
date: unknown
rule: 'The resolution rule: deposit by exact overlap, never by whether the cell centre is inside'
lands_with: plan step 4 (verify) or 5a, whichever first touches voxelization
status: open
---
Authored and imagined shapes are voxelized by cell-centre inclusion (`scene.py::Box.mask`, `Cylinder.mask`), so a shape whose boundary passes exactly through a cell centre is a knife edge: one ulp decides the cell. Evidence (step 3b delta rounds 2 and 3): a cylinder of radius √0.08 m at (1.5, 1.5) on the 0.2 m grid is 20 cells with libm `pow` (`radius_m**2`, macOS) and 24 with `r*r`, and fa27d5f's own code gives 24 where `pow` rounds exactly. Voxelize by volume overlap (a material fraction per cell), so no binary decision sits at a centre; `tests/test_determinism.py::test_a_cylinder_mask_squares_its_radius_as_fa27d5f_did` flips when it lands.
