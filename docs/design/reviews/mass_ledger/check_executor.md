# Mass ledger, fold check: Executor

Checked the fix's diff (`455f0b3a..4236bde1`, `<scratchpad>/check1/fix.diff`) in my own export
(`<scratchpad>/check1/executor`), run with the mass-ledger venv and `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:.`.
Every mutation below was applied by a script that restores the file and asserts it is byte-identical afterwards; the
files were grepped for each mutation's text afterwards (none left).

Baseline: `test_debris`, `test_destroyed_mass`, `test_tick_digest`, `test_laws`: 105 passed, 1 skipped, 1 failed. The
failure is the known raw-1 golden bytes test (O251).

## Status lines

| Finding | Status | Evidence |
|---|---|---|
| Delta 1 NIT 1: no test reaches the grid's call to `checked` | fixed | `test_a_checkpoint_carries_the_pool_and_one_that_lost_it_is_refused` now restores a pool one row short and expects "rows, got". With `checked(...)` replaced by `pass` in `MaterialGrid.__init__`, that test goes red (1 failed, 12 passed). Without the check, the restore would be refused by the digest comparison instead, whose message doesn't match. So the test holds the grid's own check. |
| Delta 1 NIT 2: no inf case for the pool | fixed | The new `inf` case puts infinite J in the pool. With `isfinite` dropped from `_heat`, the `inf` and `fill-inf` cases go red. The `nan` case still targets no clause of its own (`_mass`'s `>= 0` refuses NaN too), but the new `inf` case covers what NIT 2 asked for. |
| Round 1 N2: guard-proof counts in the commit message | fixed, on the author's quote | I still can't read the message: there is no `.git` and I may not touch a repo. The quote (lines 39–41 of `455f0b3a`: 13 cases, not 12; 7 heat cases, not 6) matches my round-1 measurement. The checkpoint test is the 14th red case, and the round-1 fold row records it. I accept the quote. If the owner wants this confirmed first-hand, a reader with git can run `git log -1 --format=%B 455f0b3a`. |

`delta1_fold.md` quotes my earlier statuses correctly (rows for SF, N1, N2 and the D3 and Determinism N2
corroborations).

## The fix's new and changed tests can fail

| Mutation | Result |
|---|---|
| `_heat` refuses negative J again (X0 undone) | `test_a_strike_below_0_c_books_its_negative_heat[0.2, 0.1]` red |
| `_mass` without `>= 0.0` | `negative` and `fill-negative` red |
| The pool's kg checked with `_heat` (mass allowed negative) | `negative` red |
| `_heat` without `isfinite` | `inf` and `fill-inf` red |
| The grid's `checked` call removed | the checkpoint test red, on its new short-pool restore |
| Registry `air_fill` marked not digested | `test_every_digested_..._a_checkpoints` red. With the new reverse assertion (`members & FIELDS <= digested`) removed as well, it passes, so that assertion is what catches it. |
| `checkpoint.take` leaves out `integrity` | the same test red. With the old last line (`f.name in cells or ...`) put back, it passes, so the new `in checkpoint.fields` form is what catches it. |

The below-0 °C test checks its precondition with `_require_destroyed`, so it can't pass without destroying anything.

## New findings

None. I found no defect introduced by the fix's diff. The change to signed J only widens what the pool and the air
fill accept for heat. Nothing in `src/` outside `debris.py` reads `.j` or `total_j` with a sign assumption (grep).
The 1.9e-8 comment in `test_destroyed_mass.py` is Physics's to check.
