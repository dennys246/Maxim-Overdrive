# Executor review: 5b PR (3a), phase1/bodies-physics at 5bbb6b2c

## What I read and ran

Read: the Executor row of the charter; the diff's hunks in `src/simcore/core/body/needs/run.py`, `body/store.py`,
`law.py`, `physics.py` (`Physics.__init__`, `run_tick`, `check_laws`), `simulation.py` (`_adopt`, `step`, `_run`),
`body/world.py` (`Navigation`, `BodyState.restored`), `walk.py` (`footfall`, `footfalls`, `WalkGrid.build`, `astar`,
`clear`, `pruned`), `body/motion.py::_follow`, `body/paths.py::plan`, `body/stage2.py::room_for`,
`applier.py::Applier._imagine`, `body/need_files.py`, `body/needs/initial.py`, `body/held_rows.py`,
`body/digest_rows.py`, `tests/_kindled.py`, `tests/_needs.py`, `tests/_log.py::session`, and the red gates in
`tests/test_cross_tier.py` and `tests/test_act_validation.py`. Also bodies.md §8.2 and the commit messages.

Ran, all in `work-executor/`, with the venv read-only and `PYTHONDONTWRITEBYTECODE=1`. `simcore` imported from the
copy. Baseline over the 15 touched test modules: 753 passed, 12 skipped, 8 xfailed. Then:
- 5 red gates under `--runxfail`, to see which assertion each fails on.
- 16 plants, listed under "Plants". Each was restored, and `diff -rq` of `src/` and `tests/` against `tree/` came
  back clean.
- 6 probes, in `work-executor/probes/`:
  - a join on a cadence tick;
  - a join one tick before a cadence tick;
  - 4,541 random plans over the crater at 0.2, 0.1 and 0.05 m, checking every footfall;
  - `_plain_doc` reached through the need-file gate;
  - the kindle helper across two pilot expiries;
  - a candidate fix for B1.

## Counts

BLOCKER 1, SHOULD-FIX 3, NIT 4.

## Findings

### B1. BLOCKER: a body that joins on a need's cadence tick crashes the tick

**Where:** `src/simcore/core/body/needs/run.py::NeedLaw._step_body`, with `simulation.py::Simulation._run`, which
passes `held=self._body.points`.

`_step_body` reads plant inputs, and other needs' fields, from `held`. `held` is the store at rest, as the tick found
it. A body that joins in this tick's step 1 has rows only in the draft (`t.points`), not in `held`. On any tick where
`tick % need.every == 0`, the need law reads `held.read("<need>.<plant>", actor)` for that joiner and raises
`KeyError`. `Simulation.step` then rolls back and re-raises. The join is never refused or reported as a refusal: the
whole tick, every other record in it included, raises out of `step`.

**Reproduced** (`probes/test_probe_join_due.py`):
- Setup: `start(needs=probe_registry())`, stepped to tick 10, then `join(1, tick=10)`.
- Result: `KeyError: 1` at `store.py:138`, reached from `run.py:119` (`plant = {p: float(held.read(...`).
- Reach: with the probe's 1 s cadence, 1 join tick in 10 crashes. Any need with a plant input, or any law that
  reads another need's field, does the same.
- Why no test caught it: every test joins at tick 1, and the probe is due at ticks 10, 20 and so on.
- On the shipped path: today's shipped registry is empty (spikes, README), so nothing hits this yet. 3b's first need
  makes the shipped path crash. This is the machinery 3a ships, and its tests don't reach the case.

**Fix (verified):** for an actor absent from `held`, read its values from the draft. Those are its join-time initial
values, which is what this tick found for it:
`found = held if actor in held.actors() else store`. Then read `plant` from `found`, and read `reads` from `found`
for names in `self.others`.
- With that change: the probe passes, and `tests/test_need_run.py` and `tests/test_need_laws.py` pass (51 passed).
- Still needed: a test that joins on a due tick, with a plant input and with another need's field read.

### S1. SHOULD-FIX: no test can tell whether plant inputs are read from `held` or from the draft

**Where:** `tests/test_need_laws.py::test_a_plant_input_is_read_as_the_tick_found_it`, guarding `run.py::NeedLaw._step_body`.

The test passes `held=store`, the same object as the draft, so the property in its name can't fail. Plant P4 swapped
`held.read` for `store.read` on the plant inputs: nothing in the 13 touched modules went red (683 passed).

