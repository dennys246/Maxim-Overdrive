---
version: 1
id: 72
slug: zero-drift-is-not-no-writer
title: A drive at zero drift still has a writer; Maxim's body tick clamps and writes back a rising drive the world owns
date: '2026-12-14'
section: Perception and the body
amended: []
---
**A world-owned need is not made safe by `drift_rate: 0`. Maxim's body tick writes every drive-spec sensor on every
poll, and for a rising entropic drive the arithmetic clamps to [0, 1], so a value the world set above 1 is overwritten.
Ownership has to be checked at each writer, not implied by a parameter that happens to make one writer's arithmetic a
no-op.** *Evidence:* run by the bodies review (BF-S1, `docs/design/reviews/bodies/README.md`) on pymaxim 1.3.5 and Maxim
`origin/main` `20230c22`: `drift_step` at rate 0 turns 2.4 into 1.0, and through `Embodiment.tick_vital_drift` an
entity's `water_deficit_l` of 2.4 is rewritten to 1.0. Re-read at `5a041bf02`, unchanged. Maxim already has a
world-owned marker, `Embodiment.live_world_set_sensors`, which tool writes, credit and `world_set_axis` honour; the
body tick doesn't read it. Maxim's own world-owned drives (`minecraft_player.yaml`, natural units on [0, 40]) escape
only because they are homeostatic or draining, where rate 0 is the identity. Lesson 62's line that a world-owned need
is "a drive with `drift_rate: 0.0` that the world sets" holds only for those directions and for values in [0, 1].
*Consequence:* OD-C20 asks Maxim to skip world-owned sensors in the body tick, and asks `autonomic_layer.md` §3.3 for a
graded need on rising drives and a `thirst` mapping. Until then step 5b binds no rising need in natural units to a
Maxim drive, and the worker's one-writer check (`sem_stimuli.md` §4.4) is what would catch the overwrite. When binding a
world value to any Maxim sensor, list every Maxim writer of that slot first.
