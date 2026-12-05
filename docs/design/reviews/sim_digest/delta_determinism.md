# Step 6a, delta round: Determinism and replay

Reviewer: Determinism and replay lens. Diff: `git diff 53f351e 9d614ef` (the round-1 fold only). Scope: the status of
round-1 findings D1–D4, read from the tree at `9d614ef`, and new defects in the fold's diff: `Simulation.checkpoint`
hashing its members in a fresh `StateDigest`, `Checkpoint.frame` and `Checkpoint.check`, the shared region cache
(`CellStore.regions`, `_frozen`), member 4's `solid` column, and `array_member` hashing the buffer. Probes ran on an
archive of `9d614ef` outside the worktree (`<tmp>/dlt-det`, probes `d1.py`–`d3.py`); plants ran on separate archives.
Nothing in the worktree was edited except this file.

## Round-1 findings

| Finding | Status | Evidence |
|---|---|---|
| D1 (SHOULD-FIX), a restore after a publication that raised gave its first frame the wrong cells | fixed | `Checkpoint.frame` carries the last published `Frame`; `_adopt` republishes it. Rerun of the round-1 probe (raising `_feed.publish` at tick 11, the strike): `A first frame (seq/tick/time, cells, regions) = (True, True, True) same object: True`; ticks 12–16 then match on digest, work, frame and region consistency (`A later: ([], True)`). The new test `test_a_restore_after_a_publication_that_raised_republishes_the_frame_the_run_showed` goes red when `restore` rebuilds the frame from the checkpoint's cells (plant a: `assert ... is Frame(...)` fails). The false comment on `frame_tick` is gone. |
| D2 (NIT), no test restores right after a rolled-back tick or a raising publication | open (half) | The raising-publication half is covered by the D1 test. The fold note says "rollback restores were already matched"; no test in the tree restores from a simulation whose last tick rolled back (`grep restore tests/` finds only `test_checkpoint.py` and the place test in `test_tick_digest.py`, neither rolls back). My probes pass today (below), so this stays a NIT with its original trigger: a change to `StateDigest.rest` or to how `field_version` keys rollbacks. |
| D3 (NIT), `restore` didn't check what no member hashes | fixed | `Checkpoint.check` refuses a tick below 1, a frame tick outside `0..tick-1`, an exposure start outside `1..tick`, a live `since` after the tick, sources that aren't the live values, and region ids that aren't `1..n` in naming order; `test_a_checkpoint_whose_parts_disagree_is_refused` holds six cases. What remains unchecked is recorded as DD2, under D3's own trigger. |
| D4 (NIT), the checkpoint doesn't carry the law tuple | deferred | Listed under "Open items" with owner 6c's log header or step 9's save, whichever reads a checkpoint back first. That is the trigger I gave; I accept it. |

## New findings

### DD1. SHOULD-FIX: after `imagination.place` between ticks, a restore's work counters differ from the live run's on the next ticks, and the code says the opposite

`src/simcore/core/simulation.py::Simulation.checkpoint`, `src/simcore/core/checkpoint.py::Checkpoint` (docstring),
`docs/design/sim_core.md` §9 ("so a replay hashes the live run's bytes"),
`tests/test_tick_digest.py::test_a_region_named_between_ticks_moves_the_regions_member_and_still_restores`.

**The defect.** `checkpoint()` now hashes its members fresh, and its docstring gives `imagination.place`'s window as
the reason. So a checkpoint taken after a `place` is accepted by `restore`. At `bbe21d3` the same sequence was refused
loudly (`ValueError the checkpoint's state does not match its digests`, rerun on the round-1 archive). But the live run
and the restore don't count the same work afterward. `place` moved `field_version` for the fields it painted and the
topology version. The live run's `StateDigest` and its physics caches are still keyed on the old versions, so its next
tick rehashes those members and rebuilds those caches, and counts both. The restored run hashed and warmed everything
at rest in `_adopt`, which is counted in no tick, so it counts neither. Digests and frames still agree. Work
counters, which bar 6 holds equal between a replay and the live run, do not.

**Failure scenario (probe `d2.py`, run).** Run the checkpoint test's records to tick `at`, `place` the test's 0.4 m
wood box at (2.4, 2.4, 0), `checkpoint()`, `restore`, then run both to tick 16:

```
place after tick 1 -> [(2, True, {'stable_dt_evaluations': (1, 0), 'rebuilds': ((('heat/deposit', 2), ('heat/face_conductances', 1)), (('heat/deposit', 2),)), 'digest_bytes_hashed': (19314, 972)})]
place after tick 3 -> [(4, True, {'digest_bytes_hashed': (19224, 882)}), (5, True, {'stable_dt_evaluations': (1, 0), 'rebuilds': ((('heat/deposit', 1), ('heat/face_conductances', 1)), ())})]
place after tick 4 -> [(5, True, {..., 'digest_bytes_hashed': (37224, 18882)})]
place after tick 9 -> [(10, True, {..., 'digest_bytes_hashed': (37224, 18882)})]
place after tick 12 -> [(13, True, {'digest_bytes_hashed': (19224, 882)}), (15, True, {'stable_dt_evaluations': (1, 0), ...})]
```

(`True` is digest equality; the dict is live versus restored.) Frames and region consistency match in every case.

