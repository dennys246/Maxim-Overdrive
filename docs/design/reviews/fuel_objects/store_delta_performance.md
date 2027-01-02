# Performance, delta round 1: 6.0b PR (2)'s fold (f35a6c7b)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| F1 (BLOCKER) all masks alive at once | **fixed** | `scene.py::Scene.build` passes `itertools.chain(paints, inserts)`. `mem.py 400 0.1`: peak **58 MB** (round 1: 520 MB as shipped, 58 MB with chain). Guard proven by me: reverting to `(*paints, *inserts)` turns `test_scene_fuel.py::test_each_primitive_is_masked_as_it_is_painted_and_fuel_inserts_last` red (1 failed), restored, `diff` clean. |
| F2 fuel-vs-fuel overlap quadratic | **fixed** | `fuel.py::FuelDraft._refuse_overlap` asks `Tables.solids.first_overlap`; the index carries each `Solid` and its µm box (no per-pair `placement_of`). Build of 2,000 rods (0.06 m) now 2.88 s CPU (8.1 s wall at load 30; round 1 65.5 s wall unloaded); `_refuse_overlap` is 0.97 s of a 13.1 s profiled run (round 1: 93%). A hostile fuel-only scene stays linear (see What I checked). |
| F3 scene read checks every entry against every primitive | **open** | The benign lattice is fixed (4,096 × 4,096: 2.47 s CPU, 0 exact tests; round 1 50.9 s). The finding's failure scenario, a file forcing a minute-long read before any limit refuses it, still reproduces with a different file: **4,096 identical z-rod entries (R 1 m) and 4,095 small unnamed boxes in the corner gaps of its bounding square: every box passes the prefilter, every exact test clears, 16,773,120 exact tests, 94.8 s CPU / 143 s wall.** See Fd1. |
| F4 per-insert table copies and region-table rebuild | **deferred** (by me, from the tree) | The `grid.regions` rebuild and `region_id` re-copy are gone (`grid.py::MaterialGrid.name_object` returns the id; no `regions` property in the 2,000-object profile). `fuel.appended`'s concatenation (2.8 s of 13.1 s profiled) and `regions.taken` (6.5 s of 13.1 s) remain, named with numbers in B94, trigger: a scene or `imagine` batch near the caps, or B5's scene-build budget. Reason accepted: ~1–3 s at the caps, one-time per build. |
| F5 O(cells) per fuel object | **fixed** | `name_object` takes no mask. 200 objects: +0.07 s CPU over no fuel at 0.05 m (9.6 M cells), +0.17 s at 0.2 m: no growth with the cell count (round 1: ~2 ms per object at 0.05 m). |
| T2 (Trust, quadratic overlap checks) | **open** for its read half, on the same evidence as F3; its build half is fixed as F2. Set here because the fold of it is a performance fix. |

## What I checked

- Read the fold's diff for `overlap_index.py` (new), `fuel.py`, `scene_fuel.py`, `scene.py`, `topology.py`, `grid.py`,
  `regions.py`, `inputs.py`, `fuel_rows.py`, plus B94, the commit message and `store_fold.md`.
