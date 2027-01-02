# Trust boundary, delta: the split's fold (7c41961d)

## Status

| Finding | Status | Reason |
|---|---|---|
| N1 (NIT): the clash and cap rules had copies in `imagination.judge` and `MaterialGrid.paint` | fixed | I read the tree. `regions.taken` (the clash under `entity_key`) and `regions.full` (`len >= MAX_REGION_ID`) are now the only places the rules live. `new_row` calls both. `judge` calls both before the window and keeps its own pinned wording ("something called … already exists"). `paint`'s pre-check is gone (grid.py:345 on base), and `paint` now reaches the rule only through `_new_region` → `new_row`. Mutating either function turns both routes red together (M1, M2 below). So `judge` and Topology can no longer disagree, and the tick-abort hazard N1 described is closed. |

## What I checked and ran

All of this ran in my copy, `review_delta/trust_copy`. `simcore.__file__` pointed into the copy, and I used
`PYTHONDONTWRITEBYTECODE=1`. Every mutation was restored afterwards. `diff -r` against the export shows only pytest's
`.hypothesis` directory.

- **Baseline.** I ran `test_validation`, `test_imagination`, `test_ownership`, `test_scene_v1` and
  `test_act_validation`: 929 passed, 1 skipped, 5 xfailed, 2 failed. Both failures are `test_every_shipped_*`, which
  call `git ls-files` and fail because the export is not a git repository.
- **The moved logic.** `new_row` still checks in the same order: `REGION_NAME.convert`, then `taken`, then `full`. It
  uses the same codes (`NAME_TAKEN`, `OUT_OF_RANGE`) and the same messages. The id is still `len + 1`. `len >= MAX` is
  the same test as the old `len + 1 > MAX`.
- **Does an untrusted route now reach `paint` differently?**
  - Before the fold, `paint` checked the clash first. Now `paint` checks the footprint first, then `_require_edit`, then
    the material lookup, and only then the clash (via `_new_region`).
  - On shipped routes this changes nothing. `Scene.build` refuses unknown materials (`UNKNOWN_MATERIAL`) before its
    window opens, and it always passes a footprint for a named primitive. `imagine` sends `Paint` without a region and
    judges its materials in stage 2.
  - A name that is taken still refuses before any row is added, because `new_row` raises before `_new_region` writes to
    `self._regions`.
- **One message changed, the code did not.** On the paint route (scene build and code), a name that only normalises to
  an existing one now reads "region 'Crate' already exists (as 'crate')"; before the fold it had no "(as …)" part. An
  exact duplicate reads as before. Scene refusals come from launch-time data, not the client, and nothing pins the old
  string. So this is not a finding, but the commit message doesn't mention it.
- **The `imagine` route within one tick.** `applier._imagine` judges a record and then resolves it before the next
  record is judged. So two records in one tick named "Box" and "box", or two records arriving when one id is left, are
  judged against the updated table. The second one is refused in stage 2, not inside the window. This is unchanged by
  the fold.
- **Mutations.** Each ran over the five modules above.

| Mutation | Tests that went red (beyond the 2 export failures) |
|---|---|
| M1: `full` off by one (`>`) | `test_ownership::test_a_world_out_of_region_ids_refuses_another_region` and `test_imagination::test_a_full_region_table_refuses_the_imagine_and_keeps_the_ticks_other_records`, together |
| M2: `taken` compares raw names | 15 tests across `test_validation` (paint, `name_region`, `imagine` and the new tests) and `test_act_validation::test_region_names_that_maxim_would_confuse_are_refused` (the scene-build route) |
| M3: `judge`'s clash check disabled | `test_validation::test_an_imagined_object_named_like_an_existing_region…` (6 cases), `test_imagination::test_the_world_refuses_impossible_objects[*-already exists]`, `test_stage_1_reads_no_world_and_stage_2_judges_against_the_world_now` |
| M4: `judge`'s cap check disabled | `test_imagination::test_a_full_region_table_refuses_the_imagine_and_keeps_the_ticks_other_records` |
| M5: `new_row`'s cap check disabled | `test_ownership::test_a_world_out_of_region_ids_refuses_another_region` |
| M6: "(as …)" dropped from the message | the new paint test, `test_name_region_itself_refuses_a_name_maxim_would_confuse` (both spacings) |
| M7: `paint` writes its cells, then calls `_new_region` | **none** (7 targeted tests passed); see N1 below |

So the commit message's guard claims for `taken` and `full` hold, and every rejection path still has a test on every
route. The scene route's test checks only the "already exists" text, not the code, but the scene route shares `new_row`
with the code route, where the new test does check the code.

## New findings

### BLOCKER
None.

### SHOULD-FIX
None.

### NIT

**N1 (NIT): the new test doesn't guard the ordering its name claims.** Location:
`tests/test_validation.py::test_a_paint_naming_a_taken_region_is_refused_before_anything_changes`.

- **Defect.** The commit message and fold table say "`_new_region` refuses before any cell or row is written, now
  tested". The test's docstring says the refusal "still comes before any cell or row is written". But the test lets the
  `Refused` escape the `constructing(g)` window, and the window rolls back whole on an exception (`window.py`, "commits
  whole or rolls back"). So the test sees the same result whether `paint` refuses before writing or after.
- **Evidence (M7).** I moved `paint`'s `_set_cells` ahead of `_new_region`. The test and the 6 other "refused before
  painting" tests stayed green. A probe that catches the `Refused` inside the window and compares `g.material` there
  printed "cells changed inside window: True" under the mutation and "False" on the fold.
- **Failure scenario.** A later edit reorders `paint`, or adds a writer before the name check. Today every shipped
  caller lets the refusal abort its window, so nothing leaks. But a future caller that catches a `Refused` inside the
  window and goes on (a batch that skips a bad request, say) would commit half a paint, and no test would catch it. The
  fold's claim to have tested this is overstated, though not false about today's behaviour.
- **Proposed fix (*verified* with the probe, under the fold and under M7).** In the new test, catch the refusal inside
  the window and check the state before the window closes:

  ```python
  with constructing(g):
      with pytest.raises(...):
          paint(...)
      assert material and owners unchanged
  ```

  Or reword the docstring and the fold table to "nothing changes (the window rolls back)". The first fix makes the claim
  true; the second makes it accurate.

## Counts
Round 1's N1 is fixed. New findings: BLOCKER 0, SHOULD-FIX 0, NIT 1.
