# Performance, delta round 2: 6.0b PR (2)'s fold (c4b58c4a)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| Fd1 (SHOULD-FIX) the read's broad phase has a forcible worst case | **deferred** (confirmed; the author's status, on the owner's ruling of 2026-12-24) | B94 now has a bullet for it with my numbers (16,773,120 exact tests, 94.8 s CPU), the cause (corner gaps of a rod's bounding square; unbounded entry size and overlapping entries at read; unnamed primitives may overlap), the fix (the exact test vectorised in integer µm, differential test against `overlap.overlaps`) and a trigger (the first scene or `imagine` batch from outside the repository; B94's `lands_with` also fires at a scene near the caps). `overlap_index.py`'s docstring no longer says "the few that pass" and gives the worst case (16.8 M, about 95 s). Re-measured on c4b58c4a: 1,024 identical rod entries against 4,095 corner boxes, **4,193,280 exact tests** (the same count as delta 1), 27.2 s CPU at load 21–25; control with 1 entry, 4,095 tests, 0.34 s. The count is entries × boxes by construction, so 4,096 entries give 16,773,120. The fold didn't change the scenario: the corner boxes are 1 cm, above Ed5's 2 mm floor. |
| Fd2 (NIT) `Tables` built without `solids` silently rebuilds the index | **fixed** | `fuel.py::Tables.solids` is now a lazy property, kept in `_Built` with the geometry column it was built from. Measured at 2,000 objects: 100 bare `Tables(...)` constructions with no read of `solids` take 0.1 ms in total (the per-tick write in my failure scenario now costs nothing); the rebuild on first read is 59 ms, paid once; `dataclasses.replace(t, nodes=…)` plus a read of `solids`, 1,000 times: 3 ms, and the index is the same object. A committed store's next draft keeps the index (`is`). Guard proven by me: with the identity check replaced by `if True:` (always rebuild), `test_tables_that_keep_their_objects_keep_their_overlap_index` and `test_the_broad_phase_sends_no_far_solid_to_the_exact_test_and_an_append_adds_one_box` fail (2 failed). Restored, `diff -r` clean. |
| F3 (round 1) the scene read checks every entry against every primitive | **deferred** to B94, as Fd1 | The benign lattice is fixed (below). The worst case that keeps F3 alive is Fd1's and is deferred with it. |
| T2 (Trust, round 1), read half | **deferred** to B94, as Fd1 (set here because the fold of it is a performance fix) | Same evidence. B94's text cites "Trust T2". |
| F4 (round 1) per-insert table copies, `regions.taken` | **deferred** (unchanged; set by me in delta 1) | B94's first two bullets are unchanged; the 2,000-rod build is still 2.04 s CPU. |

## What I checked

- Read the fold's diff for `fuel.py`, `fuel_geometry.py`, `fuel_rows.py`, `fuel_catalogue.py`, `scene_fuel.py`,
  `scene.py`, `overlap_index.py`, `inputs.py` and `topology.py`, the new tests in `test_fuel_objects.py`,
  `test_scene_fuel.py` and `test_overlap.py`, B94, B67, `store_delta_fold.md` and the commit message.
- Confirmed `simcore.__file__` and `tests._fuel` resolve in my copy. Suites: `test_scene_fuel.py`,
  `test_fuel_objects.py` and `test_overlap.py`, **152 passed, 2 xfailed**.
- Re-ran delta 1's bench (copied to `<scratchpad>/review_delta2/perf_bench_d2/`, `bench.LEN = 0.06`), with the
  wrapper counting exact tests, `fuel._solid` calls and the CPU time inside the new `scene_fuel._seen_by_overlap`.
  The load average was 21–25 on 8 cores, so I report CPU time and counts.

