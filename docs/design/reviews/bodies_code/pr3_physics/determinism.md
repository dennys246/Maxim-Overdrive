# Determinism and replay: 5b PR (3a), phase1/bodies-physics at 5bbb6b2c

## What I read and ran

Read: the charter's Determinism and replay row; `body/needs/registry.py`, `needs/run.py`, `needs/initial.py`,
`body/store.py` (`Points`, `PointsDraft`), `body/world.py` (`BodyState`, `BodySnapshot`, `restored`),
`body/digest_rows.py`, `tick_digest.py`, `simulation.py` (`_adopt`, `step`, `_run`, `identity`, `checkpoint`,
`restore`), `physics.py::run_tick`, `need_files.py` (`need_document`, `_plain_doc`), `body/part.py::_needs`,
`checkpoint.py`, `host/replay.py`; tests `test_need_run.py`, `_needs.py`, `_log.py`'s diff, `test_replay.py`
(goldens), `test_tick_digest.py`'s golden; the two fixture diffs; sim_core.md §9 member 8; bodies.md §8.2's law bullet.

Ran, in `<R>/work-determinism` (import path checked to be the copy):
- Baseline: the replay, tick-digest, intent-log, checkpoint, need and determinism modules, 463 passed. The full fast
  suite fails 10 tests in the export at baseline (git calls, sealed paths); I count only changes against those 10.
- Plant A, `digest_rows.py::_points` rounding each value to 3 decimals: those modules all green (297 passed).
- Plant B, `_points` returning no rows (member 8 empty): **full fast suite (`-n 8`): 7964 passed, 10 failed, the same
  10 as baseline.** Nothing went red.
- Probe: a join on a need's cadence tick (tick 10, probe need at 1 s): the tick raises `KeyError: 1`.
- Probe: the probe store's level after tick 10 for a body joined at tick 1 and one joined at tick 9: both 9.9 g.
- A scratch test file (deleted afterwards): a one-ulp `initial_stores` difference moves member `probe.level` (passes
  on the tree, red under plant B); and a join on a cadence tick succeeds (red on the tree; green with the fix in F2).
- Plant C, removing the floor strike from `_log.py::session`: `test_the_session_reaches_a_re_rest_..._and_a_slide`
  and `test_the_golden_is_the_scripted_session_recorded_on_linux` go red (2 failed, 34 passed).
- Diffed the old and new `alley.log` headers key by key: only `navigation` and `registry` differ (the commit's claim
  holds); tick lines 1 to 38 are byte-identical; lines 39 and 40 change because the session now has records there.

Every plant was restored and checked with `diff` against a saved original. The scratch test was removed.

## Counts

BLOCKER 2, SHOULD-FIX 2, NIT 2.

## Findings

### F1. BLOCKER: digest member 8 has no test that can fail. Its rows can be emptied and the whole suite stays green

`src/simcore/core/body/digest_rows.py::_points`, `tests/test_need_run.py`, `tests/test_tick_digest.py`.

The commit message for 3e481712 claims "Digest member 8 (each digested body_points field, byte-exact change
detection)". Under plant B, `_points` returns `[], ()`: every need field's member hashes as an empty record whatever
the stores hold. The full fast suite then gives the baseline result: 7964 passed, with the same 10 export failures.
Rounding every value to 3 decimals (plant A) is green too. The member-8 tests check only that it is there:
- `test_member_8_digests_each_need_field_between_the_actors_and_the_items` checks the members' names only.
- `test_a_need_run_replays_bit_for_bit...` and `test_a_run_restored_mid_need_steps_as_the_live_run_does` compare a
  run with the same code run again, so an empty member is equal on both sides.
- The committed golden (`alley.log`) and `GOLDEN_TICK_1` run with `no_needs`, so they contain no member 8.

