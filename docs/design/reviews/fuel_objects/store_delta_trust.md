# Trust boundary, delta round 1: 6.0b PR (2)'s fold (f35a6c7b)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| T1 (crash half): a fuel scene passes `inputs.build`, then `from_documents` raises `TypeError` | deferred (the owner's ruling (c), 2026-12-25; trigger: the commit in which `Simulation` owns the fuel store; #200 stays draft until then) | `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store` is `xfail(strict=True, raises=TypeError)` with a reason naming that commit; it xfails in my copy. No new refusal code, as ruled |
| T1 (header half): `inputs.build` names a scene whose entries the catalogue refuses | fixed, for the catalogue's rules | `inputs.build` now calls `scene_fuel.requests`. `test_a_fuel_entry_its_catalogue_refuses_refuses_the_world` (unknown recipe, out of range) passes, and goes red (2) when I delete the call. The wider claim made for it is still false: see Td1 |
| T2: quadratic fuel checks at the caps | fixed (what stays superlinear is B94) | I re-ran my round-1 bench, single runs: 2,000 rods built in **2.56 s** (84.5 s before), 2,001 refused `world_limit_objects` in **0.0 s** (67.7 s), and 4,096 entries × 4,096 boxes read in **1.95 s** (64.4 s). `refuse_past_objects` runs before the window, and `OverlapIndex` prefilters |
| T3: the ambient cap skipped on a fuel-free catalogue build | fixed | `Scene._fuel_requests` checks the cap before the early return. `test_a_scene_built_with_the_catalogue_is_built_only_under_the_cap[without fuel]` goes red when I move the check back after the return |
| T4: no gate rows for the fuel validators | fixed | `scripts/gate_rows_fuel.py` registers `scene_fuel`, `fuel_geometry` and `fuel` as gate modules. `tests/test_lint_gates.py`: 24 passed. Each module is at 100% branch coverage under the test module its rows name (`test_scene_fuel` for `scene_fuel`; `test_fuel_objects` for `fuel_geometry` and `fuel`), each measured alone |
| T5: `limits.yaml` cites `simcore.core.limits` | fixed | It cites `simcore.core.world_limits.WORLD_LIMITS` |

I set no status on another lens's finding. My T2 numbers also bear on F2, F3 and F4, which are the Performance lens's to set.

## What I checked

**The five `ValueError`s turned `TypeError`.** The question for each was whether any scene file, recipe, chemistry or
limits document, catalogue, or future imagine spec can reach it. I traced every caller in `src/` and `scripts/`.

1. **`fuel.py::FuelDraft.append`, "admitted against another state". Confirmed unreachable.** Its only caller is
   `topology._insert_fuel`, which runs `admit` and then `append` with only `grid.name_object` between them. If
   `name_object` refuses, the exception leaves before `append`, so the id can't move in between.
2. **`fuel.py::FuelStore.__init__`, the density width. Confirmed unreachable today.** No code in `src/` constructs a
   `FuelStore`; only tests do.
   - Trigger: once a save or checkpoint loads fuel tables from a file (the raw-4 or save-v1 commit), the tables' width
     comes from input. It then needs a coded refusal.
3. **`fuel_geometry.py::Placement.__post_init__`, the arity. Confirmed unreachable.** Its callers are
   `FuelEntry.from_document` and `fuel_rows.placement_of`.
   - `from_document`: the kind has already passed the `Tagged` schema, and the axes and sizes come from
     `AXES[kind]` and `SIZES[kind]`, which match the arity table by construction.
   - `placement_of`: it slices by the same table.
   - An unknown kind would surface as an implicit `KeyError` (`{ROD:…, SLAB:…}[self.kind]`) or as an `IndexError`
     from `KINDS[kind]` in `placement_of`. Neither is reachable now.
   - Trigger: the same save loader as item 2, since `Tables.__post_init__` rebuilds its index through
     `placement_of` on stored `kind` and `geometry`.
4. **`node_thicknesses_m`, a non-positive depth or first node. Confirmed unreachable.**
   - Depth is `size_m[-1]`. The schema's `_LENGTH` gives it `lo_open=True`, and `whole_micrometres` requires it to be
     above 0.
   - `first_node_m` is `sqrt(k / (ρ c))`. Conductivity and specific heat are `Real(lo=0, lo_open=True)`, as
     constants or as ramp points (`fuel_thermal.py`, lines 65 and 71), and linear interpolation keeps a ramp
     positive. Density is `Real(lo=0.05)`. So alpha is above 0, finite, and never NaN.
