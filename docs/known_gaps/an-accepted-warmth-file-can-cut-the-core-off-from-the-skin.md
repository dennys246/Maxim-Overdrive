---
version: 1
id: an-accepted-warmth-file-can-cut-the-core-off-from-the-skin
slug: an-accepted-warmth-file-can-cut-the-core-off-from-the-skin
title: An accepted warmth or archetype file can cut the core off from the skin, or the skin from the room.
date: '2026-12-26'
kind: trust boundary
gate: tests/test_warmth.py::test_a_core_under_an_accepted_coupling_sheds_heat_to_the_skin
closes_at: 'the viability law''s design step (`docs/plans/checklists.md`, O289, O291), which refuses at registration, each against a cited value, a coupling below physiological capacity (the passive and blood conductances, the skin areas, the stand-in''s basal flow, dilation and constriction, the flow range''s ends, wherever authored) and a basal metabolism beyond human capacity'
---
**An accepted warmth or archetype file can cut the core off from the skin, or the skin from the room.** The core's only
sink is its exchange with the skin, `(blood_conductance · skin_blood_flow · share + passive_conductance · area) · (core
− skin)`, and the skin's is the room's, `area · (h_c + h_r)`. The formats accept each factor at zero or a hair above it.
Measured by the reviewers (3b delta 5 Physics D5-1; delta 6 P6-1, P6-2; delta 8 P8-1, P8-4; delta 9 Trust SF1; delta 10
Trust SF2; delta 11 Trust SF1, SF2) and rerun by the author, as the core's rise over 1,000 ticks from the join in
quanta (0.01 K):
- **The cut** (`passive_conductance`, `basal_blood_flow` and `dilation` 0, so the flow stays at its floor, 0): nothing
  leaves the core, 6.44 quanta. Once the stand-in rests at the basal 80 W the core warms at 4.404e-4 K/s, past its
  store's 10,000 K bound about 255 days after the join. At 1e-7 W/(m² K), every other zero a hair above it, the same
  to 1e-10 K. At `metabolic_rate` [2e6, 2.147e6] W the cut core breaks the bound at tick 8,802, where the shipped
  coupling holds below it (5,468 K at 12,000 ticks).
- **The blood term alone** (`blood_conductance` 1e-300): 1.695 quanta.
- **The stand-in alone** (`basal_blood_flow` 1e-300, with or without `dilation`): 1.696 quanta. `dilation`
  alone moves nothing (0.000): the core starts below its set point, so no case at this bar can demand its refusal;
  the viability step's margin file holds it.
- **The flow range's ceiling alone** (`skin_blood_flow` [0, 1e-300]): 1.695. **The stand-in's `constriction`
  alone** (1e3 /K): 1.694 (O291).
- **The skin areas** (every point at 1e-4 m², shipped 0.01505 to 0.06524): 2.573 quanta. It acts mostly through the
  room (2.211 quanta, the core's coupling shipped); no seal: counting evaporation, 688 of the 8,729 J made leaves the
  body, nor is 5e-5 or 3e-4 one (delta 9 Physics P9-3, Trust SF2, Executor SF1).
- **The archetype's `basal_metabolic_w`** at 1,000 W, the format's maximum (a metabolic floor): 43.607 quanta.
- The room side is its own gap, `an-accepted-room-exchange-can-heat-the-core`.

The break raises `StoreBoundExceeded` and rolls the tick back, as
`an-accepted-warmth-file-can-heat-the-core-past-its-bound` says for its route; that gap's fix, refusing effector ranges
beyond cited capacity, may pass the shipped ranges and leaves this route open. One gap and strict red gate over every
factor (owner, 2026-12-26, 2026-12-27).
