---
version: 1
id: an-imagination-budget-s-primitive-cap-can-stall-a-tick
slug: an-imagination-budget-s-primitive-cap-can-stall-a-tick
title: An imagination budget's primitive cap can stall a tick for about a minute.
date: '2026-12-17'
kind: performance
gate: 'none: the action limits gate accepts max_primitives up to 4096 (scene.MAX_PRIMITIVES), a construction-time bound; no test bounds a record''s cost'
closes_at: 'step 7: its host loop sets the turn-time budget (O178 Q10, EC4; B5), and the budget''s primitive ceiling is derived from that and the measured per-primitive cost below'
---
**An imagination budget's primitive cap can stall a tick for about a minute.** Since the imagination budget became
game data (action limits v1's `imagine:` section, O178), a world's data sets `max_primitives`, and the schema
(`imagination.BUDGET`) accepts up to 4096, the scene's construction bound. Every primitive of an accepted `imagine`
costs a full-grid mask twice inside the tick's write window (`judge`'s occupancy check, then `requests`). Measured on
a 200 × 200 × 40 grid (20 m × 20 m × 4 m at 0.1 m), one record of n small concrete boxes as
stage 2 runs it (imagine budget review, round 1 Trust boundary T1): at n = 32, the shipped value, `judge` alone takes
0.27 s and `judge` and `requests` together 0.34 s; at n = 4096, 24.0 s and 58.9 s. Memory stays bounded (one mask and the union at a time), so it is a stall, not an
allocation. The shipped data's 32 is safe on that grid; a world whose data raises it (an authoring slip, or creator
data once world data comes from creators, O159–O162) can hold one tick for a minute. A per-tick total across records
is unbounded too. Mass and extent have no upper bound either (`1.0e+300` switches those rules off), but world
coordinates stay bounded, so that is no hole.
