---
version: 1
id: a-region-carved-hollow-keeps-its-authored-centroid
slug: a-region-carved-hollow-keeps-its-authored-centroid
title: A region carved hollow keeps its authored centroid.
date: unknown
legacy:
  position: 12
  group: '**Known gaps (tracked, not gated yet):**'
kind: physics
gate: tests/test_act_validation.py::test_a_fire_on_a_region_carved_hollow_heats_the_region_not_air
closes_at: 'unscheduled: per-cell ownership (design v2''s region id array) removes it, decided by the flames design; no step is named'
---
**A region carved hollow keeps its authored centroid.** Air may carve into a named solid (a doorway), but the
solid's footprint and centroid stay those of the authored box. With a doorway through a wall's middle, the
centroid is in air: `ignite` puts the fire in the doorway, where it heats only air, and an aimless strike lands
there too. Refusing such a fire by its cells was tried and withdrawn: off the coarse grid that decision
depends on the rig (a 0.33 m fire was accepted at laptop and rig, refused at max). Held by a strict red gate,
`tests/test_act_validation.py::test_a_fire_on_a_region_carved_hollow_heats_the_region_not_air`. Per-cell ownership
with authored geometry (design v2) removes it.
