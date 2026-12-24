# Step 5b PR (3a): the fold of the review round on 5bbb6b2c

Every status here is **the author's** (O25): the delta round's readers set each finding's status from the tree, and
their reports follow this file. The owner ruled four questions on 2026-12-23 (O263 R1–R4); the crater rim's ruling
of 2026-12-21 is recorded as O266. Plant proofs named below were run on the fold's tree and restored.

## The blockers

| Finding | Status | Where |
|---|---|---|
| Joiner on a cadence tick crashes the tick (Executor B1, Architecture A1, Bio-faithful B1, Determinism F2) | fixed | `needs/run.py::NeedLaw.step` reads a joiner's rows from the draft (O263 R1); `tests/test_need_run.py::test_a_body_is_charged_only_the_ticks_it_lived_of_its_first_period` (join at ticks 10, 9 and 1); before=held turns one case red |
| Member 8 has no test that can fail (Determinism F1) | fixed | `tests/test_bodies_guards.py::test_member_8_rows_carry_each_body_s_store_values_to_the_last_bit` and `::test_member_8_s_row_is_its_golden_bytes_in_a_live_run`; empty rows turn two red, rounding one |
| A 1 mm stride never ends on a diagonal (Physics B1) | fixed | `body/spec.py::MIN_STEP_MM` (2 mm, refused at load); `walk.py::footfalls` raises on a footfall that stays put; `tests/test_body_spec.py`, `tests/test_walk.py` |

## Executor

| Finding | Status | Where |
|---|---|---|
| S1 plant inputs: held or draft untested | fixed | `tests/test_need_laws.py::test_a_plant_input_is_read_as_the_tick_found_it_and_a_joiner_s_as_its_join_set_it`, held and draft differ; red both ways |
| S2 a joiner charged a whole period | fixed | O263 R1: `<need>.period.ticks` counts the ticks lived; the test above, three cases |
| S3 refusal before Topology guarded by accident | fixed | `tests/test_rest_cross_grid.py` compares every cell member before and after a refused imagine; applying before `room_for` turns four red |
| N1 the coupling's cadence gate can go | fixed | `tests/test_need_laws.py::test_a_coupling_steps_only_on_its_cadence_s_ticks`; deleting the gate turns it red |
| N2 "clears exactly the footfalls" is wider than the code | fixed, by narrowing | `walk.py::pruned`'s docstring and O266 R1 name the first and last legs as the motion step's |
| N3 the strike gate's float floor division | fixed | the gate's cell from `whole_micrometres` |
| N4 `held_rows.held_rows` has no caller | fixed | `held_rows.py` removed (O263 R2) |

## Architecture

| Finding | Status | Where |
|---|---|---|
| A2 store laws declare no reads | deferred | trigger: the first stimulus row that reads a `body_points` field; `docs/plans/checklists.md`, 5b. Not reachable today: `lanes.check_rows` checks against `fields.FIELDS` |
| A3 O261 R1 stated only in its record | fixed | `bodies.md` §8.2 carries R1, R4 and R5 (5368 words, main's 5368) |
| A4 O261 R6's writer writes nothing | fixed | O263 R2: `held_type`, `held_charged` leave the registry; `APPLIER` stays a writer for a join's and a leave's rows |
| N1 solid cells computed twice | fixed | `Judged.cells`, read by `requests` and `solid_cells` |
| N2 `NeedRegistry` mutable and shared | deferred | trigger: save v1, where the registry becomes data plus module names; checklists |
| N3 docstring and code disagree on coupling reads | fixed | `needs/registry.py`'s module docstring |
| N4 `spikes/specgen/burn.py` builds no Simulation | fixed | it passes `needs=`; `check_engine()` returns |
| N5 the `bodies.md` §5.2 cut isn't named | fixed, here | the 3a commit cut "Neither act has a wire message yet …", a restatement of tile §3.3; no rule went |

## Wire integrity

| Finding | Status | Where |
|---|---|---|
| W1 the spike's engine check crashes | fixed | as Architecture N4 |
| W2 tile §2.3 still says 50 mm samples | fixed | tile §2.3: footfalls, legs, a grid per (height, step); the 2 mm minimum is `bodies.md` §3.2's (5220 words, main's 5221) |
| W3 the need files' digest has two owners | fixed | `boundaries.md` §6.3 puts them in the `registry` digest, as the code does (10641 words, main's 10642) |
| W4 two fields nothing produces | fixed | as Architecture A4 |
| N1 checkpoint comment | fixed | members 6 to 9 and the need registry |
| N2 `validate`'s docstring | fixed; the spike's line stays | `imagination.validate` names `room_for`. `spikes/specgen/protocol.py::place_verdict` says "in an empty scene", where `room_for` has nothing to refuse |
| N3 `space_taken`'s field tells two causes apart | deferred | trigger: the first receipt for `imagine` that depends on its target; the text names the actor too; checklists |
| N4 the header's 64-law cap | deferred | PR (4), with the header's versions; checklists |

