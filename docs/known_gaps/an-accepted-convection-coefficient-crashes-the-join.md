---
version: 1
id: an-accepted-convection-coefficient-crashes-the-join
slug: an-accepted-convection-coefficient-crashes-the-join
title: An accepted tissue file's convection coefficient can crash a join's steady skin solve.
date: '2026-12-27'
kind: trust boundary
gate: tests/test_warmth.py::test_a_join_under_any_accepted_convection_coefficient_reaches_a_steady_skin
closes_at: 'tissue''s steady solve for every accepted convection coefficient (`docs/plans/checklists.md`, a step after 5b PR (3b) merges), where the join''s steady skin solve converges for every `h_c_w_m2_k` the format accepts'
---
**An accepted tissue file's convection coefficient can crash a join's steady skin solve.** The tissue format accepts any
`h_c_w_m2_k` above 0 (`reservoir.py`, `Real(0, 200]`). At a join, `tissue.steady` solves each skin node's steady
temperature by Newton's method from the convective root, T_air + q/h_c, which for a tiny h_c starts far above the
answer: 6.16e13 K at 1e-12 W/(m² K). While radiation dominates, each step removes only about a quarter of the excess, so
the solve needs more than its 64 steps at or below about 9e-9 (65 steps at 9e-9 and 9.2e-9, 66 at 6e-9, 67 at 5e-9;
9.5e-9 and 1e-8 stop at 64; delta 10 Physics P10-2, Executor N1). At 1e-12 the 64th step is 6.2e5 K; below about 1e-76,
t⁴ overflows inside the loop to NaN. Each raises `SteadySolveFailed`, whose docstring calls it "an engine or data error,
never input", and the join's tick rolls back. The steady solve runs only on that tick, never at build. Measured by the
author on the shipped files with `h_c_w_m2_k` edited alone (3b delta 8, and delta 9 Physics P9-1, Bio-faithful SF9-1,
Executor SF2, which corrected this gap's first account, an overflowing start). A tiny h_c alone seals nothing: at 1e-6
the core rises 0.75 quanta in 1,000 ticks, radiation carrying the heat, at the shipped optics; at a seated posture's it
is the room gap's (`an-accepted-room-exchange-can-heat-the-core`).

The owner ruled (2026-12-27), relayed by the coordinating session: "agreed with your recommendations on both". The root
fix is its own small step after 3b merges: a start that keeps Newton inside its step budget for every accepted h_c, with
a test at the small-h_c limit. A sketch, not the design; the evidence is delta 9 Physics' plant, which started Newton at
the lower of the convective and radiative roots and converged for every h_c tried from 1e-300 to 200, and Bio-faithful's
probe, which converged to 307.18 K at 1e-12 given 400 steps. The gate's cases span the band (9e-9, 1e-12, 1e-50,
1e-300), so a start that only fixes the overflow still reads red. A cited h_c floor also joins the viability step's
refusal list (`docs/plans/checklists.md`), in addition to the root fix, not instead of it. Until then a modder's tissue
file, or a slip in `data/world/`, can crash every join in a world; a player cannot.
