# Delta round, Determinism and replay: 5b PR (3a), fold 5bbb6b2c..a581d600

## What I read and ran

Read: `BRIEF.md`, `commit.txt`, the whole of `fold.diff`'s code and test hunks (`needs/run.py`, `needs/registry.py`,
`needs/initial.py`, `checkpoint.py`, `fields.py`, `spec.py`, `stage2.py`, the two fixture diffs, `test_bodies_guards.py`,
`test_need_run.py`, `test_need_laws.py`), `fold.md`'s Determinism rows and its two blocker rows, O263, the
`sem_stimuli.md` §4.1 hunk, and `docs/plans/checklists.md` lines 310–318 (the PR 3a deferrals).

Ran, in `work-determinism` (import path checked to be the copy, `PYTHONDONTWRITEBYTECODE=1`):
- Baseline: `test_bodies_guards`, `test_need_run`, `test_need_laws`, `test_needs`, `test_replay`, `test_tick_digest`,
  `test_checkpoint`, `test_determinism`, `test_intent_log`: 526 passed, none failed.
- Plant A, `digest_rows.py::_points` returns `[], ()`: 2 red (`test_member_8_hashes_each_body_s_store_values_to_the_last_bit`,
  `test_member_8_s_row_is_its_golden_bytes_in_a_live_run`).
- Plant B, `_points` rounds each value to 3 places: 1 red (`..._to_the_last_bit`).
- Plant C, `NeedLaw.step` with `before = held` (the old read): 2 red (the plant-input/joiner test in `test_need_laws`,
  and `test_a_body_is_charged_only_the_ticks_it_lived_of_its_first_period[10-1]`).
- Plant D, `before = store` for every actor: 2 red (the plant-input/joiner test, and
  `test_a_need_reads_another_need_s_store_as_the_tick_found_it_whatever_the_order`).
- Plant E, `period=self.need.every * dt_s` (no proration): 2 red (`[10-1]`, `[9-2]`).
- Probe, a scratch test (deleted afterwards): two needs at a 0.1 s cadence, `alpha` (sets its store to 5.0) and
  `beta` (a `Meter` reading `alpha.level`), actor 1 in the held store and actor 2 only in the draft (a joiner), the
  need laws run in name order and then reversed. Actor 1's read is 10.0 both ways. Actor 2's read is **5.0 in name
  order and 10.0 reversed**. See N-1.
- Diffed the golden hunks. `alley.log` and `intent_log_header.json` each change only in line 1, the header, and only
  in its `registry` value. The tick lines are unchanged, as the commit says.

I restored every plant from a saved copy and confirmed each restore with `diff`. I deleted the scratch test.

## Status of round 1's findings

| Id | Status | Reason |
|---|---|---|
| F1 member 8 has no test that can fail | fixed | Two tests. Emptying the rows turns both red (A) and rounding turns one red (B), which matches the fold's claim. The golden test pins `<QQd` bytes for one row from a live join |
| F2 a join on a cadence tick crashes the tick | fixed | The joiner's rows are read from the draft. The `[10-1]` case goes red with `before = held` (C). The crash is gone, but the same change introduces N-1 |
| F3 a mid-period joiner is drained for the whole period | fixed | `<need>.period.ticks` is a digested, checkpointed `body_points` field: it counts the ticks lived and is reset with the sums. Cases `[10-1]` and `[9-2]` go red without proration (E). A restore that lost the counter would show in member 8, so `_adopt` catches it |
| F4 no cross-machine comparison reaches the need path | deferred (accepted) | The trigger, 3b registering warmth, is in `checklists.md` (line 314) and names this finding. Its reason holds: no need ships in 3a |
| F5 the member list in `checkpoint.py` was stale | fixed | The comment now names members 6 to 9 and the need registry |
| F6 only one registry input was tested | fixed | Four parametrized inputs (a need's rate and cadence, a coupling's gain and cadence). Each moves `registry` and leaves every other identity key except `laws` unchanged. I did not plant this one myself |

## New findings

### N-1. SHOULD-FIX: a joiner's reads of other needs depend on need order, which makes §4.1's new sentence false

`src/simcore/core/body/needs/run.py::NeedLaw.step` and `::_step_body`. For a joiner, `before = store`, so
`_step_body` reads `reads = {r: (held if r in self.others else store).read(r, actor)}` (and `plant`) from the
**live draft**. On a tick that is a cadence tick for two needs, the need that comes first in name order has already
stepped the joiner's stores in that draft. The later need therefore reads the joiner's other-need store as the
earlier need left it, not as the join set it.

The fold's own contract text says the opposite. `sem_stimuli.md` §4.1 (in this fold) reads: "other needs' fields
and plant inputs at tick start (a joiner's: at its join), so order changes nothing". O263 R1 says "the tick's draft,
which its join set". The module docstring says "a body joined this tick, as its join set them ... so need order
changes no result".

Failure scenario, measured: in the probe above, `beta` reads `alpha.level` for the joiner as 5.0 (alpha's
post-step value) in name order, and as 10.0 (the join's value) if the order is reversed. The body that was there all
along reads 10.0 both ways. So renaming a need, or registering a new need whose name sorts before another, changes a
joiner's first step. The run stays bit-identical on rerun, so replay is not broken. But the invariant §4.1 states is
false for joiners. Joiners are exactly the case `test_a_need_reads_another_need_s_store_as_the_tick_found_it_whatever_the_order`
never covers, because its stores hold one actor. The same hazard applies to plant inputs if a later step ever writes
them before the need laws.

There is no shipped need in 3a, so nothing ships wrong today. It becomes real in 3b, which registers warmth and
metabolic needs that read each other, and at a session start where every body joins at once. That is why it is a
SHOULD-FIX and not a BLOCKER. It is still a contract sentence the fold wrote and the code does not keep.

Fix (*unverified*): give the need laws a "found" view in which a joiner's rows are its join's values, for example a
copy of the joiner's draft rows taken before the first need law runs, or the orchestrator's `held` built after stage
2. Then extend the order test to two actors, one of them a joiner on the cadence tick. The probe's two orders must
agree. Plant: `before = store` turns it red.

### N-2. NIT: the member-8 ulp test compares Python rows, not the hashed bytes

`tests/test_bodies_guards.py::test_member_8_hashes_each_body_s_store_values_to_the_last_bit` compares `_rows(...)`,
the row lists before packing. A defect in the packing step, for example `<f` in place of `<d`, would pass this test.
It is caught only by the golden-bytes test, which pins `<QQd` at one value, so a change of width still goes red
there. Together the two tests are sufficient. This is a naming nit only: the test name says "hashes", and the check
stops before the hash.

## Checked and sound

- `period.ticks` is a `float64` count that stays exact far past any cadence. At a full period `float(ticks) * dt_s`
  equals `every * dt_s` bit for bit (10.0 × 0.1 and 10 × 0.1 give the same double). So a body that was present for
  the whole period steps exactly as before the fold, and the golden's tick lines confirm it.
- The field order changed (`period.ticks` sits before the plant inputs, and `held_type`/`held_charged` left), and
  the registry digest moves with it. The golden header moved only in `registry`. No saved format exists yet (step 9),
  so no migration is owed.
- `initial_values` sets the counter to 0, and the first tick counts itself, so a join on the cadence tick is charged
  one tick, as `[10-1]` asserts.
