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
**An accepted tissue file's convection coefficient can crash a join's steady skin solve.** The tissue format accepts
any `h_c_w_m2_k` above 0 (`reservoir.py`, `Real(0, 200]`). At a join, `tissue.steady` solves each skin node's
steady temperature by Newton's method from the convective root, T_air + q/h_c. For a tiny h_c that start overflows:
at 1e-12 W/(m² K) the solve ends in skins of 6.2e5 K, at 1e-300 in NaN, and after 64 steps it raises
`SteadySolveFailed`, whose docstring calls it "an engine or data error, never input". The join's tick rolls back.
At 1e-6 the join runs. Measured by the author while answering the coordinating session's question on the skin's
exchange with the room (3b delta 8, P8-4's follow-up): the shipped warmth file and archetype, `h_c_w_m2_k` edited
alone. The same run found that convection and radiation are added, so a tiny h_c alone seals nothing (at 1e-6 the
core rises 0.75 quanta in 1,000 ticks, the radiation carrying the heat), and that h_c and emissivity both near zero
are refused at registration on `exchanges`.

The owner ruled (2026-12-27), relayed by the coordinating session: "agreed with your recommendations on both". The
root fix is its own small step after 3b merges: the solve converges for every accepted h_c, for example by starting
Newton from the radiative root when q/h_c overflows; the gate flips there. A cited h_c floor also joins the viability
step's capacity list (`docs/plans/checklists.md`, its refusal item), in addition to the root fix, not instead of it.
Until then a modder's tissue file, or a slip in `data/world/`, can crash every join in a world; a player cannot.
