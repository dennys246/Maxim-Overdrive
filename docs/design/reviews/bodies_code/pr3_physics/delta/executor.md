# Executor delta review: 5b PR (3a), the fold at a581d600

## What I read and ran

Read: `BRIEF.md`, `commit.txt`, the fold's hunks in `body/needs/run.py`, `needs/registry.py`, `needs/initial.py`,
`applier.py::_imagine`, `imagination.py` (`Judged.cells`, `_occupies`, `requests`, `solid_cells`),
`body/stage2.py::room_for`, `walk.py` (`footfalls`, `WalkGrid.build`, `_toward`, `_walkable_points`, `pruned`),
`fields.py`, `topology.py`/`grid.py::name_region` (does a read-only mask reach a writer: no, it is only read), and the
fold's tests in `test_need_run.py`, `test_need_laws.py`, `test_rest_cross_grid.py`, `test_act_validation.py`,
`test_bodies_guards.py`, `test_walk.py`, `test_walk_perf.py`. Also my round-1 report, `fold.md`'s Executor rows, O263,
O266 and the `sem_stimuli.md` §4.1 hunk.

Ran, in `work-executor/` only (venv read-only, `PYTHONDONTWRITEBYTECODE=1`, `simcore` imported from the copy):
- Baseline over the 12 touched test modules, `test_cross_tier.py` included: 683 passed, 14 skipped, 8 xfailed. The
  same modules without `test_cross_tier.py`: 675 passed, 12 skipped, 6 xfailed.
- Six plants, listed below. Each was restored, and `diff -rq` of `src/` and `tests/` against `tree/` is clean.
- One probe, `work-executor/probes/test_probe_joiner_order.py`. It shows the new finding S-1.

## Status of round 1's Executor findings

| Id | Status | Reason (read from the tree) |
|---|---|---|
| B1 a joiner on a cadence tick crashes the tick | fixed | `NeedLaw.step` reads a joiner from the draft (`before = held if actor in found else store`). `test_a_body_is_charged_only_the_ticks_it_lived_of_its_first_period[10-1]` joins on a due tick and goes red with `before = held` (plant A). The crash is gone. But the round-1 note asked for a test of another need's field too, and none was added. That half is still wrong: see new S-1. |
| S1 plant inputs: held or draft untested | fixed | The renamed test hands `held` and the draft different values, and has a joiner. `before = held` turns it red with a KeyError, and `before = store` turns it red on its value (plants A and B). |
| S2 a joiner charged a whole period | fixed | `<need>.period.ticks` counts the ticks the body lived, and `period = ticks * dt`. Plant C (the old `every * dt`) turns the [10-1] and [9-2] cases red. Plant D (no reset of `ticks`) turns 5 red. For a body present all period, `float(ticks) * dt` equals `every * dt` exactly, consistent with the commit's claim that the golden tick lines did not move. |
| S3 refusal before Topology guarded by accident | fixed | The test now compares the five cell members' digests with a world stepped the same ticks without the imagine. Plant E (resolve before `room_for`) turns 4 red, as claimed, and the two item cases are now among them. |
| N1 the coupling's cadence gate can go | fixed | `test_a_coupling_steps_only_on_its_cadence_s_ticks`. Plant F (gate deleted) turns it red. |
| N2 "clears exactly the footfalls" wider than the code | fixed, by narrowing; accepted | The `pruned` docstring and O266 R1 now state that the first leg and the last leg are the motion step's to check, and the motion step replans. That is what the code does. |
| N3 float floor division in the strike gate | fixed | The cell now comes from `round(c * 1e6) // whole_micrometres(dx)`, the rounding `geometry.whole_micrometres` uses. A point at y = 1.5 − ε lands in cell 15. The gate is still a strict red gate on its bar, so no plant can show this. Read only. |
| N4 `held_rows.held_rows` has no caller | fixed | `held_rows.py` and its test are gone, and `held_type` and `held_charged` have left `fields.FIELDS` (O263 R2). Nothing in `src/`, `tests/` or `scripts/` names them. A remaining `held_type` in `item_types.py`'s docstring and in the designs describes PR (4)'s field, so it is not stale. |

