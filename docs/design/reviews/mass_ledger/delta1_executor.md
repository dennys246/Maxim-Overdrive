# Mass ledger, delta 1: Executor

Diff reviewed: `dfc76eea..455f0b3a` (`<scratchpad>/delta1/fold.diff`), the fold's code and tests only. Export:
`<scratchpad>/delta1/executor` (a `git archive` of `455f0b3a`), run with the mass-ledger worktree's venv,
`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:.`; `import simcore` resolved to the export's `src/`. Every mutation was
applied by a script that asserts the file is restored byte for byte, and the touched files were grepped afterwards
for each mutation's text (none left). Date: 2026-12-19.

## Baseline

- Touched modules (`test_debris`, `test_destroyed_mass`, `test_determinism`, `test_laws`, `test_ownership`,
  `test_tick_digest`, `test_checkpoint`), `-n 8`: 363 passed, 1 skipped, 1 failed. The one failure is
  `test_tick_digest.py::test_the_digest_of_one_tick_is_its_golden_bytes`, the known raw-1 golden (O251).
- Full suite (run as part of mutation D below, with `checked` dropped at the grid): 11 failed, 7520 passed. All 11
  are the three known goldens plus the export's own artefacts (no `.git`: `test_validation` x2, `test_lint_ids`,
  `test_lint_standards` marker exemption, `test_records` runs alone, `test_tooling_config` x3). That mutation adds no
  failure of its own; see NIT 1.

## Fold status of my lens's round-1 findings

Set in the export's `docs/design/reviews/mass_ledger/round1_fold.md` too.

| Finding | Status | Evidence |
|---|---|---|
| Executor SF (shared with A-N1, W6): `MaterialGrid.debris`'s read gate untested and checks `debris_pool` only | fixed | The property now requires both fields. Dropping `require_read("debris_pool")`: `test_a_law_reads_and_writes_only_what_it_declares[debris]` red (1 failed, 61 passed). Dropping `require_read("air_fill")`: `test_reading_the_debris_takes_both_its_fields` red (1 failed, 61 passed). Each check now has its own test that goes red without it. |
| Executor N1: rollback test lacks a precondition | fixed | `test_a_rolled_back_tick_books_nothing` watches `MaterialGrid.destroy`. With the tick-5 strike's energy cut to 1 J, the test fails with `RuntimeError: the strike destroyed nothing: the test can't reach its bar`, not a silent pass. Round 1's M4 (the rollback keeps the debris) still turns it red. |
| Executor N2: the commit message undercounts the guard proofs | open | The fix lives in the fold commit's message, which is not in my export (no `.git`; I was told not to touch a repository), so I can't read it from the tree. The counts the fold table quotes (13 cases plus the checkpoint test; 7 heat cases) match what I measured in round 1. To close it, the caller can run `git log -1 --format=%B 455f0b3a` and check those two numbers. |

The fold also added tests for findings from other lenses. I tried breaking each one. This only confirms that the
tests can fail; their owners still set the statuses:

- D3 (`tests/test_determinism.py::digest` now hashes `grid.debris`): I added a term that depends on the hash seed
  (`+ float(hash("plant") % 1000)`) to `booked`'s air-fill J. `test_runs_in_processes_with_different_hash_seeds_agree`
  went red at 0.2 and 0.1 m. With the same plant and the new `h.update(repr(g.debris)...)` line removed, both cases
  passed. So that line is what catches it.
- Determinism N2 (`test_every_digested_registry_field_is_a_member_and_every_saved_one_a_checkpoints`): it goes red
  when the `debris_pool` member is dropped, when the `air_fill` member is dropped, and when the test's slot map points
  at a checkpoint field that doesn't exist.
- A-N4/W7 (`test_a_pool_that_cant_be_one_is_refused`): I removed each clause in turn. Each of `type(v) is float`
  (the `int` and `fill-int` cases), `isfinite` (`fill-inf`), `>= 0.0` (`negative`), the length check (`ragged`),
  `AirFill.__post_init__` (`fill-int`, `fill-inf`) and `checked` (`wrong-table`) turns at least one case red. The
  `nan` case never goes red on its own (NIT 2).

## New findings

Counts: BLOCKER 0, SHOULD-FIX 0, NIT 2.

### NIT 1: no test reaches the call to `checked` in `MaterialGrid.__init__`

Location: `src/simcore/core/grid.py::MaterialGrid.__init__`, the line `debris = checked(debris, materials)`.

The fold table says "`debris.checked` refuses a pool not of the grid's table". The only test of that claim,
`test_a_pool_that_cant_be_one_is_refused[wrong-table]`, calls `checked` directly. I replaced the grid's call with
`pass` and ran the full suite: nothing new went red (11 failed, all from the baseline above). The line is covered,
so diff_cover won't flag it, but no test fails without it.

Failure scenario: a refactor of the constructor (6.0b must split `grid.py`, A-N3) drops or moves the call, and a grid
then accepts a pool with too few or too many rows. The damage is limited. I probed a restore with a pool one row short
and one row long. The shipped code refuses both with "a debris pool for this table has 6 rows, got 5/7". With
`checked` removed, `Simulation.restore` still refuses both through the digest comparison ("does not match its
digests"). So today the loss is the clear error message and the refusal at construction. The risk is a future caller
that builds a grid without going through a checkpoint's digests, such as step 9's save loader.

Proposed fix, *unverified*: a `wrong-table` style case that builds a `MaterialGrid` (or restores a checkpoint) with a
pool of the wrong length and matches "rows, got".

### NIT 2: the `nan` case of `test_a_pool_that_cant_be_one_is_refused` doesn't test the clause it targets

Location: `tests/test_debris.py::test_a_pool_that_cant_be_one_is_refused[nan]`.

NaN is refused by `v >= 0.0` as well as by `math.isfinite`, so dropping `isfinite` leaves the `nan` case green. In the
pool, `isfinite` is held only through the helper `_amount`, which `AirFill`'s `fill-inf` case reaches. Failure
scenario: someone gives `DebrisPool` its own checks instead of the shared `_amount` and leaves out `isfinite`. A pool
of `+inf` is then accepted, because no pool case sends infinity. Proposed fix, *unverified*: use
`DebrisPool((float("inf"),), (0.0,))` in place of, or beside, the `nan` row.

## What I checked and found sound

- `test_reading_the_debris_takes_both_its_fields`: `_run` narrows the gate to the declared reads (`physics._run_as`).
  The negative half raises `'air_fill'`, and the positive half proves that declaring both is enough.
- The rollback test's wrapper (`watched`) intercepts `topology.apply`, which calls `grid.destroy(request.mask)`
  through attribute lookup. My first try at breaking the precondition (making `destroy` return 0) was caught earlier,
  by the loads-versus-Topology count check ("the loads reported 28 destroyed cells, but Topology destroyed 0"). The
  precondition itself fires only when the strike really destroys nothing (the 1 J probe above).
- `MaterialGrid`'s `debris` is now required, so forgetting it is a `TypeError`. All four construction sites in the
  tests pass `debris=g.debris`, and `empty` passes `nothing_destroyed(materials)`.
- `_amount`'s rule `type(v) is float` matches what `booked` produces (`float(...)`; Python float sums), so no shipped
  path builds a pool the checks refuse. A future loader that reads numpy or JSON ints must convert them first. That is
  what the rule intends, not a defect.
- I didn't check the `test_destroyed_mass.py` comment's numbers (4.8e-16, 1.9e-11, 19x / 2.43x / 2.65x). They are
  Physics's.
