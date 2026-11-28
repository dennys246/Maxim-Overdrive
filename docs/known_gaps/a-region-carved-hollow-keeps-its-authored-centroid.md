---
version: 1
id: a-region-carved-hollow-keeps-its-authored-centroid
slug: a-region-carved-hollow-keeps-its-authored-centroid
title: A region carved hollow keeps its authored centroid.
date: unknown
kind: physics
gate: tests/test_act_validation.py::test_a_fire_on_a_region_carved_hollow_heats_the_region_not_air
closes_at: 6.1b, the torch pilot (TP6), deletes its gate (`docs/design/torch_pilot.md` §9.4, `docs/roadmap.md`)
---
**A region carved hollow keeps its authored centroid.** Air may carve into a named solid (a doorway), but the
solid's footprint and centroid stay those of the authored box. With a doorway through a wall's middle, the
centroid is in air: `ignite` puts the fire in the doorway, where it heats only air, and an aimless strike lands
there too. Refusing such a fire by its cells was tried and withdrawn: off the coarse grid that decision
depends on the rig (a 0.33 m fire was accepted at laptop and rig, refused at max). Per-cell ownership
with authored geometry (design v2) removes it.