- Re-ran every round-1 number with the round-1 harness (copied to `<scratchpad>/review_delta1/perf_bench_d1/`, with
  `bench.LEN = 0.06` as round 1 used), plus a wrapper `b2.py` reporting CPU time and counting `overlap_index.overlaps`
  calls. **The machine was at load average 29–33 on 8 cores throughout** (other reviewers' suites), so wall times are
  inflated 2–4×; I report CPU time, and exact-test counts, which load can't change.

| Case | Round 1 (wall, unloaded) | Fold: CPU (wall) | Commit / B94 claim |
|---|---|---|---|
| build 250 / 1,000 / 2,000 rods, dx 0.2 | 0.51 / 8.4 / 65.5 s | 0.20 / 1.02 / **2.88 s** (0.54 / 1.92 / 8.08) | 1.65 s at 2,000 |
| read + refuse 4,096 entries | 67.8 s | **0.64 s** (1.69); the refusal itself 1 ms | 0.65 s |
| read entries × boxes 256² / 1,024² / 4,096² | 0.23 / 3.7 / 50.9 s | 0.08 / 0.39 / **2.47 s** (0.19 / 1.10 / 8.02) | 2.3 s |
| read 4,096 boxes no fuel; 4,096 entries 1 box | 0.40; 0.35 s | 0.61; 0.63 s | — |
| peak traced, 400 boxes, dx 0.1 | 520 MB | **58 MB** | 58 MB |
| 200 objects, dx 0.2 vs 0.05 | 0.51 vs 0.89 s | 0.17 vs 0.26 s (no-fuel baselines 0.00 / 0.19) | — |

The claims are consistent with my CPU times given the load (the no-fuel read is 0.61 s CPU now against 0.40 s wall
unloaded, a 1.5× inflation; 2.88 / 1.5 ≈ 1.9 s against the claimed 1.65 s). I could not reproduce them exactly on
this machine at this load; I found nothing that contradicts them.

- Profile of the 2,000-object build (cProfile, 13.1 s): `regions.taken` 6.5 s, `FuelDraft.append`/`appended` 3.2 s,
  `build_rows` 1.4 s, `_refuse_overlap` 0.97 s, of which `first_overlap` 0.54 s. B94's breakdown matches.
- **Hostile scenes, 5 runs.** Read: 256 / 1,024 / 4,096 identical rod entries against 4,095 corner boxes: 1,048,320 /
  4,193,280 / 16,773,120 exact tests, 4.9 / 20.7 / 94.8 s CPU; control, 1 entry: 4,095 tests, 0.29 s. Build (fuel
  against fuel, the fixture catalogue): 2 and 3 long x-rods (1 m, r 20 mm) admitted after 1,592 and 1,997 short y-rods
  (r 2 mm) whose ends sit 5 mm inside a long rod's box, 18.5 mm above or below it: every pair AABB-near and exactly
  disjoint, 1,592 and 1,997 exact tests in all, 1.4 and 2.0 s CPU, every object admitted. Fuel against fuel is
  bounded because admitted objects are disjoint and catalogue-sized: an object's prefilter-only neighbours sit in a
  thin shell around it, so the near pairs number O(n × the size ratio), not O(n²).
- Per call: `first_overlap` at 2,000 objects, 0.14 ms (1,000 calls), so a future `imagine` admit is far under
  fire_solid §1.3's 25 ms. `dataclasses.replace(tables, …)` carries `solids` (17 µs, same object); `Tables(...)`
  built without `solids` rebuilds the index, 52 ms at 2,000 objects (see Fd2).
- Per tick and O(cells): nothing in the fold runs per tick (`Simulation`/`world.py` still hold no store; grep). The
  new `topology.apply` order check is O(1) per request. `name_object` touches no cell. `OverlapIndex.with_solid` and
  `first_overlap` are O(objects) per insert in numpy (a 2,000-row int64 array), not O(cells).
- Mutation: one (F1's proof above), restored with `cp`; `diff -r` of `src`, `tests`, `scripts` against `<R>/tree`
  clean. Suites run: `test_scene_fuel.py`, `test_fuel_objects.py`, `test_overlap.py`: 126 passed, 2 xfailed.

## New findings

### Fd1 SHOULD-FIX: the read's broad phase has a forcible worst case equal to round 1's: 16.7 M exact tests
`src/simcore/core/scene_fuel.py::check_entries` (with `overlap_index.py::OverlapIndex.first_overlap`). An
axis-aligned box prefilter only skips pairs whose boxes are apart; a cylinder's bounding square has four corner gaps
the cylinder never fills, and a scene can put every primitive in them. At read nothing bounds an entry's size (only
`_LENGTH`, up to 1 km) or stops entries from overlapping each other (fuel against fuel is judged at build), and
unnamed primitives may overlap each other freely (`_check_no_solid_overlaps` checks only earlier named ones). Failure
scenario, measured: 4,096 identical rod entries along z (centre (10, 10), R 1 m) with 4,095 unnamed 1 cm boxes in its
corner gaps read in 94.8 s CPU (143 s wall), every pair through to the exact test and cleared. Making the entries
pairwise disjoint does not help: stacked rods 0.4 mm long share the same tall corner boxes. So the "load-time hang
driven by a file before any limit can refuse it" (F3) stands, and two statements are false for this scene: the
module docstring's "the exact test then runs on the few that pass", and the commit's and B94's "What stays
superlinear is B94", which lists only `regions.taken`, the table concatenation and primitive-against-primitive.
Severity as F3's: scenes are repository-only today, so not a BLOCKER; it becomes one when a scene, or an `imagine`
batch judged against primitives, comes from outside.
Fix, **unverified**: run the exact test on the candidates as one vectorised integer computation (box against
cylinder and cylinder against cylinder are closed forms in µm: span overlap along the axis plus the distance from the
circle's centre to the rectangle in the cross-section), so a pass through the prefilter costs a numpy row, not a
Python call; or judge the entries against the catalogue's sizes and the object limit before the primitive test, which
bounds an entry's size but not this count by itself. At minimum, B94 and the docstring should state this worst case
with its numbers.

### Fd2 NIT: `Tables` built without `solids` silently rebuilds the index in Python
`src/simcore/core/fuel.py::Tables.__post_init__`. "Rebuilt when absent" turns a forgotten carry into a quiet
O(objects) cost (`placement_of` re-validation plus `solid_of` per row): 52 ms at 2,000 objects, measured. Once on a
restore it is fine. Failure scenario: the solid law (6.1) or the digest commit writes nodes each tick by constructing
`Tables(objects, segments, new_nodes, …)` instead of `dataclasses.replace`; each tick then pays 52 ms, twice the
25 ms solid budget, with no test or error to show it. Fix, **unverified**: rebuild only through a named constructor
for the restore path (say `Tables.restored(...)`) and make the bare constructor refuse a mismatched `solids`, or add
the solid step's per-tick test to the 6.1 checklist.

## Not findings

- **The prefilter's own cost:** O(objects) numpy per admit, 0.14 ms at 2,000; with `with_solid`'s array and tuple
  copies the build is O(n²) in C at n = 2,000, well under a second. Not worth a structure until the limits grow.
- **`placement_of` runs twice per insert** (once in `_refuse_overlap`, once in `appended`'s `_solid`): 0.56 s of the
  13.1 s profile. Small; B94's tables item covers the same code.
- **Fuel against fuel at build:** bounded, measured above.
- **The hostile read needs the scene file.** `inputs.build` now also runs `scene_fuel.requests` over every entry; that
  loop is linear (catalogue lookups per entry), measured inside the 0.64 s read-and-refuse.
- **Nothing guards the prefilter's speed:** a mutation making every box a candidate leaves the suite green, which is
  correct for a correctness suite; B94 already says no test holds these paths to a time (B5).
