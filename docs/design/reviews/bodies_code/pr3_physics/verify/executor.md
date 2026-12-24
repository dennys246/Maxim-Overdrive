# Executor verifier: 5b PR (3a), the delta round's fold (a5d52f22 on a581d600)

## What I read and ran

Read: `BRIEF.md`, `commit.txt`, every code and test hunk of `fold.diff`. In the tree I read `body/store.py`
(`_frozen`, `PointsDraft`, `Found`, `narrow`, `writable`), `simulation.py::_run`, `physics.py::run_tick`,
`body/needs/run.py`, `law.py` (`StoreReader`, `LawInputs`), `body/stage2.py` (`room_for`, `drop`, `leave`, joins),
`body/motion.py::_rest`, `walk.py` (`blocked`, `open_point`, `rest_z`, `support_z`), `body/paths.py`,
`scene.py`'s spawn and item extent checks, the gap file, `delta/executor.md` and `fold.md`'s last section.

Ran, in `work-executor/` only (venv read-only, `PYTHONDONTWRITEBYTECODE=1`, `simcore` imported from the copy).
Baseline over `test_need_laws`, `test_need_run`, `test_walk_perf`, `test_bodies`, `test_fields` and `test_walk`:
187 passed, 2 xfailed. I ran eight plants. Each was restored, and `diff -rq` of `src/` and `tests/` against `tree/`
is clean.

| Plant | Red |
|---|---|
| P1 `found()` returns `Found(self.rows)` (the live rows) | the store-as-found test, and the two-need joiner test |
| P1b `Found(dict(self.rows))` (outer copy only, inner dicts live) | the same two |
| P2 `held = self._body.points` (the committed store) | the two-need joiner test, and `charged_only_the_ticks_it_lived[10-1]` (KeyError) |
| P3 other needs' fields read from the draft | `..._whatever_the_order`, and the two-need joiner test |
| P4 effector means divided by the full period | `test_a_joiner_s_first_effector_mean_is_over_the_ticks_it_lived` |
| P5 the `z // d < top` guard removed | `test_room_for_passes_an_item_resting_on_the_extent_s_top_face` (IndexError) |
| P6 `"ticks"` removed from `fields.UNITS` | the unit-vocabulary test, and `test_fields`' artifact test |
| P7 `grid_points` overcounted by 1 per call | the perf test, at 0.2 m and at 0.1 m |

Every "red without it" claim in the commit holds. The perf test's sensitivity is stronger than claimed: one extra
point per call turns it red, not just ten extra calls.

## The three points

**1. `PointsDraft.found`: true.** In `_run`, the only store mutations before `found()` are `PointsDraft.add` and
`PointsDraft.remove`, made by the join and leave in step 1. Motion (step 2) and `exposure.end_tick` never touch
`t.points`. The only `writable` callers are need laws and couplings, inside `run_tick`'s `narrow`, which runs after
the snapshot. So a body that was already there reads its tick-start rows, and a joiner reads its join's rows.

Can a law see a shared row change? No:
- Every row in the draft is read-only at snapshot time. `__init__` takes them from `Points`, which freezes them with
  `_frozen`, and `add` copies and freezes.
- `writable` copies a row on its first ask in a narrowing and swaps the copy into `rows`, so `Found` keeps the old
  array object.
- Arrays handed out by an earlier narrowing are frozen when `narrow` exits. No narrowing happens before the snapshot
  in a tick anyway.
- `Found` copies each per-field dict. P1b shows the inner copy is load-bearing, and tested.

Couplings read `store` (as the need laws left it), as §4.1 says. `sem_stimuli.md:140` ("other needs' fields and
plant inputs at tick start (a joiner's: at its join), so order changes nothing") is now true of the code.

**2. `room_for`'s top-face skip: correct, the only out-of-grid index, and tested.**
- **x and y are always in range.** A resting item's x and y come from one of three sources, and each keeps them
  inside the grid:
  - a scene item, where `scene.py:394` requires `0 <= c < e`;
  - `drop`, where `open_point` requires `0 <= c < e`;
  - a leave or a join, at the body's position, where `blocked` holds x and y within `[radius, e - radius]`.
  `rest_z` changes only z.
- **z never exceeds the top.** It is at most `nz·d`: a spawn has `0 <= z <= e` (`scene.py:379`), and `rest_z` and
  `support_z` return at most `nz·d`.
- **z = `nz·d` is the one case that indexes past the grid,** and the guard skips it. Under the face rule that point
  belongs to the cell above, so skipping it is right.
- **No negative index can arise,** so there is no silent wraparound.
- **The test** goes red with an IndexError without the guard (P5). It calls `room_for` directly on a BodyTick, not
  through an imagine on the shipped path; see N-2.

**3. Physics N4: marked, numbers sourced, one ambiguity left.**
- The opening now says "On `ignite` ... lagged", and gives `kindle`'s 900 s values. Those values, 0.4663 against
  0.6296 with the coarse grid ahead, match round 1's `physics.md:82` and `:185`.
- The ambiguity: the next sentence, "It falls below 0.7 at 830 s ... (31.9%, the bar 15%; 2026-11-22)", is an
  `ignite` figure. The new `kindle` clause now stands just before it, so "It" reads as `kindle`'s. That is a new
  NIT, N-1. The `kindle` figures for that crossing (559.5 s against 483.5 s) are in the bullet below.

## Status of my lens's delta findings

| Id | Status | Reason (read from the tree) |
|---|---|---|
| Executor S-1: a joiner's read of another need's field depends on need order | fixed | Need laws read `held = t.points.found()` for every actor (`run.py:102`). The two-need joiner test is the one my probe described: `alpha` steps first and sets 3, and `beta` reads the join's 10. P1, P1b, P2 and P3 turn it red. |
| Executor N-1: the effector mean's proration is untested | fixed | `test_a_joiner_s_first_effector_mean_is_over_the_ticks_it_lived` checks the mean over two lived ticks. P4 turns it red. |
| Physics N4 (point 3) | fixed | Marked, as above, with N-1 left as a NIT. |

## New findings (introduced by the fold)

**N-1. NIT: `docs/known_gaps/late-in-a-burn-the-coarsest-rig-lags.md`, the opening paragraph.**
- Defect: "It falls below 0.7 at 830 s at 0.2 m against 629.5 s at 0.1 m" now follows the `kindle` sentence, so a
  reader takes 830/629.5 s as `kindle`'s.
- Failure scenario: someone re-measuring against the gate compares 559.5 s to 830 s.
- Fix (unverified): put "On `ignite`," before "It falls", or move that sentence ahead of the `kindle` clause, then
  regenerate `known_gaps.md`.

**N-2. NIT: `tests/test_bodies.py::test_room_for_passes_an_item_resting_on_the_extent_s_top_face`.**
- Defect: the test sets the item's z by hand and calls `room_for` directly. Nothing shows that a shipped sequence
  reaches it: a body joining at the top-layer spawn or standing on the top layer, then leaving or dropping, then an
  imagine.
- Failure scenario: a later change puts the same index inside another helper, say a rested-item scan in
  `imagination`, and a shipped imagine still crashes while this test stays green.
- Fix (unverified): a sim-level case that leaves an item at z = top through `leave`, then steps an imagine record,
  and asserts the outcome.

No new BLOCKER or SHOULD-FIX.
