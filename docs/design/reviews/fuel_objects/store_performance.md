# Performance, round 1: 6.0b PR (2), the fuel store (c3b4b4f0)

## What I checked

Read: `src/simcore/core/{fuel,fuel_rows,fuel_geometry,overlap,scene_fuel,world_limits}.py`, the fuel parts of
`scene.py` (`_check_fuel`, `build`, `_fuel_requests`), `topology.py` (`apply`, `_insert_fuel`), `grid.py`
(`name_region`, `_set_cells`, `regions`), `regions.py` (`new_row`, `taken`), `fuel_catalogue.py` (the per-object
segment/node bound against the world limits), `data/world/limits.yaml`, B5 (`docs/standards_backlog/B5-*`), which
already owes a row for "`place` and scene build, which an LLM's spec or a scene file can drive".

Measured in my copy, `<venv>` Python, `PYTHONPATH=src:.`, on this Mac, with a bench harness in
`<scratchpad>/review_store/perf_bench/` (`bench.py`, `mem.py`). The scenes are synthetic: rods of `stick_like` (fixture
catalogue, `tests/_fuel.py`) on a 40 × N lattice, 20 × 20 × 3 m extent, plus N boxes in a 64-wide lattice above them,
none overlapping. Wall times are single runs, unprofiled unless I say so.

| Case | Result |
|---|---|
| build, 0.06 m rods, 250 / 1000 / 2000 objects (2000 = `max_objects`), dx 0.2 | 0.51 s / 8.4 s / **65.5 s** |
| build, 4096 entries (MAX_FUEL_ENTRIES), refused at object 2001 | **67.8 s**, then `world_limit_objects` |
| profile at 2000: `FuelDraft._refuse_overlap` | 93% of build: 2.0 M `placement_of` + `solid_of` calls |
| read (`Scene.from_dict`), entries × solid primitives, 256² / 1024² / 4096² | 0.23 s / 3.7 s / **50.9 s** |
| read, 4096 primitives no fuel; 4096 entries 1 primitive | 0.40 s; 0.35 s (the cross product is the cost) |
| pre-existing `_check_no_solid_overlaps`, 4096 primitives (for scale) | 6.9 s |
| build with overlap stubbed, 500 / 1000 / 1990 objects, r = 0.02 m (358 k nodes) | 0.41 s / 1.7 s / 6.1 s |
| profile of that (1990): `appended`/`joined`, `regions.taken`, `grid.regions` rebuild | 3.9 s, 3.6 s, 2.8 s (cumulative, profiled) |
| build, 200 objects, dx 0.2 vs 0.05 (9.6 M cells) | 0.51 s vs 0.89 s: ≈ 2 ms per object at 0.05 m |
| peak traced memory, 400 boxes, no fuel, dx 0.1 (1.2 M cells): as shipped / with `itertools.chain` | **520 MB / 58 MB** |
| prototype overlap (cached solids + numpy AABB prefilter), 1000 / 2000 objects | 0.87 s / 3.2 s |

Per tick: nothing in this PR runs per tick. `FuelStore` isn't owned by `Simulation` yet (grep of `simulation.py`,
`world.py`: no fuel); construction and, from PR (4), `imagine` are the callers of `FuelDraft.admit`.

Mutations: only in-process monkeypatches (stubbing `_refuse_overlap`, the prototype), and one file edit of `scene.py`
(`(*paints, *inserts)` to `itertools.chain(paints, inserts)`) for the memory comparison, restored. `diff -r src` and
`diff -r tests` against `<R>/tree` are clean.

## Findings

### F1 BLOCKER: scene build now holds every primitive's full-grid mask at once
`src/simcore/core/scene.py::Scene.build`. The base passed `topology.apply` a generator; this diff passes
`(*paints, *inserts)`, and the tuple unpacking runs the generator to the end before `apply` starts, so every
primitive's `mask(grid)` (one bool per cell) is alive at once. The comment on the line above ("a generator: each
primitive's mask is made as Topology paints it, never all at once") and `topology.apply`'s docstring ("a batch never
holds every request's mask at once (construction's hundreds of full-grid masks)") are now false, on every scene build,
with or without fuel. Failure scenario, measured: 400 boxes on 20 × 20 × 3 m at 0.1 m peak at 520 MB traced instead of
58 MB (9×). At the 0.05 m verification grid that is 9.6 MB per primitive on the same extent, so a scene with a few
hundred primitives asks for gigabytes; at MAX_PRIMITIVES (4096) it is ~39 GB, an OOM from a scene file. No test guards
the property (grepped `tests/` for it), which is why the gate passed.
Fix, **verified** (timing and peak above, 58 MB): `topology.apply(grid, itertools.chain(paints, inserts), fuel=fuel)`.
Not verified against the suite; the scene and fuel tests should be rerun. A test that would fail: a build of N
primitives whose peak traced memory stays below a few masks' bytes, or a spy on `Primitive.mask` counting live masks
when `apply` handles the first request.

