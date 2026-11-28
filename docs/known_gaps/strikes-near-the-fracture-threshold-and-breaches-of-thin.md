---
version: 1
id: strikes-near-the-fracture-threshold-and-breaches-of-thin
slug: strikes-near-the-fracture-threshold-and-breaches-of-thin
title: Strikes near the fracture threshold, and breaches of thin walls, flip across rigs.
date: unknown
legacy:
  position: 9
  group: '**Known gaps (tracked, not gated yet):**'
kind: physics
gate: tests/test_act_validation.py::test_a_strike_breaches_a_thin_wall_the_same_at_every_rig
closes_at: 'unscheduled: how the verification rule treats outcomes at a class boundary is an open decision'
---
**Strikes near the fracture threshold, and breaches of thin walls, flip across rigs.** Below the threshold nothing
is destroyed at any rig, a guarantee of exact cell-average deposition. Craters with a closed-form radius of at least
0.33 m (about 1.7 coarse cells; 4× the threshold and above at the 0.2 m minimum width on concrete) match the closed
form within 25% at every rig. Between the two they don't: destroyed volume at laptop / rig / max is 0 / 0 / 0.001 m³ at 1.05× the
threshold (about 2.5 MJ), 0.008 / 0.032 / 0.026 m³ at 1.5×, and 0.152 / 0.088 / 0.114 m³ at 3× (closed form
0.109 m³). The crater radius goes to zero continuously at the threshold, so no minimum width removes the band.
What an NPC acts on flips too: a 0.4 m concrete wall whose faces sit off the 0.2 m grid, struck at 1.5× the
threshold, is breached at rig and max but not laptop (a strict red gate,
`tests/test_act_validation.py::test_a_strike_breaches_a_thin_wall_the_same_at_every_rig`). How the resolution
rule should treat outcomes at a class boundary is an open decision.
