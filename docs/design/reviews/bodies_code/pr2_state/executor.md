# Executor review: step 5b PR (2), world state and formats

## What I read and ran

- Read: `pr2.diff` (hunks in `core/body/{stage2,held,motion,paths,store,world,part,digest_rows}.py`, `core/{kindle,items,lines,acts,walk,tick_digest,simulation,applier,scene}.py`, `host/{intent_log,intent_log_v1,log_header,log_step,recorder,replay}.py`), `tests/test_bodies.py`, `tests/test_walk.py`, the relevant parts of `tests/test_intent_log.py`, `tests/test_replay.py` and `tests/test_extremes.py`, the commit messages, `5b_code.md`, checklist "Step 5b", `bodies.md` §6.1 and §11, and `tile_and_client.md` §2.3.
- Copies: `executor-copy` and `executor-copy2` (both under `<scratchpad>/review-pr2`). Before running anything I checked that `simcore` imports from the copy. Every plant was restored, and `diff -rq` against `tree/` is clean.
- Coverage: I ran 12 modules (bodies, walk, intent_log, replay, checkpoint, tick_digest, act_validation, simulation, formats, inputs, scene_v1, refusals) with `--cov-branch` and intersected the misses with the diff's added lines. Every new module is at 100% from that set alone. The only added lines it missed are `log_header._check_lanes`'s two refusals, which were moved verbatim from `intent_log.py` and are covered elsewhere.
- Full suite (`-n 6`, no tiers): 7712 passed. There are 8 failures, all export artefacts: tests that call git or read tracked files. I took this as the baseline for full-suite plants.
- Plants: 60 body mechanisms against bodies, walk, checkpoint, tick_digest and simulation. 29 log, digest and state mechanisms against intent_log, replay, formats, simulation, tick_digest, checkpoint, bodies, act_validation, inputs, scene_v1 and refusals. One rollback plant. The commit's three claimed plants. I also ran 12 survivors against the full suite; all 12 stayed green.

### Claims checked

| Claim (commit) | Result |
|---|---|
| c35819ce: grab's reach check removed → 3 red; gaze range removed → 1 red; item resting removed → 1 red | **Confirmed**: 3, 1 and 1 red, with the current 42 tests. |
| Crouched floor reach ends at about 0.425 m; standing, the floor is out of reach | **Confirmed**: in reach for 0–424 mm ahead crouched, nowhere standing (`paths.in_reach` over 1 mm steps). |
| Imagine fuzz reach: 177, 164, 22 of 400; scene fuzz: 194, 162, 152 of 300 | **Reproduced exactly.** The scene numbers count constructor **calls**, not examples; see S8. |
| 8d1d276c: dead code removed. `stage2._walk`'s "already there" branch is unreachable because arrival happens in motion. | Plausible. `test_a_move_to_where_the_body_stands_arrives_at_once` is green. |

## Counts

BLOCKER 0, SHOULD-FIX 9, NIT 6.

No production bug found: every branch I could exercise on the shipped path does what its docstring says. The findings are **tests that cannot fail**. I deleted or inverted a mechanism and the whole suite stayed green on this machine. For three of them the only guard is the v2 golden, whose digests are compared only on CI's Linux runner (`test_replay._on_ci_linux`). The pre-push gate, which runs on macOS, therefore holds none of them.

Plant results (my plant name → verdict):

- **Red, so a test guards it:**
  - join, stage 2: `join_consumes_id`, `join_space_taken`, `join_holding`.
  - leave: `leave_drop`, `leave_pilot_end`.
  - paths: `walk_version_bump`, `replan_event`.
  - posture and gaze: `posture_range`, `gaze_lower_bound`, `gaze_pitch`.
  - grab: `grab_hands_full`, `grab_skip_held`, `grab_ambiguous`.
  - drop: `drop_unrested`, `drop_reach`.
  - kindle: `kindle_pilot_live`, `kindle_restrike`, `kindle_reach`.
  - item and douse charge: `item_spent`, `douse_spend`.
  - pilots: `pilot_expired_strict`, `pilot_due_false`, `pilot_ready_no_restrike`.
  - kindle target: `target_outside_far`, `target_skip_air`.
  - motion and walk: `busy_moving`, `nav_cache_key`, `motion_blocked_replan`, `motion_arrived_event`, `rest_no_move`, `motion_expired_event`, `plan_nearest_free`.
  - log reader and lines: every `rule_*` but `rule_kind_vocab`, and every `line_*`.
  - lifecycle reason: `reason_number_zero`.
  - header and recorder: `header_vocab_known`, `header_world_bi`, `reader_vocab_check`, `recorder_readback`.
  - digest: `digest_bool_not_int`, `digest_items_drop_rested`.
  - table versions: `bodies_version_bump`, `items_version_bump`.
  - checkpoint snapshot: `snapshot_drop_rested`, `snapshot_drop_last`.
  - commit: `sim_commit_before_window`.
