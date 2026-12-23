# Verifier, Determinism and replay: 5b PR (3a), delta fold a581d600..a5d52f22

## What I read and ran

Read: `BRIEF.md`, `commit.txt`, all of `fold.diff`'s code and test hunks, `delta/determinism.md`, the last section of
`fold.md`, `store.py` (`Points`, `PointsDraft`, `Found`), `simulation.py::_run`, `physics.py::run_tick`,
`needs/run.py`, `stage2.py::room_for`, `drop`, `motion.py::_rest`, `walk.py::open_point`/`rest_z`, `sem_stimuli.md`
§4.1, `checklists.md` 312–320, and the crate gap file.

Ran in `work-determinism`. I checked that the import path is the copy and used `PYTHONDONTWRITEBYTECODE=1`.
- Baseline: `test_need_run`, `test_need_laws`, `test_needs`, `test_bodies_guards`, `test_replay`, `test_tick_digest`,
  `test_checkpoint`, `test_determinism`, `test_intent_log`, `test_bodies`: 606 passed, 2 xfailed. After every
  restore: the same. `diff -rq` of the copy against `tree/` shows only `.hypothesis`.
- Probe (a scratch test, since deleted; its text is kept at `<V>/probe_determinism.py.txt`):
  (a) Two needs at a 0.1 s cadence, each writing `level = a*other + b` from the other's level, with asymmetric
  coefficients. I ran it with the roles swapped between the names `alpha` and `beta`, so the step order flips. Actor 1
  joins at tick 1 and actor 2 joins at tick 5. Every store's bytes, read by role, are equal across the two orders, both
  right after the joiner's tick and at tick 12.
  (b) The probe need, with actor 1 joining at tick 1 and actor 2 at (13, 13), (19, 19), (20, 20) and (13, 15), as
  (join tick, cut). The second join lands mid-period, on the cadence tick, or two ticks before the cut. At the cut I
  restore from `checkpoint()` and step both runs on with the same records: the per-tick digests are equal for 45 ticks,
  and two live reruns are bit-identical.
- Plant 1, `found()` returns `Found(self.rows)` (the live rows): 3 red. They are probe (a),
  `test_a_joiner_reads_another_need_s_store_as_its_join_set_it_though_that_need_stepped_first` and
  `test_the_store_as_found_holds_a_joiner_drops_a_leaver_and_keeps_still_while_the_draft_moves`. This confirms the
  commit's "both go red when it hands out the live rows".
- Plant 2, the view taken right after `self._body.start` (before the joins, so no joiner, like the old committed
  `held`): 4 red with `KeyError`. They are probe (a), probe (b), the joiner test, and
  `test_a_body_is_charged_only_the_ticks_it_lived_of_its_first_period[10-1]`.
- Plant 3, `room_for` without `z // d < top`: the new test goes red with `IndexError: index 24 is out of bounds for
  axis 2 with size 24`.

I restored every plant from a saved copy and confirmed each restore with `diff`.

## The three points

**1. `PointsDraft.found`: §4.1's sentence is now true.**
- Only three things write the `body_points` store:
  - `stage2` adds rows on a join and removes them on a leave, in step 1, before the snapshot.
  - Laws running under `physics.run_tick`'s `narrow` write it, after the snapshot.
  - `commit` writes it once the window closes.
- Motion (step 2) and the applier's other acts touch no points rows. So for a body that was there, the view equals the
  committed store bit for bit (the same arrays), as the old `held` did. A joiner's rows are its join's values.
- No later write can reach the view. `Found` copies each field's dict. `writable` copies a row and swaps the copy into
  the draft's dict, never into the view's. Every row in the view is read-only: `_frozen` makes them so on a join and
  `Points` on a commit.
- So no law sees a row the view shares change under it. One exception predates this fold: a module that flips
  `writeable` back on an owning frozen array. That is A3-S4's "readers get the arrays themselves".
- Order-independence holds for joiners. I measured it in probe (a), and plants 1 and 2 turn it red.
- Determinism: `found()` reads no clock and no hash, and `actors()` is sorted. The tick digest never reads the view,
  so nothing about it needs a checkpoint. A restore mid-period with a joiner, including a restore on the joiner's own
  cadence tick, steps as the live run does (probe (b)).
- Wording, not a defect: §4.1 says "at tick start". The snapshot is taken after steps 1 and 2. The two are equal only
  because no step-1 act writes a store yet. `found()`'s docstring states the real point.

**2. `room_for`'s top-face skip: correct, tested, and it is the only out-of-grid index.**
- x and y: every resting item's x and y come from `open_point` (`0 <= c < extent`), a spawn, or a leaver's position.
  That makes x and y in range for items. Body positions are judged by `blocked`, not by indexing.
- z is never negative: `rest_z` returns at least 0 and `open_point` checks z ≥ 0.
- The only index that leaves the grid is `z = nz*d`, which `rest_z` returns over a solid top layer. The skip excludes
  exactly that one, and an edit cannot fill a cell outside the world, so the skip is correct.
- Plant 3 shows the test is red without the guard. It is a unit test of `room_for`, not an imagine through the
  applier. That is enough for this guard.
- A crash here raises inside the window, which rolls back, so the fix moves no digest.

**3. Physics N4: marked and correct as far as this lens checks it.**
- The opening sentence now names the 900 s values as `ignite`'s and gives `kindle`'s (0.4663 at 0.2 m against 0.6296
  at 0.1 m, the order the Physics reader measured).
- One residual ambiguity: the next sentence, "It falls below 0.7 at 830 s … 629.5 s (… 2026-11-22)", follows the
  `kindle` clause, but it is `ignite`'s figure. Only its date marks the era. The Physics lens owns the status.

**Goldens unchanged, as the commit says:**
- The fold touches no fixture.
- The header's `registry` is `digest(asdict(field))`. It carries each field's `units` string, which was already
  "ticks", and never reads `fields.UNITS`.
- The golden header and log tests pass in the baseline.

## Status table (Determinism's delta findings)

| Id | Status | Reason, read from the tree |
|---|---|---|
| N-1 a joiner's reads depend on need order | fixed | `simulation.py::_run` passes `t.points.found()` as `held`, and `NeedLaw.step` reads every actor through it. Probe (a) agrees across orders. Plants 1 and 2 turn the fold's tests and the probe red |
| N-2 member 8's "to the last bit" test compares rows before packing | open | The test is unchanged (`tests/test_bodies_guards.py:427`). The fold calls it "left for 3b's member-8 form decision", but the checklist's PR (3b) line (`checklists.md` 315–316) names the form decision, not this rename. Without a named trigger it is not a recorded deferral. It is a NIT, and the golden-bytes test covers the packing |

## New findings

None that the fold introduced.
