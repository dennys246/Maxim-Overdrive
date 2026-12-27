---
version: 1
id: an-accepted-warmth-file-can-cut-the-core-off-from-the-skin
slug: an-accepted-warmth-file-can-cut-the-core-off-from-the-skin
title: An accepted warmth file can cut the core off from the skin, so its heat has no way out.
date: '2026-12-26'
kind: trust boundary
gate: tests/test_warmth.py::test_a_core_under_an_accepted_coupling_sheds_heat_to_the_skin
closes_at: 'the viability law''s design step (`docs/plans/checklists.md`, O289), which refuses at registration a coupling that leaves the core no path to the skin at every flow the ranges allow'
---
**An accepted warmth file can cut the core off from the skin, so its heat has no way out.** The core's only sink is
its exchange with the skin, `(blood_conductance · skin_blood_flow + passive_conductance · area) · (core − skin)`.
The format accepts `passive_conductance` 0 and a stand-in whose `basal_blood_flow` and `dilation` are 0, so the
commanded flow stays at the range's floor, 0, and nothing leaves the core. Measured by the reviewer (3b delta 5
Physics D5-1) and rerun by the author:
- **At the shipped ranges:** the core warms at 6.44e-4 K/s (about 117 W into 181,652 J/K) and, at that rate, passes
  its store's 10,000 K bound about 174 days after the join. Long before that it is a body no one survives, which
  agents keep sensing and learning from.
- **At the shipped wire scale's top floor,** `metabolic_rate` [2e6, 2.147e6] W, the cut core breaks the bound at
  tick 8,802; the same range with the shipped coupling holds below it (5,468 K at 12,000 ticks, toward about
  3,620 K at [1e6, 2e6] W), so the cut is what breaks it.

The break raises `StoreBoundExceeded` and rolls the tick back, as `an-accepted-warmth-file-can-heat-the-core-past-its-bound`
says for its route. That gap's fix, refusing an effector range whose command no body survives, does not close this
one: the shipped ranges are survivable and the coupling is what fails. The owner ruled (2026-12-26) a gap and a strict
red gate for this family of routes.
