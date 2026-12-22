# Executor delta review: step 5b PR (2), the fold

## What I read and ran

- Read: `fold.diff` (every `src/` hunk, and the test hunks in `test_bodies.py`, `test_bodies_guards.py`,
  `test_walk.py`, `test_walk_perf.py`, `test_walk_cross_grid.py`, `test_intent_log.py`, `test_ownership.py`,
  `test_fields.py`, `test_determinism.py`, `test_extremes.py`, `test_act_validation.py`), `fold.md`, O224, my
  first-round report, and checklists.md step 5b's new paragraph.
- Copies: `executor-copy` for plants and `executor-copy2` for probes, both in `<scratchpad>/review-pr2-delta`. In both,
  `simcore` imports from the copy. Every plant was restored by script, and `diff -rq src` against `tree/` is clean.
- Baseline: 18 modules (bodies, bodies_guards, walk, walk_cross_grid, walk_perf, intent_log, replay, ownership,
  fields, refusals, act_validation, determinism, extremes, checkpoint, tick_digest, simulation, formats, inputs) gave
  4534 passed, 1 skipped and 4 xfailed.
- Changed-line coverage: I ran those 18 modules with `--cov-branch` and intersected the misses with every added `src/`
  line in `fold.diff`. Nothing was missed, so every added line and branch runs under a test.
- Plants: 57 in all, run by a script that replaces one unique string, runs pytest and restores. Most ran against
  `test_bodies.py` plus `test_bodies_guards.py`. Anything that stayed green there I reran against ten modules (767
  tests: bodies, guards, replay, intent_log, determinism, simulation, checkpoint, tick_digest, act_validation and
  walk_perf). `pilot_end_keeps_source` I reran against the whole of `tests/`.
- Probes in copy2: a body over a crater, a body walking onto an existing crater, the rest gate with no resting item,
  `blocked_at`'s window, and the ownership scan's coverage of write forms.
- One slip to report: a `cp` meant as a scratch backup wrote one file, my own copy of `tests/test_extremes.py`, into
  an existing `/tmp/x/` directory, which is outside my directory. I checked it was byte-identical to my backup and
  dated this run, then deleted only that file. Nothing else in `/tmp/x/` was touched.

## Statuses of my first-round findings

| Finding | Status | Evidence |
|---|---|---|
| S1 replan once | **fixed** | `replan_once` (`if False:`) and `replan_bumps_version` are both red on `test_a_second_block_ends_a_replanned_path_even_when_a_route_is_still_open`. |
| S2 move precedence | **fixed** | `move_null_keeps_path` and `move_cancels_path_state` are both red on `test_a_null_direction_leaves_a_path_walking_and_a_direction_cancels_it`. |
| S3 posture replans | **fixed** | `posture_replan` is red on `test_a_posture_change_replans_a_live_path_on_its_grid`. |
| S4 douse and pilot ends | **open (partly fixed)** | `douse_pilot_end` is red on the new douse test. Two plants stay green on 767 tests: `douse_margin0` and `douse_reach`. `pilot_end_keeps_source` (`PilotsDraft.end` no longer pops the source) is caught only by a static scan; a same-shape plant stays green on 605 tests (note below). The author's "fixed: douse test (R5) and the duration test" is not true for the plants S4 named. The duration test checks the pilots table and the event, never the source; the douse test's empty `sources` comes from `douse`'s own `del`, not from `end`. So a pilot that expires, or one a `leave` ends, still leaves its 500 kW sphere in `sources` with no test red on a Mac. |
| S5 inside depth, duration | **fixed** | `target_inside_depth` is red on the 60 mm test; `kindle_end_tick` is red on the duration test. |
| S6 digest guards | **fixed** | `pilots_version_bump` is red on `test_a_pilot_that_differs_only_in_its_intent_changes_the_next_tick_s_digest`. `digest_drop_replanned`, `digest_drop_waypoints` and `digest_drop_ready` are red on the per-field row tests, and so is the new `digest_drop_failed`. |
| S7 lifecycle row | **fixed** | `sim_lifecycle_none` is red on both parameters of `test_a_lifecycle_line_s_actor_and_reason_reach_its_tick_s_digest`. |
| S8 fuzz reach in calls | **fixed** (O224 R8) | The bars count examples. On the default profile I reproduced the comment exactly: scene 135/119/117 of 300, imagine 272/267/47 of 400. I did not rerun the 36-seed spread. |
| S9 raising tick | **fixed** | `body_commit_inside_window` is red on `test_a_tick_whose_physics_raises_leaves_the_bodies_items_and_pilots_as_they_were`. |
| N1 drop extent | **fixed** | `drop_inside` (the extent guard, now in `walk.open_point`) is red. |
| N2 grab match | **fixed** | `grab_margin0` and `grab_rest_point` are both red. |
| N3 kindle limits | **fixed / deferred** | `kindle_ceiling_radius` and `kindle_item_max_eq` are red. `kindle_restrike_floor` is an equivalent mutant on the shipped data; its deferral to PR (3)'s limits is fine. |
| N4 quiet tick | **fixed** | `rest_no_stamp` and `busy_resting` are red. |
| N5 second shoulder | **fixed** | `reach_one_shoulder` is red. `reach_strict` stays green: the test's edge is floored to whole mm, so it never sits exactly on the boundary. That is acceptable for a NIT. |
| N6 other plants | **deferred** | The motion property test and the host actor-id counter are listed open in checklists step 5b; the trigger for the counter is "step 7's host", which is real. `snapshot_drop_ready` is now covered by `test_a_checkpoint_holding_a_ready_tick_restores_to_the_live_run`, which I did not plant. Leaving the rest as boundaries or single-archetype cases is accepted. |

