---
version: 1
id: late-in-a-burn-the-coarsest-rig-lags
slug: late-in-a-burn-the-coarsest-rig-lags
title: Late in a burn the coarsest rig lags
date: unknown
legacy:
  position: 2
  group: '**Known gaps (tracked, not gated yet):**'
kind: physics
gate: tests/test_cross_tier.py::test_the_crate_is_badly_burned_at_the_same_time_at_every_rig
closes_at: 6.1b, the torch pilot (TP6), deletes its gate, and the 6.2 design restates the crate's bar (`docs/roadmap.md`, Phase 2)
---
Late in a burn the coarsest rig lags (crate integrity 0.550 at 0.2 m vs 0.370 at 0.1 m after 900 s): a coarse cell
degrades as one block. Onset agrees to within 5%. It falls below 0.7 at 830 s at 0.2 m against 629.5 s at 0.1 m
(31.9%, the bar 15%; 2026-11-22). Red gate:
`tests/test_cross_tier.py::test_the_crate_is_badly_burned_at_the_same_time_at_every_rig`.