**How bad.** `place` has no caller in `src/` on the shipped path. It is reached only from tests until 6b makes
`imagine` an intent, and a replay from the log can't reproduce a `place` anyway. So nothing ships broken. The
problem is that the fold swapped a loud refusal for a silent divergence and documented the case as supported. The
`Checkpoint` docstring says "the same digests, work counters and frames". `checkpoint()`'s docstring names `place` as
the case it handles. The E2 test asserts the restore is accepted and stops there. §9 says a replay hashes the live
run's bytes. Step 9 or 6c, reading these, would assume work equality holds across a between-tick write.

**Fix (unverified).** Either (a) name it: one sentence in `Simulation.checkpoint` and the `Checkpoint` docstring, and
§9 or a known gap, saying that a checkpoint after a between-tick write restores digests and frames but not the next
tick's work counters (the live run counts that write's rehash and rebuilds on its next tick, the restore counts none
of them), removed with the `TEMPORARY(phase1/sim-clock)` window in `imagination.py`, and extend the E2 test to assert
the divergence, so it flips when 6b lands. Or (b) have `checkpoint()` refuse when its fresh members differ from
`_state_members()` (a write outside a tick), which brings back round 1's loud refusal one step earlier and drops E2's
"still restores". The raising-publication reason in the docstring doesn't need fresh members: there the live digest is
already current (D1 probe: later work equal).

### DD2. NIT: `Checkpoint.check` doesn't hold the frame to the state's geometry, and the frame is new payload for step 9's save

`src/simcore/core/checkpoint.py::Checkpoint.check`

`check` compares `frame.tick` with `tick`, but not `frame.cells.dx_m` or `shape` with the checkpoint's `dx_m` or
`shape`. It also doesn't check that `frame.sequence` is at least 0 and consistent with `frame.tick` (frame 0 at tick
0). A checkpoint can only be made by `take` today, so this can't happen on the shipped path. Once a save is read back,
a hand-edited or mismatched frame would be republished as the restored run's first frame, and the next published
sequence would follow from it. The frame's arrays are also separate from the state's whenever a publication raised
(D1's case), so step 9's save has to write them separately or the D1 fix is lost on disk. Trigger: step 9's loader,
the same trigger as D3.

## Sweeps rerun at `9d614ef` (probe `d1.py`)

- **Restore at every tick 0–15, at 0.2 m and 0.1 m.** Each later tick to 16 is compared on digest, `WorkCounters`,
  the frame (sequence, tick, `time_s`, every field, region table and each region's cells), each frame's region
  consistency (below) and whether the restored feed's (sequence, tick) is monotonic. `C dx 0.2 mismatches: []`,
  `C dx 0.1 mismatches: []`.
- **Rollback sweep.** `SourceExposure.end_tick` raising inside the window after the records applied, at ticks 2, 7, 8,
  11 and 15, and `HeatLaw.step` raising at physics ticks 5 and 10. Each time, restore from the rolled-back simulation
  and compare it to an uninterrupted run to tick 16 on the same checks. All seven: `([], True)`.

## Claims checked true

- **The fresh digest and the live digest agree wherever no write happens outside a tick.** After a raising publication
  the live digest has already been updated (`_tick_digest` runs before `_publish`). After a rollback, `step` calls
  `self._digest.rest(...)`. In both cases fresh members equal `_state_members()`, and the work counters that follow
  match (sweeps above). Hashing in a separate `StateDigest` changes none of the live simulation's digests or counters.
  `_regions` reads the cached table, which is built at rest from the owner's array, and doesn't add to the run's
  `cells_copied`.
- **A frame never sees a `Region` whose `ids` differ from its own `region_id`.** `region_id` is `_EDITED_ONLY`, so it
  is never handed out writable. It changes only through `_set_cells`, which pops its frozen view and bumps its version
  when a value differs. A commit freezes the window's arrays without a later write, and the next window copies the
  owner before writing, so an `ids` array held by a cached `Region` is never mutated. Every frame in every sweep and in
  the place probe passed `np.array_equal(r.ids, frame.region_id)` and `r.cells == (region_id == r.id)`. A window that
  names a region, reads the table inside the window and then rolls back leaves a table at rest without the region,
  whose ids equal the owner's (`d3.py`). Plant b drops `field_version("region_id")` from the cache key. It turns no
  test red (257 passed across checkpoint, tick_digest, imagination, simulation, laws and frames tests), and `d3.py`
  still passes. The component is redundant today: every `region_id` edit is in a Topology batch, which moves the
  topology version and the table length too. That makes it a safety margin, not a defect.
- **Republishing the checkpoint's `Frame` keeps the restored feed monotonic.** The first frame is the live run's latest
  (the same object). The next `_publish` takes `latest.sequence + 1` at a later tick, as in the live run. The sweeps
  check that (sequence, tick) never decreases and that it equals the live run's on every tick, including after D1's
  frameless tick 11, where both runs publish sequence 6 at tick 15.
- **Member 4's `solid` column** is an `int` in a fixed row position. Its type and order don't depend on the hash seed,
  and the re-recorded golden covers it.
- **`array_member` hashing the buffer** gives the bytes `tobytes()` gave. `np.ascontiguousarray(values, dtype=le)` is
  C-order little-endian, and `hashlib` reads the buffer in that order. `nbytes` equals `len(tobytes())`. The tick-1
  golden test passes on the re-recorded value, which changed only because of member 4.