Note on `pilot_end_keeps_source` against the whole of `tests/` (run without `-x`): 9 failed. Eight are export
artefacts, tests that read tracked files or git: lint_standards, lint_ids, records, three in tooling_config and two in
validation. The ninth is `test_ownership.py::test_every_row_write_to_an_input_is_in_a_module_the_registry_declares`.
Its completeness half goes red only because `kindle` no longer pops any `sources` row, which is a syntactic check.
To confirm, the plant `sources.pop(source_key(actor_id) + 'x', None)` keeps the pop's shape but takes the wrong row.
It stays green on 605 tests (ownership, bodies, guards, replay, simulation, intent_log, determinism and fields). So
no behavioural test holds that a pilot's end removes its source.

## The fold's other claims, run

| Claim | Result |
|---|---|
| R2: `agent_failed` halts the body and its acts are refused `agent_down` until `agent_ready` | `acting_never_down`, `acting_not_called`, `failed_no_halt`, `ready_no_clear` and `digest_drop_failed` are all red. **`failed_halts_held_only` is green on 767 tests**: see S-A. |
| R3/R5: the douse is the cause of `pilot_ended` | `douse_cause_kindle` is red. |
| R6: one pilot per region | `region_check` and `region_field` are red. |
| R9: `body_key` | `body_key` and `body_key_before_id` (the check moved above the id spend) are red. |
| R10: bodies re-rest | `body_rest_loop` and `busy_bodies` are red. **`rest_bodies_gate` is green on 767 tests**: see S-B. |
| Trust S1/S2: placements | `spawn_check` and `item_check` are red. |
| Det S1: the recorder re-encodes | `recorder_reencode` is red (the `unsorted` case). |
| R7: pruning bounded | `prune_unbounded` is red. |
| Perf S1: `blocked_at` is `blocked` | `<` to `<=` is red, and dropping the y extent test is red. `window - 1` is green: see N-B. |
| Perf S3: tally | `tally_clear`, `tally_astar`, `tally_plans` and `sim_planning` (the delta into `WorkCounters` dropped) are all red, on `test_walk.py` and `test_walk_perf.py`. |
| R4: v0 radius 0.3 to 3.0 m | Changing the constant to `(0.3, 30.0)` or to `(0.2, 3.0)` stays green: see N-C. |
| Arch B1: the scan covers every row write | The scan catches only subscript assignment and deletion, and `.pop`: see S-C. |

## New findings

Counts: BLOCKER 0, SHOULD-FIX 4, NIT 3.

### S-A SHOULD-FIX: `tests/test_bodies.py::test_a_failed_agent_s_body_halts_and_its_acts_are_refused_until_it_readies` never fails an agent mid-path

Plant `failed_halts_held_only`: `stage2.lifecycle` halts only a held direction and leaves `motion=PATH` and its
waypoints alone. All 767 tests stay green.

Failure scenario: an agent crashes while its body walks a `move_to`. O224 R2 says "no path"; with the halving
reverted, the body walks on to its target under a dead agent, which is exactly Bio SF-2's defect. No Mac test notices.

Fix (*unverified*): a second case in the same test. `move_to` far, then `agent_failed`, then assert `motion == 0`,
`path_state == NO_PATH`, and the same position after five quiet ticks.

### S-B SHOULD-FIX: `motion._rest`'s `or t.bodies.rows`, the body half of the gate, has no test

Plant `rest_bodies_gate`: `if not resting or ...` in place of `if not (resting or t.bodies.rows) or ...`. All 767
tests stay green. `test_a_body_over_a_crater_rests_on_what_is_left_below_it` has a resting item from the fixture, so
the gate opens anyway. `test_a_body_alone_makes_a_tick_run_...` calls `BodyState.busy` directly and never steps.

