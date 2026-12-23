---
version: 1
id: late-in-a-burn-the-coarsest-rig-lags
slug: late-in-a-burn-the-coarsest-rig-lags
title: Late in a burn the coarsest rig lags
date: unknown
kind: physics
gate: tests/test_cross_tier.py::test_the_crate_is_badly_burned_at_the_same_time_at_every_rig
closes_at: 6.1b, the torch pilot (TP6), deletes its gate, and the 6.2 design restates the crate's bar (`docs/roadmap.md`, Phase 2)
---
On `ignite`, late in a burn the coarsest rig lagged (crate integrity 0.550 at 0.2 m vs 0.370 at 0.1 m after 900 s): a
coarse cell degrades as one block. Onset agreed to within 5%, and the crate fell below 0.7 at 830 s at 0.2 m against
629.5 s at 0.1 m (31.9%, the bar 15%; 2026-11-22). On `kindle` the 900 s values are 0.4663 against 0.6296, the coarse
grid ahead, and the lag holds only at the gated 0.7 crossing (below).
- **On `kindle`** (5b PR (3a), O260 R1, 2026-12-22): the gate's fires are 60 kW pilots kindled on the crate's top face
  and the wall's face (`tests/_kindled.py`), since no v1 log carries `ignite`. The crate falls below 0.7 at 559.5 s at
  0.2 m against 483.5 s at 0.1 m (15.7%, red by 3.5 s of the bar's 72.5 s), and below 0.5 at 762.5 s against
  1676.5 s, the coarse grid first. Onset (below 0.9) is 355.0 s against 328.0 s, 8.2%.
- **Two regimes** (the 3a review's Physics reader, measured): the pilot's 0.3 m sphere holds no crate cell past about
  500 s at 0.1 m and 610 s at 0.2 m; from then its 60 kW heats air, and integrity at 0.1 m holds at 0.63 from about
  580 s to 1150 s. The gated 0.7 crossings fall just before each sphere empties; the 0.5 crossings come after, in
  `fires-don-t-consume-fuel-once-nothing-solid-is-left-under-a`'s regime, so they measure that gap, not this one, and
  no gate holds them. The margin is thin: a fire-physics change, the burnt-fuel fix included, that flips this gate
  may have moved the times by seconds without closing the lag, so a flip is a prompt to re-measure both levels, not
  a fix.