## Physics and resolution

| Finding | Status | Where |
|---|---|---|
| SF-1 the crate-lag gate past 500 s measures the burnt-fuel gap | fixed | the gate's reason and `late-in-a-burn-the-coarsest-rig-lags`: the two regimes, onset 8.2% on `kindle`, the 5% marked as `ignite`'s, a burnt-fuel fix may flip it |
| SF-2 burial near a face depends on the grid | fixed, as ruled | O263 R4: Known gap `burial-near-a-cell-face-depends-on-the-grid` with the four cases; tests stay outside the band |
| N1 first and last legs unchecked | fixed, by narrowing | as Executor N2 |
| N2 float floor division; any refusal counts | fixed; the second half rejected | the cell from micrometres. A refusal is a fix this gate accepts: the gap is a strike landing on the region, and a refused strike doesn't |
| N3 the `linear` law's round bars | fixed | derived: under 6ε a step (`tests/test_need_run.py::STEP_ERROR_G`); the cross-grid exemption the reader judged sound |
| N4 the gap's `ignite`-era claims | fixed | as SF-1 |

## Determinism and replay

| Finding | Status | Where |
|---|---|---|
| F3 a mid-period joiner drained for the whole period | fixed | as Executor S2 |
| F4 no cross-machine comparison reaches the need path | deferred | trigger: 3b registering warmth; the `v2/` golden re-recorded then; checklists |
| F5 stale member list | fixed | as Wire N1 |
| F6 one registry input tested | fixed | `test_each_need_or_coupling_parameter_alone_moves_the_registry_digest`: rate, cadence, gain, coupling cadence; dropping a coupling's params turns two red |

## Bio-faithful integration

| Finding | Status | Where |
|---|---|---|
| S1 a joiner charged plant time it didn't live | fixed | as Executor S2 |
| S2 O261 R1, R4, R5 against §8.2 | fixed | as Architecture A3 |
| S3 PR (1)'s two Bio tests landed nowhere | deferred | O263 R3: 3b, with warmth; checklists |
| N1 no need field can be perceivable | deferred | 3b, before `core_temperature` binds; checklists |
| N2 perceivable rows with no writer | fixed | as Architecture A4 |
| N3 a §5.2 sentence deleted without record | fixed, here | as Architecture N5 |

## Performance

| Finding | Status | Where |
|---|---|---|
| SF-1 legs multiply the walk-grid build | fixed | footfalls judged only on legs toward free nodes, in one batch: at 0.1 m crouched 82.5 → 35.5 ms (main 15.4), standing 33.4 → 16.4; 0.05 m crouched 185 → 99.5. `tests/test_walk_perf.py` counts points exactly; judging every node turns it red. Still above main: the legs are real work |
| SF-2 every primitive voxelized three times | fixed | as Architecture N1 |
| N3 a full-grid `Solids` per imagine with no body | fixed | `room_for` returns when no body stands |
| N4 member 8's Python float rows | deferred | 3b, before warmth's golden; checklists |
| N5 tile §2.3 says 50 mm samples | fixed | as Wire W2 |

## Trust boundary

| Finding | Status | Where |
|---|---|---|
| SF-1 an item on the far face crashes any imagine | fixed | `scene._check_items` is half-open; `tests/test_scene_v1.py` refuses an item on each far face |
| SF-2 a `linear` rate unchecked at registration | fixed | `registry._linear_rates`: missing, negative or in another unit refused; four red when it goes |
| SF-3 two gates with no row | fixed | `scripts/gate_rows_bodies.py`: `NeedRegistry` and `initial_values` |
| N-1 the `room_for` row names a file that doesn't guard it | rejected | a no-op `room_for` turns `tests/test_bodies.py::test_room_for_refuses_cells_that_bury_a_resting_item_or_block_a_body` red, both cases; the reader's plant removed the call, which `tests/test_rest_cross_grid.py` holds |
| N-2 an unreachable fallback in `_offered` | fixed | main's `body/held.py` restored (O263 R2) |
| N-3 `lint_need_names` vacuous; crashes on a bare name | fixed in part | a bare plant input reads; the lint checks something once 3b ships `data/needs/` |

## Answers to points the readers left open

- `STORE` stays in `fields.WRITERS`: the store's token is claimed under a declared name, as Topology's is.
- O261 R6 is settled by O263 R2. The option the owner chose kept `held_rows.pays`; the author restored main's
  `held.py` instead, whose inline check is the same rule, since nothing else called `pays`; the owner accepted it
  (2026-12-23).
- The 3a commit's crate-lag margin stays thin: 15.7% against 15%, red by 3.5 s.

## The delta round on a581d600

Eight readers, one per lens, in an export of a581d600 (after `prepush: PASS a581d60035c3`, every tier); reports in
`delta/`. **The readers set round 1's statuses** (O25): every finding `fixed`, or `deferred` or `rejected` with the
reason accepted, except Physics N4, which they left `open` (an `ignite` sentence still read as current). No new
BLOCKER. The rounds stop here; the folds below are **the author's**, after the round, and no reader has checked them.