In the shipped order, every coupling runs after every need law. That makes the draft's plant inputs equal `held`'s
for every actor present at the tick's start. So the `held` read differs from a draft read only for a joiner, which
is exactly the B1 crash. Either the `held` read is load-bearing, and it needs a test with a distinct `held` (as the
other-need test has), or it isn't, and the draft is the simpler read.

### S2. SHOULD-FIX: a body that joins mid-period is stepped over the whole period

**Where:** `src/simcore/core/body/needs/run.py::NeedLaw.step` and `_step_body` (`period=self.need.every * dt_s`).

A joiner's effector sum holds only the ticks since its join, but it is divided by the full period, and the module
steps its stores over the full period.

**Reproduced** (`probes/test_probe_partial.py`):
- Setup: a probe need at 1 s cadence; the body joins at tick 9.
- Result: at tick 10, `probe.level` goes from 10.0 to 9.9. That is a full second's drain at 0.1 g/s for a body that
  has existed 0.2 s.
- At the same tick, its effector mean is diluted to 2/10 of what it set.
- Scale: for a need with a 60 s cadence, a body that joins one tick before a cadence tick loses a minute of store
  at once.

bodies.md §8.2 says nothing about a body's first period. This is a defect in what the code does, whichever rule the
design then picks: step the joiner over its own ticks, or start its first step at the next full period.

### S3. SHOULD-FIX: the claims that an imagine is refused before Topology, and that a refusal changes nothing, are guarded only by accident

**Where:** `src/simcore/core/applier.py::Applier._imagine`. The tests are
`tests/test_rest_cross_grid.py::test_a_solid_imagined_where_an_item_rests_or_a_body_stands_is_refused_at_every_grid`
and `tests/test_bodies.py::test_room_for_refuses_*`.

Plant P3 applied the imagine first (`resolve(...)`), then ran `room_for`, then refused on `ActionRefused`. It turned
2 cases red: the two body cases, where the cells already painted make `not blocked(now, ...)` false. The two
resting-item cases stayed green. In those, the record is reported refused with `space_taken` while the box is
already in the world.

No test asserts that a `space_taken` refusal leaves the cells, the topology version or the digest unchanged. So the
order and the "a refusal changes nothing" claim in point 2 hold in the code today: I confirm that order and that the
check runs inside the window. But only the body cases guard them, and only as a side effect of what they check.

**Fix (unverified):** assert that the state digest, or `topology_version`, is unchanged across a refused imagine
in the item cases.

### N1. NIT: the coupling's cadence gate can be deleted and no test goes red

**Where:** `src/simcore/core/body/needs/run.py::CouplingLaw.step` (`if inputs.tick % self.coupling.every`).

Plant P11 deleted the gate, so the coupling ran every tick: 344 passed. The probe coupling has the same 1 s cadence
as the probe need, and `ProbeCap` ignores `dt`. Its every-tick writes therefore equal its cadence-tick writes.
Coverage runs the line, but nothing checks what it does. A coupling at another cadence than its need, or one that
reads `dt_s`, would catch it.

### N2. NIT: the commit's claim that "a plan clears exactly the footfalls its walk makes" is wider than the code

**Where:** `src/simcore/core/walk.py::pruned`.

When `far == 0`, `pruned` keeps `rest[0]` without calling `clear`. `WalkGrid.legs` checks footfalls only between
node centres. So two legs are checked by neither `clear` nor `legs`:
- the first leg, from the body's own position (off a node centre) to the first waypoint;
- the last leg, into an off-grid target, when nothing earlier pruned past it. With one waypoint left, `ahead` is 0.

`motion._follow` still checks each footfall, so a body never stands unsupported. The cost is a replan, then
`blocked`, where a plan that saw it would have routed round.

I could not make it fail: over 4,541 random plans in the crater scene (1,855 at 0.2 m, 1,787 at 0.1 m, 899 at
0.05 m), every footfall of every returned plan was walkable. The gap needs an unsupported stretch narrower than about
50 mm on a diagonal leg. Recorded because the commit states the guarantee as exact.

### N3. NIT: the aimless-strike gate finds a point's cell by float floor division

**Where:** `tests/test_act_validation.py::test_an_aimless_strike_on_a_region_carved_hollow_lands_on_the_region`.