- **Green**: listed in the findings below. `rule_kind_vocab` and `digest_int_signed` are not findings: the first has a second guard in `read_record`, and the second is an equivalent mutant.

## Findings

### S1 SHOULD-FIX: `core/body/stage2.py::replan`, the "replans once" rule is untested

Plant: `if blocked and body.replanned:` → `if False:`, so a path replans on every block. The full suite stays green.

`test_a_path_blocked_once_is_replanned_and_a_second_block_ends_it` ends the path by walling the alley off, so the second plan fails with `no_path` whether or not the once-rule exists.

Failure scenario: a second `imagine` that blocks a path still leaves a route open. Under tile §2.3 (a change replans once, else blocked) the body should go `blocked`. With the rule deleted, it replans forever and no test notices.

Also untested: `replan`'s `path_version` bump when it blocks (`replan_bumps_version` is green), which tile §2.2 requires ("bumps on every new or replanned path").

Fix (*unverified*): a second block that leaves a route open, asserting `motion == 0` and `path_blocked` without a third `path_version`.

### S2 SHOULD-FIX: `stage2.move`, tile §2.3's precedence is untested

- `move_null_keeps_path`: `move {dir: null}` clears a path too. Full suite green.
- `move_cancels_path_state`: a direction leaves `path_state` WALKING. Body suite green.

Failure scenario: an agent sends `move {dir: null}` while it walks a `move_to`. The design says the path continues. The planted code stops the body, and nothing goes red.

Fix (*unverified*): `move_to`, then `move(None)` in the next tick, asserting `motion == 2` and that the body still arrives. Then `move((1, 0))` during a path, asserting `path_state == 0`.

### S3 SHOULD-FIX: `stage2.posture`, "a posture change replans a live path on its grid" (checklist §3.2) has no test

Plant: `if changed.motion == PATH: replan(...)` → `pass`. Full suite green.

The checklist names this item, and the plan says "every plant the checklist names is proved red". It isn't.

Failure scenario: a body crouches mid-walk under an overhang. Its standing-grid path stays and steps into a gap only the crouched cylinder fits, or the reverse. `path_version` doesn't bump, and no test observes it.

### S4 SHOULD-FIX: douse and pilot ends are untested on any Mac run

**`held.douse`** (O221 R6):
- `douse_pilot_end`: the pilot is not ended when its source is taken. Full suite green.
- `douse_margin0` and `douse_strict`: the radius plus 50 mm rule. Body suite green.
- `douse_reach`: no reach check on douse. Body suite green.

The only douse-at-the-pilot case is in the v2 golden (tick 11), and its digest is compared on Linux CI only.

**`kindle.PilotsDraft.end`**: `pilot_end_keeps_source` drops `sources.pop(...)`. Full suite green. `test_kindle_refuses_in_its_order...` asserts the pilots table and the event but never that the heat source is gone.

Failure scenario: a pilot reaches its end tick, or a leave or a douse ends it. It leaves the table, while its 500 kW sphere source keeps depositing in physics forever.

Fix (*unverified*):
- After an end, assert `source_key(1) not in` the simulation's sources, or that the frame's exposure is empty.
- Douse at the pilot's point, then assert `Event("pilot_ended", 1, (1, seq))` and an empty pilots table.
- Douse from out of reach, then assert `out_of_reach`.

### S5 SHOULD-FIX: `kindle.target`, the inside-depth rule is untested, and so is the pilot's duration

- `target_inside_depth`: `near = True` for every point inside a box, so a kindle 1 m deep inside a wall is accepted. Full suite green. The tile §3.2 rule ("no deeper than 50 mm inside") has no test.
- `kindle_end_tick`: `end_tick = apply + duration − 1`. Full suite green. The test loops `while sim.tick <= end` on the frame's own `end_tick`, so it agrees with whatever the code wrote. Nothing pins that a pilot covers exactly `duration_ticks` ticks [apply, end), which decides the energy deposited.

### S6 SHOULD-FIX: three digest guards fail only on Linux CI or not at all

**`digest_rows`, member 6** (`pilots_version_bump`, under `kindle.Pilots.commit`): removing the version bump leaves member 6 never rehashed. Green on the 11 log modules.

`test_a_body_field_changed_through_the_window_changes_the_digest` covers member 7 only. The checklist's "no stale rehash key" holds for 7 and 9 (`bodies_version_bump` and `items_version_bump` are red) but not for 6.

