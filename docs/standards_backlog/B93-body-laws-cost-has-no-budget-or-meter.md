---
version: 1
id: B93
slug: body-laws-cost-has-no-budget-or-meter
title: The body laws' per-body cost has no budget and no regression meter (5b PR (3b), 2026-12-24)
date: '2026-12-24'
rule: Performance budgets
lands_with: 'the performance-budget step (B5), or the first slice that runs more than ten bodies, whichever is first'
status: open
---
Tissue and warmth's need law run every tick for every body, and nothing budgets or meters them. Measured by 5b PR
(3b)'s code round (Trust N1; the human, 58 skin points, shipped files, median of 200 ticks, the owner's Mac): about
20 µs a body for tissue and 85–93 µs for warmth at 10 to 100 bodies, linear in the body count, so about 11 ms of a
100 ms tick at 100 bodies. The profile shows per-body Python overhead, not arithmetic (`math.fsum`, `NeedLaw._check`'s
`np.all` on one-element arrays, `PointsDraft.writable` copies, `field_name` formatting). And O282's rule makes every
tick with a body run: 0.39–0.41 ms a tick with one idle body against 0.07 ms quiet, copying no cells.
Delta 2 of the same round added two for that profile to weigh: warmth rebuilds each body's `areas` and `share` every
tick, 4.9 µs a body (round-1 Trust N4), and tissue's skin bound costs 2.5–3.3 µs a body, +18% to +23% on tissue
(D2-N4; measured A/B in delta 2, and again in delta 3 at ten bodies).

- **Seen.** Trust and Performance, 5b PR (3b)'s code round.
- **Lands with** the performance-budget step (B5) or the first slice with more than ten bodies: a turn-time budget per
  body, a work counter for body-law steps, and a regression gate, optimised only from a profile.