5. **`node_thicknesses_m`, more nodes than `max_nodes_per_part`. Confirmed unreachable on the scene path.**
   - `scene_fuel.requests` holds every size to its range, so depth is at most the range's maximum, which is
     `deepest_m`. `_nodes_reach` judges `node_reach_m(first, stretch, most) >= deepest`.
   - `node_reach_m` and `node_thicknesses_m` do the same float operations in the same order (`reach += node;
     node *= stretch`). So the node count is at most `most` exactly, with no rounding slack.
   - `stretch` is at least 1 and at most 10, and `most` is at most 256. The node size can't overflow in a way that
     matters: if it did, `reach` would be inf, which still reaches.
   - Trigger: the imagine path (PR (4)) must build its `NewObject` only after the same range check
     (`scene_fuel.requests`, or a shared helper). A spec that skips it reaches this `TypeError` with a size past the
     range.

**Hostile-input sweeps against the fold** (Hypothesis, derandomized, whole-micrometre geometry):
- The setup:
  - Scenes had 1 to 4 entries, extents of 1 m and 1,000 m, and primitives of none, a floor, or a floor and a
    cylinder.
  - Axes included zero, 1e-300, -0.0 and tilted ones; origins went out to ±1,000 m.
  - Sizes went down to 0.001 and 0.002 m, around the new catalogue minimum, and up to 1,000 m.
  - Region names clashed.
- **30,000 examples through read and build:**
  - At read: `bad_axis` 16,376, `out_of_range` 6,026, `outside_extent` 4,863, `name_taken` 2,051, `space_taken`
    203.
  - At build: `unknown_recipe` 64, `kind_not_admitted` 60, `out_of_range` 59, `space_taken` 47.
  - Built: 12.
  - **Every exception was a `Refused`.**
- **5,000 examples also run through `inputs.build`** (the alley's documents with the fire fixture's chemistry and
  recipes), comparing its verdict with `Scene.build`'s:
  - Every exception was a `Refused`.
  - **There was one disagreement: `inputs.build` accepted and `Scene.build` refused `space_taken`** (Td1).
