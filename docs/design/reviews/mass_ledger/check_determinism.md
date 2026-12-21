# Mass ledger, fold check: Determinism and replay

This checks the delta 1 fold, `455f0b3a..4236bde1` (`<scratchpad>/check1/fix.diff`), in a private export of
`4236bde1` (`<scratchpad>/check1/determinism`). Mutations were made in a copy, `<scratchpad>/check1/mut`, then
restored and checked restored with `diff -r` on `src/` and `tests/`. Runs used `PYTHONDONTWRITEBYTECODE=1` and
`PYTHONPATH=src:.` with the mass-ledger venv's interpreter, read-only. This is a check only, not a new round.

## Statuses (reviewer-set)

| Finding | Status | Read from the tree |
|---|---|---|
| X0 (BLOCKER, shared with AD-B1, F1, DP4): the pool refused negative J, so a sub-zero world stopped at its first destruction | **fixed** | See X0 below. |
| X1 (NIT): the registry-flags test checked one direction only | **fixed** | See X1 below. |

### X0

`debris.py` now splits the old check in two. `_mass` requires a finite, non-negative float. `_heat` requires a
finite float of either sign. `DebrisPool` applies `_mass` to kg and `_heat` to J, and `AirFill` does the same. The
docstrings now say "relative to 0 °C (negative below it)".

- **The original reproducer now books.** `<scratchpad>/delta1/probes_det/cold.py` on this tree: at -10 °C the
  2e7 J wall strike books 537.6 kg with air-fill J = -2701.44. On `455f0b3a` it raised `ValueError`.
- **The new test passes on the fix.** `tests/test_destroyed_mass.py::test_a_strike_below_0_c_books_its_negative_heat`
  passes at 0.2 and 0.1 m.
- **The new test can fail.** With `_heat` mutated to also require `v >= 0.0`, both parametrizations go red with the
  original `ValueError` ("a debris pool is one finite float of kg (never negative) ..."), raised from the destroying
  tick. That is the bug itself, not some other error.
- **The test checks more than "no raise".** Its asserts (`pool.total_j < 0`, `fill.j < 0`, both books closed to `REL`)
  also require that the negative heat is booked rather than clamped.
- **The refusals still hold.** The parametrized refusals (now including `inf` J and a negative air-fill kg) pass:
  `tests/test_debris.py`, 16 passed together with the two target tests.

### X1

The test now asserts the reverse direction: `members & {registry names} <= digested`. For cell fields it also asserts
`f.name in checkpoint.fields`, instead of assuming it.

- **M3:** `air_fill` set to `saved=False, digested=False` while its member stays. The test went red. In delta 1 it
  stayed green.
- **M4:** `integrity` dropped from `checkpoint.take`'s `fields`. The test went red. In delta 1 it stayed green.
- **Unmutated:** the test passes.

What is still only name-level is the non-cell slot check (that the `debris` slot exists, not what it carries). I said
so in delta 1, and `test_a_checkpoint_carries_the_pool_and_one_that_lost_it_is_refused` covers it. Not a finding.

## New findings introduced by the fix's diff

None in this lens. The checks were:

- **Digest bytes.** Negative J is written as f64 by `record_member`, the same as positive J. `-0.0` already passed the
  old `>= 0.0` check, so allowing negative values adds no new edge case for the digest's bytes.
- **The `int` refusal.** `type(v) is float` stays on both kg and J, so the u64-versus-f64 guard is intact.
- **Determinism and replay.** The fix changes no booking arithmetic or order. Non-cold digests and replays are as
  they were at `455f0b3a`, apart from the three known golden failures, which are not re-reported.
- **The new `Simulation.restore` case in `test_debris.py`** (a pool one row short, refused with "rows, got") exercises
  `checked` through the restore path. It is correct and adds no state.
