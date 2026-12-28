---
version: 1
id: an-accepted-warmth-file-can-heat-the-core-past-its-bound
slug: an-accepted-warmth-file-can-heat-the-core-past-its-bound
title: An accepted warmth file's effector range can heat the core past its store's bound, or to a state no body survives.
date: '2026-12-26'
kind: trust boundary
gate: tests/test_warmth.py::test_a_core_under_an_accepted_metabolic_range_stays_inside_its_bounds
closes_at: 'the viability law''s design step (`docs/plans/checklists.md`, O289), which refuses at registration an effector range beyond cited physiological capacity'
---
**An accepted warmth file's effector range can heat the core past its store's bound, or to a state no body
survives.** The format holds each effector's range to its wire scale and to no physiological limit. Measured by the
reviewers (3b delta 4 Trust D4-SF1; delta 5 Trust D5-SF1, BF5-1) and rerun by the author:
- **A floor:** `metabolic_rate` [1e9, 2e9] W at a wire scale of 1/1000 passes the core's 10,000 K bound at tick 18
  (10,189.7 K); [1e11, 1e12] W at 1/(2³¹−1) breaks it at the join's tick.
- **A commanded ceiling:** [0, 1e12] W at 1/(2³¹−1), with `shivering` 1e12 W/K² at the shipped set point,
  breaks it at tick 2 (550,809.9 K, as with a set point of 400 K). The shipped 400 W ceiling clips the same
  stand-in: 200 ticks at 309.78 K.
- **No raise, no survivor:** the shipped scale, 1000/1, refuses a range past 2.147e6 W (the wire's i32), but
  [1e6, 2e6] W never raises: the core climbs past 1,600 K by tick 3,000 toward about 3,620 K, the skin near 1,866 K,
  and agents keep sensing and learning from a body no one survives.

When the bound breaks, `need_laws`'s store check raises `StoreBoundExceeded` and the tick rolls back whole, leaving no
state behind (Trust measured the checkpoint identical across retries). Under the host's `Recorder` the log closes, so
a recorded session stalls; a bare `Simulation` whose join tick broke advances without the body (Trust D5-N2). A
need's file loads only from the game's data directory, so the exposure is a modder's file or a slip in `data/needs/`,
not a player.

The evaporative cap (O288) closes none of it: the heat is made, not evaporated. Two other routes reach the same bound: a
cut coupling, its own gap (`an-accepted-warmth-file-can-cut-the-core-off-from-the-skin`), and a store's narrowed bounds,
which `Warmth.check` refuses (O289). The owner ruled (2026-12-26) a gap and a strict red gate over a refusal at
registration, which needs cited capacities; O289 gives them the viability law's step. A body the shipped ranges push
past survivable limits is that law's outcome, never a refusal (owner, 2026-12-27).