- **The broad phase on huge and degenerate coordinates:**
  - The test: `OverlapIndex.first_overlap`, built in one go and built by `with_solid`, against a brute-force scan
    with `overlap.overlaps`.
  - 20,000 examples: coordinates up to ±2·10⁹ µm (twice the format's bound), intervals with lo equal to hi, radii
    from 0 to 2·10⁹, and tolerances of 0, 2, 1,000 and 2·10⁹.
  - Results: 5,118 hits and 14,882 misses, **zero disagreements**.
  - Nothing can overflow int64: the format bounds every µm value at about 2·10⁹.
- **The catalogue's minimum-size rule:**
  - Sizes at 0.001 and 0.002 m are refused at build, as `out_of_range` against the fixture's ranges.
  - A scene box thinner than the tolerance doesn't stop a rod through it, but that is the overlap rule as defined
    (see Not findings).
- **`refuse_past_objects`:** 2,001 entries are refused before anything is painted. The test pins it
  (`painted == []`).

**Mutations** (restored afterwards; `diff -r` of `src`, `tests` and `scripts` against the tree is clean):
- the ambient check moved back after the early return: 1 red;
- `inputs.build`'s `requests` call removed: 2 red.

**Gate rows:** each of the 37 rows in `gate_rows_fuel.py` is held by `lint_gates` (the row exists, and its test module
names it). The three gate modules are at 100% branch coverage under their named test modules alone. Altogether:
`test_scene_fuel` and `test_fuel_objects`, 98 passed and 2 xfailed; `test_inputs` with `test_scene_fuel`, 66 passed
and 3 xfailed.

## New findings

**Td1, SHOULD-FIX. `inputs.build` still names scenes the build refuses, though the fold, its test and its commit say
it never does.**
Where: `src/simcore/core/inputs.py::build`, the comment on the `requests` call, and the docstring of
`tests/test_inputs.py::test_a_fuel_entry_its_catalogue_refuses_refuses_the_world`.

The claim, in the code comment, the test docstring, `store_fold.md` and the commit message: "so the header never names
a scene the build would refuse". `inputs.build` judges only the catalogue's per-entry rules. Two rules the build
applies are skipped:
- fuel against fuel (`FuelDraft._refuse_overlap`, `space_taken`);
- the world limits (`refuse_past_objects`, and `judge`'s segments, padded nodes and area).

Failure scenario, which I ran: the alley with two `stick_like` rods 0.1 m apart along one axis (`origin_m` (1.0, 1.0,
0.5) and (1.1, 1.0, 0.5), length 0.3 m).
- `inputs.build` accepts it.
- `Scene.build` with the catalogue refuses it, `space_taken`.
- The sweep found the same case on its own. 2,001 entries behave the same way, with `world_limit_objects`.

Impact today:
- No crash, and no header is written for a world that fails to build. `from_documents` builds the scene after
  `inputs.build`, and refuses with a code once the store is wired.
- The defect is a false contract statement at a trust boundary. A later caller that trusts it (a header-only
  validation, or a replay that checks the identity before it builds) would be wrong.

Fix, either:
- narrow the comment, the docstring and the fold record to "each entry against its recipe"; or
- (unverified) judge in `inputs.build` what the scene alone fixes:
  - `len(fuel)` against `world_limits.max_objects`;
  - entries against each other with an `OverlapIndex` (`check_entries` already builds one for the primitives; adding
    each accepted entry's solid would cover fuel against fuel at read, which the scene alone can judge).

The segment, node and area limits need the rows, so the narrowed wording is needed in either case.

**Td2, NIT. Three rows claim `meets` for gates whose only raise, by the fold's own account, guards an invariant that
no input reaches.**
Where: `scripts/gate_rows_fuel.py`, the rows for:
- `fuel.py::FuelDraft.append`
- `fuel.py::FuelStore`
- `fuel_geometry.py::node_thicknesses_m`

Each body's only refusal is a `TypeError` that the fold reclassified because no input reaches it, so a reader of the
registry is told these are input gates that meet §5.4.

Fix (unverified): mark them `no input` now, and move them to `meets` with a coded refusal when the save loader
(`FuelStore`) or imagine (`node_thicknesses_m`) makes them reachable. Those are the triggers in "What I checked".

**Td3, NIT. The strict red gate's `raises=TypeError` now shares its type with five invariant `TypeError`s on the same
path.**
Where: `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store`.

The intended cause is `Scene._fuel_requests`' "built with the fuel catalogue and the fuel store's draft".
- The trap: when the `Simulation` commit wires the store, a bug that trips `FuelDraft.append`, `FuelStore.__init__`'s
  width check or `node_thicknesses_m` would keep the gate red for the wrong reason. CLAUDE.md's red-gate rule warns
  of exactly this: a precondition raising the gate's own `raises=` type.
- The gate flips in that same commit, so the risk is confined to its development.
- When it flips, it should also assert the object is in the store (`objects_count == 1`), not only that the region
  is named: its name says "with its fuel in the store".

Fix (unverified): in the flipping commit, check the store as well. Until then, nothing.

## Not findings

- **A scene primitive at most 1 mm thick doesn't stop a rod through it.** I ran a concrete box 0.5 mm or 1.0 mm
  thick with a rod of 10 mm radius through it: it builds. At 1.5 mm and above it is refused `space_taken`.
  - The intersection is at most 1 mm along x, so this is the overlap rule as written ("past 1 mm").
  - A sheet that thin is also below the grid's thin-feature rule. Not a trust defect.
- **The two `ValueError`s the fold adds,** `overlap_index.first_overlap`'s tolerance check and `topology.apply`'s
  order check, are outside the gate modules.
  - The tolerance is the constant `OVERLAP_TOLERANCE_UM`.
  - The order is fixed by `Scene.build`'s chain, and `physics.py`'s batches carry no `InsertFuel`.
  - No input reaches either. Their type differs from the fold's convention (invariants raise `TypeError`), which is
    a style point for Architecture, not a boundary defect.
- **Ordering:** `refuse_past_objects` runs before `requests`, so a scene that is too large and names unknown recipes
  is refused `world_limit_objects`. Both codes are correct, and the first wins. That is deterministic.
- **The broad phase never answers differently from the exact test,** for any input I could generate, including
  solids that shrink to nothing: `_shrunk` returns None exactly when the shrunk box is empty, so the prefilter's
  strict `<` matches.
