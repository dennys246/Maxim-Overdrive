# Mass ledger, round 1: Determinism and replay

Commit reviewed: `dfc76eea` (`git diff origin/main...dfc76eea`, branch `phase1/mass-ledger`, commits `9f3bce62`,
`d457173a`, `dfc76eea`). Date: 2026-12-19. Lens: Determinism and replay (`docs/code_review.md`). Reader ran in a
private export of the commit (`<scratchpad>/review/determinism`, `simcore` imported from the export's `src/`); every
mutation below was restored and checked restored with `diff -q`.

## Summary

| Severity | Count |
|---|---|
| BLOCKER | 1 (acknowledged in the commit; open until the 5b merge) |
| SHOULD-FIX | 3 |
| NIT | 2 |

The new state is in the digest, keyed correctly, rolled back with a failed tick, carried by checkpoints, and booked
in a deterministic order. The digest break is real and is the one the commit names, but the scheme tag still says
`sha256/raw-1` (and §9 now lists the new members under `raw-2`), and two guards that should see the pool can't.

## Findings

### D1. BLOCKER (acknowledged, open): the digest's content changed under an unchanged scheme tag

`src/simcore/core/tick_digest.py::SCHEME` is still `"sha256/raw-1"`, while `StateDigest.rest` now adds the members
`debris_pool` and `air_fill` to every tick (an empty pool is still a member, so every tick digest moves, destruction or
not). Failure scenario: a tick digest labelled `sha256/raw-1` from main and one from this branch, for the same scene,
log and spacing, differ; a reader that compares by scheme tag (the intent log header's `tick_digest` slot,
`Simulation.identity`'s `"tick_digest": SCHEME`) can't tell the two layouts apart. Today the registry digest in the
header masks it (replay refuses on `registry` before any digest is compared, observed below), but that is incidental:
the scheme tag is the version of record (`sim_core.md` §9, "versioned in the header"; CLAUDE.md, "Every format is
versioned").

The commit says so itself ("Not handed over ... No prepush PASS is claimed"), and O251 schedules the fix: merge 5b's
code, take the scheme after `raw-2`, re-record the replay golden on CI's Linux image. Status: open; it blocks hand-off,
not this WIP commit. Proposed fix (*unverified*, it needs 5b's tree): bump `SCHEME` to the version after 5b's in the
same commit as the members, update `TickReport`'s docstring (`simcore/core/simulation.py::TickReport`, which names
`sha256/raw-1`), and re-record the three goldens below.

Observed red on this commit (ran `tests/test_tick_digest.py tests/test_checkpoint.py tests/test_debris.py
tests/test_determinism.py tests/test_replay.py tests/test_intent_log.py tests/test_fields.py
tests/test_destroyed_mass.py tests/test_simulation.py`, `-n 8`): 3 failed, 389 passed, 1 skipped (the 0.1 m
property, tier variable). The three are exactly the ones the commit names:
`test_tick_digest.py::test_the_digest_of_one_tick_is_its_golden_bytes`,
`test_replay.py::test_the_committed_golden_replays_digest_for_digest_where_its_bits_match` (`Refused: the replay's
world is not the log's: registry`) and `test_intent_log.py::test_each_golden_line_is_what_the_writer_writes_and_reads_back[intent_log_header.json]`
(the registry digest moved). I did not run the whole suite, so the claim "three tests fail" is verified for these
modules only.

### D2. SHOULD-FIX: `sim_core.md` §9 lists the new members under scheme `raw-2 (5b)`, which O251 says they are not in

`docs/design/sim_core.md` §9 opens "Scheme `sha256/raw-2` (5b)" and this branch adds `debris_pool` and `air_fill` to
its member 4. O236 and O251 rule that the ledger "takes the digest scheme after 5b's `raw-2`". Failure scenario: 5b's
code is built against §9 as its owner; if 5b merges after reading this text (or the merge takes this branch's §9),
5b's `raw-2` either must include members that don't exist on its branch, or §9's `raw-2` no longer describes the
`raw-2` that shipped, so a `raw-2` digest has two layouts on paper. One owner per contract: the version line and the
member list must agree. Proposed fix (*unverified*): when the merge takes 5b's code, §9's heading names the next scheme
(`raw-3`) and §12 records the break; until then, mark the two members as the next scheme's in the list.

Also in the §9 edit: "then, per member in order, its name" lost "in order". The order is still stated by "Members, in
order:" below, so nothing is lost in contract; noted only so a later budget cut doesn't take that one too.

### D3. SHOULD-FIX: the cross-hash-seed and two-runs tests can't see the debris pool

`tests/test_determinism.py::digest` (used by `test_two_runs_are_bit_identical` and
`test_runs_in_processes_with_different_hash_seeds_agree`, the guards CLAUDE.md cites for determinism) hashes the four
cell arrays, regions, sources, the clock and the frame, not `grid.debris`. Its scenario does destroy cells (a fire and
a 2e7 J strike on the wall), so the pool is non-zero there, but unseen. Failure scenario: a booking that depends on
iteration order of a set or dict keyed by name (a later refactor of `debris.booked` to iterate materials by name, say)
gives different pool bits in processes with different `PYTHONHASHSEED`; both tests stay green.

Proved: I planted a seed-dependent term in `simcore/core/debris.py::booked` (`+ (hash('debris') % 7)` on the air fill's
J). `-k "hash_seeds or bit_identical"`: 4 passed (blind). The static scan would flag a literal `hash()` call, but not a
set-order dependence, which is what the dynamic test exists for. Proposed fix (*verified*): add
`h.update(repr(g.debris).encode())` to `digest`; with the plant, `test_runs_in_processes_with_different_hash_seeds_agree`
went red at 0.2 and 0.1 m; with the plant removed, both tests pass. (Hashing the last `TickReport.digest` instead
would cover every member at once; not run.)

### D4. SHOULD-FIX: the replay session never destroys anything, so the replay golden will never hold a non-zero pool

`tests/_log.py::session` (the scripted session the committed replay golden and every bar-4 replay test use): its strike
(5e5 J, `wall_end`, tick 3) destroys no cell. Measured: stepping `start()` through the 14 ticks of `session()`, the
pool's `total_kg` stays 0.0 at every tick. Failure scenario: when the golden is re-recorded at the next scheme (D1),
its `debris_pool` and `air_fill` members are the empty pool on every tick, so the committed fixture, which is the only
check of the digest's bytes across machines and of a log against a later build ("the bug report, the regression test"),
never exercises a booking; a change to how `destroy` books (summation order, the row layout, the air fill's term) moves
no golden digest. In-process the pool is covered: `test_checkpoint.py::test_a_restore_matches_the_live_run_on_every_tick_after_it`
restores after the tick-11 strike, and `test_debris.py` books by hand. Proposed fix (*unverified*): when the golden is
re-recorded for D1, give the session a strike that destroys cells (the determinism scene's 2e7 J, or a larger energy
on `wall_end`), and assert in a test that the recorded run's pool is non-zero, so the precondition can't silently lapse.
Trigger: the re-record in D1.

### N1. NIT: `MaterialGrid.__init__` defaults `debris` to an empty pool

`src/simcore/core/grid.py::MaterialGrid.__init__` takes `debris: Debris | None = None` and substitutes an empty pool,
while `CellStore.__init__` makes it a required keyword. Failure scenario: a future path that rebuilds a grid from a
mid-run state and forgets `debris=` silently zeroes the pool. For `Simulation.restore` the member check refuses it (see
below), so determinism holds today; a path that doesn't go through `restore` (a step-9 loader that builds a grid first,
a tool) would not be refused. Proposed fix (*unverified*): only `MaterialGrid.empty` supplies the empty pool, and
`__init__` requires the keyword (CLAUDE.md, "Push invariants into types").

### N2. NIT: no test ties the registry's `digested` and `saved` flags to the digest members and the checkpoint

`src/simcore/core/fields.py` marks `debris_pool` and `air_fill` saved and digested, but nothing checks that a
non-reserved digested field is a member of `StateDigest` or that a saved one is a `Checkpoint` field; both are wired by
hand (as `regions` was). Checked by probe: the members of a fresh simulation are `material, original_material,
integrity, temperature, region_id, sources, source_exposure, regions, debris_pool, air_fill, records, pilots`, and every
non-reserved digested field is among them, so the flags and the code agree today. Pre-existing; the branch adds two
more hand-wired entries. Proposed fix (*unverified*): one test comparing the registry's digested set with
`StateDigest.members()` names, and its saved non-cell set with `Checkpoint`'s fields.

## What was checked and found sound

- **In the digest, keyed right.** `StateDigest.rest` refreshes `debris_pool` and `air_fill` on
  `grid.field_version(...)`, which for the tables (`grid.py::_TABLES`) is `(rollbacks, topology_version)`. The pool
  changes only in `MaterialGrid.destroy`, only when `n > 0`, and then sets `_edited`, which `as_writer`'s `finally`
  turns into a topology version bump even if the batch raises; `destroy` requires the editor gate, so it is always
  inside a Topology block. So the key moves whenever the pool does. Proved: with both keys pinned to a constant `0`,
  9 tests failed (7 beyond the two pre-existing digest goldens), among them
  `test_checkpoint.py::test_a_restore_matches_the_live_run_on_every_tick_after_it[11-*]`/`[12-*]` and
  `test_debris.py::test_a_checkpoint_carries_the_pool_and_one_that_lost_it_is_refused`.
- **Member order.** Members are inserted at construction in `rest`'s order: cell fields, sources, source_exposure,
  regions, debris_pool, air_fill, then records, pilots; this matches §9's list. `PER_TICK` is unchanged, so both new
  members are carried by checkpoints and compared at restore (`Simulation._state_members`).
- **Rolled back with a failed tick, and the retry reproduces.** `_Saved` carries the pool by reference (frozen values),
  `_roll_back` restores it, and `_rollbacks += 1` moves its key, so `rest` rehashes after the rollback. Beyond the
  branch's own test (which compares the pool only), I ran a probe: 4 ticks, a tick-5 wall strike whose
  `Physics.run` raises once, then the same record retried, against an uninterrupted run; for 7 ticks the
  `TickReport.digest` and `work` are equal tick by tick and the pools equal. With `_roll_back` mutated to keep the
  booked pool, the probe went red (`537.6 kg` left after the rollback). The probe is not in the tree; the branch's
  `test_a_rolled_back_tick_books_nothing` covers the pool but not the retried digest or work counters. Consider
  folding the probe in (it is cheap: 0.7 s).
- **Checkpoints.** `checkpoint.py::take` reads `grid.debris` at rest; `Checkpoint.world` passes it to the new grid;
  `Simulation.restore` hashes the restored state and refuses on any member mismatch. The branch's test refuses a
  checkpoint with the pool zeroed and one with the air fill zeroed; any change to the floats (`-0.0`, NaN, a row
  added) changes the member bytes. A checkpoint is in memory only, so there is no save format to version yet (step 9
  serializes it, O113; its loader must check the pool's length against the material table, since a forged checkpoint
  whose members match a wrong-length pool would make every later destroying tick raise in `booked`'s
  `zip(strict=True)`).
- **Deterministic booking order.** `material[hit]` and `temperature[hit]` are boolean-mask gathers in C order;
  `np.bincount` (with and without weights) accumulates in array order; `temps.sum()` is numpy's pairwise sum over a
  fixed length and dtype; the pool's rows are by material id (`range(n)`), never by a set or a name. Several
  destructions in one tick book in Topology's request order, which follows the records' key order. No `hash()`, clock or
  RNG is added; the static scan passes.
- **No live call in a replay, no wall-clock path.** The pool is derived state, written only by Topology in the step's
  window; replay re-runs `Simulation.step`, so nothing new crosses from outside the log.
- **Work counters.** The new members' bytes are counted in `digest_bytes_hashed`; the restore and retry comparisons of
  `work` above are equal tick by tick.
- **Material-table coupling.** The pool's row count is `max(materials.by_id) + 1`, so adding a material changes the
  member's shape and every tick digest even with no destruction. That is consistent with the documents' identity in
  the log header (a different table is already a different world); noted, not a finding.