Failure scenario: a need law diverges across machines, or a restore loses a running sum, and no store changes any
other member. Replay and the restore check (`_adopt`'s `members` comparison) call the run exact, because the one
member that would show the difference hashes nothing. The tick digest is the bug-report backbone, so this is the
"a test that cannot fail" BLOCKER.

Fix: add a test that a one-ulp difference in one store moves that member's digest and the tick digest, and nothing
else. Also add golden bytes for one member-8 row (actor, points), so the row's layout is pinned the way
`GOLDEN_TICK_1` pins the rest. *Verified (first half):* two joins whose `initial_stores` set `probe.level` to 10.0
and to `nextafter(10.0, 11.0)` give different `probe.level` digests. That check passes on the tree and goes red
under plant B.

### F2. BLOCKER: a join on a need's cadence tick crashes the tick (`KeyError`)

`src/simcore/core/body/needs/run.py::NeedLaw._step_body`. The plant inputs and other needs' fields are read from
`held` (the `Points` at rest at the tick's start). A body that joins this tick has rows only in the draft.

Failure scenario: probe registry; step to tick 10 (`10 % every == 0`, cadence 1 s); `join(1, tick=10)`. The tick
raises `KeyError: 1` at `store.py:138` from `held.read("probe.capacity", 1)`. The window rolls back, the join is
lost, and the host sees a raised tick. With a 1 s cadence this happens to one join in ten. It happens to any need
with a plant input, and to any need that reads another need's field. Recording and replay both raise the same way,
so it is deterministic, but it crashes on valid input. The tests miss it because every test joins at tick 1, which
is never a cadence tick. bodies.md §8.2 says "held at the tick's start" and does not say what a body that joins
during the tick reads.

Fix: for an actor absent from `held`, read its join's values from the draft. These are the initial values the join
set, which are what "at the tick's start" can mean for a joiner. *Verified (runtime only, mypy not run):* in
`_step_body`, `start = held if actor in held.actors() else store`, and `start` used for `plant` and the `others`
reads. With that change the cadence-tick join succeeds, and `test_need_run`, `test_need_laws` and `test_needs` stay
green (89 passed). `StoreReader` may need `actors()` in its protocol. The case needs a test and a line in §8.2
saying what a joiner reads.

### F3. SHOULD-FIX: a body that joins mid-period is drained for the whole period, and its effector mean is diluted

`src/simcore/core/body/needs/run.py::NeedLaw.step` and `_step_body` (`period=self.need.every * dt_s`).

At a cadence tick the module is stepped with `dt_s = every * tick` and `mean = sum / period`, whenever the body
joined. Measured: a body joined at tick 9 has `probe.level` 9.9 g after tick 10, the same as a body joined at tick
1. It is charged a full second of the 0.1 g/s drain after 0.2 s of existence. Its effector mean is its two ticks'
integral divided by ten ticks, a fifth of its real value. The outcome depends on where the join falls in the
cadence (deterministic, but tied to the phase), which bodies.md §8.2's "its integral over the N ticks" doesn't say.
For a shipped need at a long cadence (3b's metabolic laws), a body that joins just before a step loses a whole
period's store. Fix (unverified): give each body the ticks it has spent in the period, as a per-body counter field
or by stepping a joiner's first partial period at its own length. Either way, a test that a join at any phase drains
in proportion to its time.

### F4. SHOULD-FIX: no cross-environment comparison reaches the need path

`tests/fixtures/replay/v2/alley.log`, `tests/_log.py::start` (`needs=None` → `no_needs`).

The golden was re-recorded, but with an empty registry. Need laws, couplings, running sums and member 8 never run in
the one comparison that crosses machines (the Linux-CI golden). They run only in process (record and replay with the
same code). The commit's "values that move, no format broken" is true, but it describes an empty member 8. This is
not wrong for 3a, because no need ships until 3b. It should still be a named item: 3b, or this PR's roadmap row,
re-records the golden with the shipped registry. Otherwise the first shipped need goes untested across machines.
That is the same gap 5b PR (2)'s Determinism N1 fixed for motion. Trigger: 3b registering its first shipped need.

### F5. NIT: stale member list in `checkpoint.py`

`src/simcore/core/checkpoint.py::Checkpoint.bodies`: the comment still says "§9 members 6, 7 and 9's state". The
snapshot now carries member 8's `body_points` and the need registry (world.py's `BodySnapshot` docstring is updated).

### F6. NIT: the registry digest is complete, but only one of its inputs is tested

`simulation.py::identity`'s `registry` covers the needed inputs: the need and coupling files in full, the assembled
field list with each field's writers (a coupling's `writes` and the files' member order reach it through these), and
`fields.INPUTS`. Module versions are in `laws`, the tick in `config`, and per-body overrides in the join record. I
found no input that changes a run and leaves the header unchanged. `_plain_doc`'s removed list branch is unreachable:
`PARAM` is `{value: Real, unit: Unit}`, and `law` and `initial` are mappings of scalars. The tests prove only that a
store's `rate` moves the digest (`test_a_need_parameter_alone_moves_the_registry_digest`). A coupling parameter, a
cadence or a store-order change are untested. Cheap to parametrize.

## Checked and found sound

- **Order:** needs are sorted by name and couplings by name, and both are appended after the caller's laws.
  `run_tick` runs them in tuple order. Actors run in ascending `actor_id` (`sorted(set)`). The `frozenset` and `set`
  values are used only for membership and comparison. I found no dict, set or `hash()` iteration that reaches state
  or a digest.
- **Per-tick running:** any registered need makes every tick run (`_ticking`), so `busy` can't skip a need step. With
  an empty registry, quiet ticks are unchanged, which is why tick lines 1 to 38 of the golden are byte-identical.
- **Store window:** `Points.commit` compares bytes (`-0.0` is not `0.0`) and bumps only the fields that changed. A
  rolled-back tick discards the draft and moves no version. Arrays handed to a law are made read-only when the
  narrowing ends. The snapshot shares frozen arrays, and `Points(...)` copies them on restore.
- **Checkpoint:** it carries the registry, and `restored` holds `body_points` to its fields in order. `_adopt`
  rejects a registry at another tick length and recomputes every state member, member 8 included, against the
  checkpoint. Running sums are fields, so a mid-period restore continues the period. The test restores at tick 16
  and steps through two cadence ticks.
- **Formats:** the log format is unchanged. `alley-raw2.log` is kept and still reads whole, and replay refuses it on
  exactly `navigation, registry, tick_digest` (the test pins that list). The v2 header fixture changes only
  `registry` and `navigation`.
- **Extended session:** plant C turns the session-coverage test and the golden-equals-session test red, so the new
  ticks are held.