| Case | Delta 1, CPU | c4b58c4a, CPU | Notes |
|---|---|---|---|
| build 250 / 1,000 / 2,000 rods, dx 0.2 | 0.20 / 1.02 / 2.88 s | 0.15 / 0.76 / **2.04 s** | `_solid` called 250 / 1,000 / 2,000 times: one per insert, so the lazy index never rebuilds during a build |
| read entries × boxes 256² / 1,024² / 4,096² | 0.08 / 0.39 / 2.47 s | 0.07 / 0.29 / **1.96 s** | 0 exact tests |
| of which the thin-solid check (Ed5 (a)) | n/a | 0.000 / 0.002 / **0.006 s** | linear: one pass over the primitives |
| read 4,096 boxes, no fuel | 0.61 s | 0.47 s | thin-solid check 0.005 s; it runs with or without fuel |
| read and refuse 4,097 entries | 0.64 s | 0.21 s | the count limit refuses before the overlap test |
| hostile read, 1,024 entries × 4,095 corner boxes | 20.7 s, 4,193,280 tests | 27.2 s, **4,193,280 tests** | Fd1, deferred |

- **New superlinear work at read: none.** `_seen_by_overlap` runs once per solid primitive (O(primitives)), 6 ms at
  4,096. `_extents_um` is O(1). `check_entries` now builds its index from a generator over `(name, solid)` pairs, the
  same cost as before. `Placement.__post_init__` now keeps the µm-rounded values; it calls the same `coordinate_um`
  and `whole_micrometres` the old code called, and `fuel_rows._geometry` no longer calls them again, so per object
  the work is about the same.
- **The overlap index cache.** The identity test (`geometry is not self.objects["geometry"]`) is O(1). `appended`
  seeds `_Built` with the new geometry column, so no build reads a stale index or rebuilds one (the `_solid` counts
  above). The cache holds one extra reference to the geometry array, no copy. A table whose geometry array is new but
  holds the same content (a restore) rebuilds once, 59 ms at 2,000 objects, then keeps the index.
- **B94's numbers and deferral wording** match my measurements. Delta 1's 16,773,120 tests and 94.8 s CPU are quoted
  exactly. Its first paragraph still gives the round-1 fold's 1.65 s, 0.65 s and 2.3 s, which my CPU numbers here
  (2.04, 0.21, 1.96 s under load) don't contradict.
- Mutations: one (always rebuild), 2 failed; restored with `cp`. `diff -r` of `src`, `tests` and `scripts` against
  `<R>/tree` is clean.

## New findings

### Fe1 NIT: `_seen_by_overlap` cites B95, which went back to the pool
`src/simcore/core/scene_fuel.py::_seen_by_overlap`: the docstring ends "The two-cell rule at read is B95." The fold
put Ed5 (b) in B67 and returned B95 to the pool (commit message, `store_delta_fold.md`, B67's body), and no
`docs/standards_backlog/B95-*` exists (grep). Failure scenario: the next session that takes B95 for an unrelated row
leaves this docstring pointing at it, and a reader looking for the two-cell rule's owner finds the wrong row. No lint
caught it: the record-id check covers documents, not `src/` docstrings. This is outside my lens (Architecture, or
Wire for citations); I report it because I found it. Fix, **unverified**: "is B67". The word count doesn't matter
here, since this is code, not a design document.

## Not findings

- **The lazy `solids` property mutates a frozen dataclass** (`object.__setattr__` on first read). The value is
  derived and excluded from `compare` and `repr`, so equality and the digest are unchanged. Concurrent readers would at
  worst both build the index, which is idempotent. Not a performance issue.
- **The 59 ms lazy rebuild is still silent.** Now it is paid only by a caller that reads `solids` (an admit), once per
  new geometry column. The per-tick case in my Fd2 scenario (the solid law writing nodes) no longer pays it, measured
  above, and the keep-the-index test guards it.
- **The thin-solid check runs before the entry count and extent checks.** It is O(primitives), and the primitive
  count is capped at read, so order doesn't matter for cost.
- **Fd1's fix is unbuilt and unmeasured.** That is correct for a deferral; B94 holds the fix with its differential
  test, and its trigger fires before scenes come from outside the repository.

Statuses: 1 fixed (Fd2); 4 deferred (Fd1, F3, T2's read half, F4); 0 open; 0 rejected. New: Fe1 NIT.