Failure scenario: two runs differ only in whether a kindle applied. Their tick digests are equal, so replay can't name the tick.

**Member 7 and 6 rows**: `digest_actor_drop_replanned`, `digest_actor_drop_waypoints` and `digest_pilots_drop_ready` remove state that decides later ticks from the digest. All three stay green. Only the Linux golden would catch the byte change, and a re-recorded golden (a "named break") would hide it.

Fix (*unverified*): a structural test that every `Body`, `Item` and `Pilot` field, and `ready`, appears in its member's row. Add a member-6 version of the window test (kindle versus no kindle gives different digests).

### S7 SHOULD-FIX: `simulation._lifecycle`, O221 R3's member-5 row has no test

Plant `sim_lifecycle_none` (the lifecycle row carries no `actor_id` and reason): green on the 11 log modules. `grep` finds no test that reads member 5 for a lifecycle line.

The checklist asks for it in two places:
- "settled in PR (2)'s owner-section edit **with its test**";
- "plant: drop one from a replayed log, and its tick's digest goes red".

Failure scenario: an `agent_failed` with reason `hung` and one with `crashed` produce equal tick digests.

### S8 SHOULD-FIX: `tests/test_extremes.py`, the scene fuzzer's reach is counted in constructor calls, not examples

The PR's own comment and commit report "194 of 300 (65%)" and "minimums 50.0% constructed". Those count calls: an example holds up to two primitives. The imagine test's comment had already called this metric overstated and moved to per-example counts.

I re-instrumented a copy to count per example. Over 8 seeds (varied by a no-op line), examples that constructed at least one primitive were 79–113 of 300, so **26.3%–37.7%**. Valid was 72–90 and masked 68–80. On a per-example basis the generator still dips under the 30% floor that this commit's ruling ("improve the generator, keep the bars") was meant to clear.

The commit's minimums aren't wrong as call counts, but "reach" in them doesn't mean what the imagine test means by it. This is for the owner: either move the scene bars to per-example counts like the imagine test, or state that they count calls.

### S9 SHOULD-FIX: `Simulation._run`, the claim "a tick that raises changes nothing" is untested for bodies

Plant `body_commit_inside_window` moves `self._body.commit(t)` into the window, right after `motion.step`, so a raise later in the tick would keep body changes while the cells roll back. Green on bodies, simulation, replay, intent_log and checkpoint.

The existing rollback tests (`test_a_tick_whose_physics_raises_leaves_no_half_applied_state` and others) have no body in them.

Fix (*unverified*): join, then a tick with `move` plus a physics law that raises, asserting the actor table and the member-7 digest are unchanged.

### N1 NIT: `stage2.drop`, the out-of-extent guard

Plant `drop_inside`: full suite green. Without the guard, a reachable point outside the extent indexes `solid` with a negative index (which numpy wraps) or out of bounds. No test drops near the extent's edge.

### N2 NIT: `stage2.grab`, the match rule is untested

`grab_margin0` and `grab_rest_point` are green. The test grabs aim at the rest point, which matches the item under every variant of the rule.

### N3 NIT: `held._check_kindle_limits`, three checks are untested

`kindle_ceiling_radius` (the `min_radius_m` half) and `kindle_item_max_eq` (the boundary) are green. So is `kindle_restrike_floor`: 5 s is a whole number of 100 ms ticks, so ceiling and floor agree, an equivalent mutant on the shipped data.

### N4 NIT: `world.BodyState.busy` and `motion._rest`, the quiet-tick rule

`busy_resting` and `rest_no_stamp` are green on the full suite. With no stamp, every tick that holds a resting item runs and publishes, which breaks tile §4's quiet tick. Commit 585bccd5 says the stamping bug was caught by the refused-imagine work test. Deleting the stamp outright isn't caught.

### N5 NIT: `paths.in_reach`, reach from the second shoulder is untested

`reach_one_shoulder` and `reach_strict` are green. Every reach test aims straight ahead, where both shoulders are the same distance away.

### N6 NIT: other green plants

- `join_archetype_match`: the alley has one archetype.
- `leave_unrested`: feet are on the floor, so re-resting is a no-op.
- `motion_lands_strict` and `motion_facing_kept`: boundaries.
- `snapshot_drop_ready`: no test checkpoints with a ready tick or a live pilot. The restore's member check would catch it at runtime, but nothing exercises that.
- bodies.md §11's property test "every per-tick step passes the blocked predicate" doesn't exist (no `@given` in `test_walk.py` or `test_bodies.py`).
- The checklist's host-counter item ("two joins … get distinct ids from the host's counter", with its plant) now has no implementation and no recorded trigger, since 8d1d276c removed `host/actor_ids.py`.
