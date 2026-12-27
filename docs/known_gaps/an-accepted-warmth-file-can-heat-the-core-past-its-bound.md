---
version: 1
id: an-accepted-warmth-file-can-heat-the-core-past-its-bound
slug: an-accepted-warmth-file-can-heat-the-core-past-its-bound
title: An accepted warmth file can heat the core past its store's bound, and every tick from then on rolls back.
date: '2026-12-26'
kind: trust boundary
gate: tests/test_warmth.py::test_a_core_under_an_accepted_metabolic_range_stays_inside_its_bounds
closes_at: 'the step that limits admissible states to survivable ones (`body-rows-quanta-are-set-by-unsurvivable-states`), which refuses at registration an effector range no body survives, or bounds the plant so its stores stay inside their bounds'
---
**An accepted warmth file can heat the core past its store's bound, and every tick from then on rolls back.** The
format holds each effector's range to its wire scale and to no physiological limit, so a `metabolic_rate` floor of 1e9 W
with a wire scale of 1/1000 is accepted (3b delta 4 Trust D4-SF1, measured by the reviewer and rerun by the author).
The core passes its store's 10,000 K bound at tick 18 after the join; `need_laws`'s store check raises
`StoreBoundExceeded`, the tick rolls back, and so does every later one, so the world stops advancing. A floor of
1e11 W at a wire scale of 1/(2³¹−1) breaks the bound at the join's tick. The shipped wire scale, 1000/1, refuses a
range past 2.147e6 W (the wire's i32, rerun by the author); a range of [1e6, 2e6] W holds below the bound, radiation
keeping the skin near 1,866 K, for 30,000 ticks (the reviewer's run).

This is the hot side of the same missing limit as the skin's cold side (`sweat-evaporates-whatever-the-air-holds`,
red gate `test_a_skin_under_any_accepted_file_stays_physical_without_raising`), but the evaporative cap (O288) does
not close it: the heat is made, not evaporated. Its red gate fails outright on a skin breach, so the skin's gate can't
hold it. The data files are authored, not client input, so the exposure is a modder's file or a slip in
`data/needs/`, not a player; the cost is a stalled world, never a corrupted one, since the tick rolls back whole.
The owner ruled (2026-12-26) this gap and its strict red gate over a refusal at registration, which needs the
survivable limits its closing step defines.