### F2 SHOULD-FIX: fuel-against-fuel overlap is quadratic in Python and rebuilds every placement each time
`src/simcore/core/fuel.py::FuelDraft._refuse_overlap`. Each admit loops over every stored object and, for each,
re-reads its placement from the geometry column (`placement_of`: `axis_of`, `finite_vector`, `Placement.__post_init__`
re-validating every coordinate through `coordinate_um`/`finite_real`) and rebuilds its `solid_of`, then runs the exact
test. No broad phase. That is N(N-1)/2 full revalidations, ~30 µs each. Failure scenario, measured: a scene of 2000
small rods (exactly `max_objects` in `data/world/limits.yaml`, an honest authored scene) takes 65.5 s to build, 93% of
it here; a 4096-entry scene spends 67.8 s before it is refused at object 2001. Every replay and restore that rebuilds
the world pays it again. Looking ahead, PR (4)'s `imagine` calls `admit` inside the tick: at 2000 objects one admit is
~65 ms of Python, past fire_solid §1.3's whole 25 ms solid budget per step, and the limits note says they are
"provisional until 6.1 measures the solid under B5", which this path will make unmeasurable.
Fix, **verified for time only** (prototype in-process, 2000 objects: 65.5 s to 3.2 s; correctness not run against the
suite): keep each stored object's `Solid` and its µm box with the tables (or in the draft, extended as rows append;
both are pure functions of the immutable geometry), prefilter with a vectorised AABB test (`lo_i < hi_new - tol` and
`hi_i > lo_new + tol` on all three axes, which is necessary for the shrunk solids to meet, boxes and cylinders alike),
and run `overlaps` only on the candidates. A uniform-grid broad phase would make it near-linear; the AABB array is
enough at these limits.

### F3 SHOULD-FIX: scene read checks every fuel entry against every solid primitive, 16.7 M exact tests at the caps
`src/simcore/core/scene_fuel.py::check_entries`, reached from `Scene.__post_init__` on every read. `any(overlaps(...)
for s in solids)` per entry, no broad phase. Failure scenario, measured: a scene file with 4096 fuel entries (the
`MAX_FUEL_ENTRIES` cap) and 4096 boxes (the `MAX_PRIMITIVES` cap), all valid, takes 50.9 s to read, against 0.40 s
with no fuel; 1024 × 1024 takes 3.7 s. That is a load-time hang driven by a file before any catalogue or world limit
can refuse it (only 2000 of those 4096 entries can ever be admitted). Scenes are repo-only today, which is why this is
not a BLOCKER, but B5 names scene build as something "a scene file can drive", and `MAX_FUEL_ENTRIES` was set as the
bound that keeps reading bounded (its comment cites boundaries §5.4). Fix, **unverified**: the same AABB prefilter,
the primitives' µm boxes as one int64 array built once per read, so each entry costs one vectorised compare plus exact
tests on its candidates. Separately consider whether `MAX_FUEL_ENTRIES` should be no larger than what the shipped
limits can admit; the two numbers are set independently today.

### F4 SHOULD-FIX: each insert copies the whole fuel tables and rebuilds the region table
`src/simcore/core/fuel.py::appended` (via `FuelDraft.append`), `src/simcore/core/topology.py::_insert_fuel`,
`src/simcore/core/regions.py::taken`. With the overlap check removed, the build is still quadratic: 0.41 s / 1.7 s /
6.1 s for 500 / 1000 / 1990 objects (358 k nodes at the end). Profiled at 1990: `appended` concatenates and re-freezes
every column of all three tables per insert (3.9 s); `new_row` → `taken` normalises every existing region name per new
name (3.6 s; pre-existing, but fuel is what makes thousands of regions); and `_insert_fuel` reads
`grid.regions[request.region]` to get the id it just assigned, which rebuilds the whole `Region` mapping, because the
table's length changed, and re-copies `region_id` through `_frozen`, because `name_region`'s `_set_cells` dropped the
read-only view (2.8 s). Each is O(store) or O(cells) per object. Failure scenario: together these are ~6 s at the
world limits on top of F2's fix, and they grow with the limits, which are provisional. Fix, **unverified**: build a
batch's rows into lists and concatenate once at `FuelStore.commit` (or grow capacity geometrically); get the new
region's id from `name_region`/`_new_region`'s return instead of the `regions` property; key `taken` on a set of
`entity_key`s kept beside the table.

### F5 NIT: every fuel object costs O(cells) at the grid
`src/simcore/core/topology.py::_insert_fuel`. It allocates `np.zeros(grid.shape, dtype=np.bool_)` and `name_region`
scans it twice in `_set_cells` (`channel[mask] != value`, then the masked write), for an object that owns no cell.
Measured ≈ 2 ms per object at 0.05 m on 9.6 M cells (200 objects: 0.89 s vs 0.51 s at 0.2 m), ≈ 4 s at 2000
objects; it scales with the cell count, so a bigger tile or a finer grid makes it worse. Fix, **unverified**: a grid
method that adds a region row with no cells (`_new_region` alone, plus `_edited`), which also keeps the `region_id`
read-only view and so removes F4's re-copy.

## Not findings

- **Per-object allocation before the limits judge.** `build_rows` allocates the object's rows before `judge`, but
  `fuel_catalogue` refuses any recipe whose largest admitted object exceeds `max_segments` or `max_padded_nodes`
  (`range_exceeds_limits`), so one object is bounded (≤ 2×10⁴ segments, ≤ 4.8×10⁵ padded nodes) before it can be
  built. `strips_um`'s `(strip,) * full` tuple is bounded the same way.
- **`judge`'s `widest_part`** is a `max` over the nodes column per insert, O(nodes); measured inside F4's numbers,
  small next to the concatenation.
- **`overlaps` itself** is constant-time integer arithmetic (~3 µs a call); the cost is how often it is called and the
  placement rebuild around it, not the test.
- **Per tick:** nothing added here runs per tick yet; the store has no owner in `Simulation` in this PR.
- **`_check_no_solid_overlaps`** (primitive vs primitive, 6.9 s at 4096) is pre-existing and not this diff's; it is the
  same pattern as F3 and would share its fix.