## Plants

| Plant | Result |
|---|---|
| A `before = held` | 2 red: `[10-1]` and the plant-input test |
| B `before = store` | 2 red: the plant-input test and `test_a_need_reads_another_need_s_store_as_the_tick_found_it_whatever_the_order` |
| C `period = self.need.every * dt_s` | 2 red: `[10-1]` and `[9-2]` |
| D no `ticks[:] = 0.0` | 5 red: three `[*]` cases, the drain test and the square-wave test |
| E resolve the imagine before `room_for` | 4 red: both item cases and both body cases |
| F coupling cadence gate deleted | 1 red: the new cadence test |

## New findings

### S-1. SHOULD-FIX: a joiner's read of another need's store depends on need order, against §4.1 as the fold rewrote it

**Where:** `src/simcore/core/body/needs/run.py::NeedLaw.step` and `::_step_body`, the line
`reads = {r: (held if r in self.others else store).read(r, actor) ...}` with `held = store` for a joiner.

The fold amended `sem_stimuli.md` §4.1 to say need laws read "other needs' fields and plant inputs at tick start (a
joiner's: at its join), so order changes nothing". The module docstring says the same. For a joiner, the fold reads
other needs' fields from the draft. On a tick where two needs are both due, the need earlier in name order has
already stepped the joiner's store in that draft. So the later need reads the joiner's store after that step, not as
the join set it. Reverse the order and the result moves.

**Reproduced** (`probes/test_probe_joiner_order.py`):
- Setup: two needs, `alpha` and `beta`, each reading the other's `level` and each setting its own `level` to 3.0.
  Both have a 1-tick cadence. Actor 1 is in `held`. Actor 2 is in the draft only: it joined this tick.
- Name order: `beta` sees actor 2's `alpha.level` as 3.0, which is `alpha`'s output.
- Reversed: `alpha` sees actor 2's `beta.level` as 3.0, and `beta` sees 10.0.
- Actor 1 reads 10.0 in both orders, as the contract says.

**Why the fold's tests miss it:**
- `test_a_need_reads_another_need_s_store_...whatever_the_order` has no joiner.
- The joiner tests use one need.
- Round 1's B1 fix note asked for a joiner test "with another need's field read", and none was added.

**Reach:** a body joining on a tick when two needs are due, and the later need reads the earlier one's store. The
shipped registry is empty, so this first bites when 3b registers a second need that reads another. It is not a crash,
and runs stay deterministic. But the contract the fold just wrote, and the "order changes nothing" property, are false
for joiners.

**Fix (unverified):** give the need laws, for a joiner, its rows as they stood before the first need law. One way is
for the orchestrator to hand `held` a view that holds each joiner's rows as step 1 left them (a copy taken before the
need laws run), so `before` is always `held`. Then add a two-need joiner case to the order test.

### N-1. NIT: the joiner tests check the period but never the effector mean's proration

**Where:** `tests/test_need_run.py::test_a_body_is_charged_only_the_ticks_it_lived_of_its_first_period`.

The probe's `linear` law ignores the effector, so the test checks only the store's drain. The "mean over the part of
the period it lived" (`means = sum / period`) is pinned only by the shared `period` variable. If a later edit divides
the means by `every * dt` while it steps the store over `ticks * dt`, joiners' means get diluted again (round 1's S2,
second half) and no test goes red. A `Meter` joiner case asserting `given[...][1]` would close it.

## Fold claims checked and found true

- "before=held turns one case red": true. Plant A turns `[10-1]` red, plus the plant-input test.
- "applying before `room_for` turns four red": true (plant E).
- "deleting the gate turns it red": true (plant F).
- `WalkGrid.build`'s batch: the `ok` slice is laid out as leg, then step, then node, and `reshape(n, size)` matches
  it. With no footfall between nodes (`n == 0`), `ok` is never read, so the case where `points` is empty is safe. The
  perf test's exact count, and the 150 mm case of the leg-mask test, both passed in the baseline.
- `Judged.cells` is read-only. `grid.name_region` only reads it (`np.asarray`, then `_set_cells`), and the success
  cases of the imagine test apply it.