| New finding | Author's status | Where |
|---|---|---|
| A joiner's read of another need's field depends on need order; §4.1's new sentence is false (Architecture S1, Bio-faithful S1, Determinism N-1, Executor S-1) | fixed | `PointsDraft.found`: the need laws read one view taken after the records and motion, before any law writes, a joiner at its join's values; `tests/test_need_run.py::test_a_joiner_reads_another_need_s_store_as_its_join_set_it_though_that_need_stepped_first`, red with the old `held` |
| `ticks` is not in the closed unit vocabulary (Architecture S2) | fixed | `fields.UNITS` gains `ticks` beside the other counts; `tests/test_need_laws.py::test_every_field_a_need_registry_assembles_has_a_unit_of_the_closed_vocabulary`, red without it |
| A joiner's effector mean is untested (Bio-faithful S2, Executor N-1) | fixed | `test_a_joiner_s_first_effector_mean_is_over_the_ticks_it_lived`, red with the mean over the full period |
| An item resting on the extent's top face crashes every later imagine (Trust TB2-1) | fixed | `stage2.room_for`: that point is in the cell above, outside the world, so no edit fills it; `tests/test_bodies.py::test_room_for_passes_an_item_resting_on_the_extent_s_top_face`, red without the guard. Whether a body may stand with its head above the extent (tile §2.3's predicate checks x and y only) is open for 3b's design, not ruled (owner, 2026-12-23; checklists) |
| Physics N4, the gap's `ignite` sentence | fixed | the gap's opening marks the 900 s values as `ignite`'s and gives `kindle`'s |
| The linear bars omit their reference's rounding; mixed units (Physics NIT 1) | fixed | one more `STEP_ERROR_G` each; the comment in grams |
| "The coarsest rig lags in the burn" (Physics NIT 2) | fixed in part | the gate's reason says the 0.7 crossing; the gap's title, its id's source, stays |
| `grid_points` counted beside the calls (Performance NIT 1) | fixed | counted inside `_walkable_points`; ten extra calls turn the perf test red |
| The perf test's 0.1 m reference costs seconds (Performance NIT 2) | fixed | the reference legs at 0.2 m only; `test_walk`'s leg test covers them |
| Dropped "(derived)" tags and "1.0% slow" (Architecture, Wire NIT) | fixed | restored; tile §3.1's held-direction line moves into §2.3's precedence (5221 words, main's 5221) |
| §8.2's sweat example and coupling arity (Bio-faithful NITs) | fixed | "delivered sweat below `sweat_rate`'s command"; "the plant inputs it writes, each one's only writer" (5368 words) |
| A stale "PR 3" for PR (1)'s Bio tests (Bio-faithful NIT) | fixed | the checklist line names 3b, O263 R3. `item_types.py`'s `held_type` names the designed row, which lands in PR (4) |
| §4.1 and `NeedLaw.step`'s comment disagree in scope (Architecture NIT) | fixed | one rule, one view |
| Member 8's "to the last bit" test compares rows before packing (Determinism N-2) | open | the golden-bytes test covers the packing; renamed after the verifier (below) |

## The verifier on a5d52f22

Three readers (Executor, Physics and resolution, Determinism and replay), as the owner agreed, in an export of
a5d52f22 after `prepush: PASS a5d52f22151b` (every tier), on the delta fold's diff only; reports in `verify/`. **The
readers set the delta folds' statuses** (O25): `PointsDraft.found` and §4.1's step 3, the `ticks` unit, the joiner's
effector mean and `room_for`'s top-face skip `fixed`, each plant-proved again by a reader; no new BLOCKER. Physics
N4 stayed `open` (the 830 s sentence still read as `kindle`'s) and Determinism N-2 `open` (a rename is no deferral
without a trigger). The folds below are **the author's**, and no reader has checked them; the rounds stop here.

| Finding | Author's status | Where |
|---|---|---|
| The gap states `ignite`'s 0.7 crossing as `kindle`'s (Physics SHOULD-FIX, Executor N-1) | fixed | the 830 s / 629.5 s crossing moves into the `ignite` sentence, before `kindle`'s values |
| A grams bar borrowed for a period and a mean (Physics NIT) | fixed | both compared with `==`: each is one product or an exact mean |
| No shipped path reaches the top-face skip (Executor N-2) | fixed | `tests/test_bodies.py::test_an_imagine_after_a_leave_at_the_extent_s_top_drops_its_item_outside_the_world_and_applies`: a body on a roof at the extent's top leaves, its torch rests at 4800 mm, an imagine applies; red (`IndexError`) without the guard |
| Member 8's test name says "hashes" (Determinism N-2) | fixed | renamed `test_member_8_rows_carry_each_body_s_store_values_to_the_last_bit`; its docstring points to the golden-bytes test for the packing |