`int(c // dx_m)` takes a point on a cell face into the wrong cell. Examples: `1.0 // 0.1 == 9.0` and
`1.5 // 0.1 == 14.0`, where the "cell above" rule gives 10 and 15.

The docstring calls the bar exact "because the doorway's faces are cell faces at every grid". That is true of the
geometry, but not of this index. A fix that lands a strike on the doorway's face at y = 1.0 m would be scored in
cell 9 (wall) at 0.1 m and pass. Today the gate fails on its bar at 0.2 m, with the load at
`(1.3, 1.4999999999999998, 1.0)`. Use the grid's own micrometre cell rule.

### N4. NIT: `held_rows.held_rows` has no caller on the shipped path

**Where:** `src/simcore/core/body/held_rows.py::held_rows`.

Only `pays` is called, from `held.py`. `fields.WRITERS` declares APPLIER the writer of `held_type` and
`held_charged`, but nothing in `src/` produces those rows. The docstring defers the consumer to `phase1/agents`. This
is capability with no caller (CLAUDE.md's "a fix ships with a caller"). It bears on point 5 (O261 R6, unruled).

## Brief points

**Point 2 (engulf order).** Confirmed: `imagination.judge`, then `stage2.room_for`, then Topology through `resolve`.
- `apply_record` is the only way in. `_region_act` refuses an `Imagine` with `TypeError`.
- It runs inside `Simulation._run`'s `writing` window.
- The only other callers of `judge` and `requests` are the spikes' scorer, which makes no world cells.
- Caveat: S3, the order is guarded only by accident.

**Point 4 (`_plain_doc`).** Confirmed unreachable through the file gate.
- I tried seven list injections through `NEED_FILE.read`: in `law`, a param's value, a param's unit, `stand_in`, a
  store's params and an initial value, plus an extra key in `law`. All were refused at the gate.
- Every list in the shipped document comes from `_range_doc`, `wire_scale` or `plant_inputs`, which never reach
  `_plain_doc`.
- Only a `NeedFile` built by hand could hand it a list, and then the list would pass through unchanged. That is a
  programming path, not input.

**The red gates.** Under `--runxfail`, all four moved gates and the aimless-strike gate fail with `AssertionError` on
the bar line, not on a precondition:

| Gate | Fails on |
|---|---|
| Crate lag | `Agreement(values=(559.5, 483.5), errors=(76.0, 0.0))` against 0.15 × 483.5 = 72.5 |
| Burnt fuel | (0.2, 530973.4) |
| Fiercest fire | turn 20, the 2000 C clause |
| Hollow ignite | 0.2 m, no overlap |
| Aimless strike | 0.2 m, (1.3, 1.5−ε, 1.0) |

- The fiercest-fire gate's first failing clause is the fuel gap, which the burnt-fuel gate also holds. Its spread
  clause (turn 25) is shadowed until that gap is fixed. Its reason names both.
- Preconditions raise `RuntimeError` (`Kindled._checked`, `_kindled_time_below`) or `ValueError` (the unpacking in
  the aimless-strike gate), so neither can satisfy `raises=AssertionError`.
- The re-kindle path doesn't run in any gate: every gate ends before 600 s. My probe ran 1,250 s through two expiries
  with no refusal (seq 3).

**Session test** (`test_replay.py::test_the_session_reaches_a_re_rest_an_expiry_a_replan_and_a_slide`). It reads
correctly against `session()`, and tick 59 has no record for actor 2. I did not re-run the author's four plants.

## Plants

Each plant ran against the touched modules.

| Plant | Result |
|---|---|
| P1 `room_for` item check off | 3 red |
| P2 `room_for` body check off | 3 red |
| P3 apply before `room_for` | 2 red; item cases green (S3) |
| P4 plant input from draft | **0 red** (S1) |
| P5 no effector-sum reset | 1 red |
| P6 no `Points` version bump | 7 red |
| P7 A* ignores `legs` | 1 red (`test_walk`) |
| P8 `Points.remove` no-op | 1 red |
| P9 other needs from draft | 1 red |
| P10 no store bound check | 2 red |
| P11 coupling cadence gate off | **0 red** (N1) |
| P12 handed arrays stay writable | 1 red |
| C1 to C4, the last commit's claimed guards (registry tick, checkpoint fields, `run_tick` store `None`, one narrow at a time) | each 1 red, as claimed |

C2 goes red through a `KeyError` that escapes the test's `pytest.raises`, not through its own message, but it is
still red.