Failure scenario, run in copy2 (the `_padded` world with `items: []`, a strike on the pad, four quiet ticks):
- With the plant, the body stays at z = 400 over the crater, and every tick runs and publishes (frame sequences
  3, 4, 5, 6). `busy` says to rest, `_rest` declines, and nothing ever stamps `rested_version`, so tile §4's quiet
  tick never comes back.
- As shipped, z = 0 and the sequences are 2, 2, 3, 3.

The comment on that line says busy and `_rest` share one condition, and nothing tests that.

Fix (*verified* as a scenario, run above; not written as a test): step the `items: []` world through the strike and
assert z < 400 and a quiet tick after.

### S-C SHOULD-FIX: `tests/test_ownership.py::_input_writes` sees two write forms, while the fold claims "every row write"

This is the guard for the fold's BLOCKER (Arch B1). `fields.py`'s comment says "an ownership scan holds every write
to them", and `fold.md` says "scans every row write". I put each of these, unreachable (under `if False:`), in
`motion.step`, which no registry entry declares, and ran the scan:
- green: `sources.clear()`, `sources.update({...})`, `sources.setdefault(...)`, `sources.popitem()`,
  `t.pilots.live.clear()`, and an alias (`s2 = sources; s2["x"] = None`);
- red: only `sources.pop(...)`.

Failure scenario: a later step ends sources in the motion step with `.clear()` or `.update()`, which repeats B1's
defect, and the scan passes. Under the charter that is a rule kept by luck.

Fix (*unverified*): treat any method call on a `sources`, `live` or `ready` container as a write except a
read-only allowlist (`get`, `items`, `values`, `keys`, `copy`), and handle `AugAssign`. Alternatively, narrow the two
claims to what the scan sees.

### S-D SHOULD-FIX: `motion._rest` (O224 R10) sinks a body into a hole narrower than itself and leaves it stuck there, and the fold's own test scenario does it

Run in copy2 on `_padded`, the scenario of `test_a_body_over_a_crater_rests_on_what_is_left_below_it`: the body
rests at (600, 2000, 0). The trench is the 0.4 m pad. The human's cylinder is 0.5 m wide, so it now overlaps the
floor on both sides:
- `blocked(...)` where it stands is True;
- `move` (+x, −x and +y) is accepted, but the position never changes in five ticks;
- `move_to` is refused `unreachable`;
- `posture crouch` is refused `space_taken`.

Only `leave` frees it. The test asserts only `z < FLOOR_Z`.

The trigger is also global, not "the cells under a body". `_rest` runs on any change of `topology_version`. A body
that `move_to`s onto an existing crater walks on air (z = 400 over `rest_z` = 0; walking never re-rests). It then
falls the moment an unrelated object is imagined 7 m away (z goes to 0).

Two consequences of the R10 rule as written are not stated anywhere:
- a body's fall and its being stuck depend on unrelated edits;
- a fall can embed a body in solid cells.

The code does what R10's words say, items' rule at the centre, so this is for the owner, not a fold error to
relitigate. It is stated because the ruling's "falling does no harm" reads as harmless, and the body ends up
permanently unable to act.

Fix: none proposed. It needs a ruling, for example resting a body on the highest solid under its footprint, or
re-resting after each step.

### N-A NIT: `douse`'s margin and reach checks stay unguarded (the rest of S4)

`douse_margin0` and `douse_reach` are green on 767 tests. These are the remainder of my S4. Folding them with the
source-on-expiry assertion (S4's status) costs two `_one` calls.

### N-B NIT: `walk.blocked_at`'s window, the comment that justifies it is untested

Plant `window = 2 * r // d + 1`: `test_walk.py`'s property test, the fixed random grids and the alley grids all stay
green. The mutant is real. At d = 200, r = 250, with a column solid at i = 4, the point (590, 1000) gives `blocked`
True and the planted `blocked_at` False (run in copy2). On the shipped path it happens to be equivalent: node
centres sit at 50 mod 100, so for r = 250 the fourth square starts exactly r away and the strict `<` drops it.

The property test's own reach note says 99 of 100 examples hold a point near the extent's edge, so most draws never
reach the window. Fix (*verified* by the run above): add that one point as an explicit case.

### N-C NIT: `tests/test_act_validation.py` reads `V0_IGNITE_RADIUS_M` back, so O224 R4's values are unpinned

The test unpacks `V0_LOW, V0_HIGH` from the constant. Setting it to `(0.3, 30.0)` or to `(0.2, 3.0)` keeps all 230
tests green. The check's existence is guarded; the ruling's numbers 0.3 and 3.0 are not. Fix (*unverified*): assert
`V0_IGNITE_RADIUS_M == (0.3, 3.0)` once, citing R4.
