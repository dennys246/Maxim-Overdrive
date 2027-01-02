# Physics and resolution, round 1: the grid.py split (42f6e0a0)

## Verdict

I found nothing at any severity. The physics, deposit and region reductions compute exactly what they computed on the
base. I checked this at all three grid spacings by comparing the state of the base and HEAD simulations directly. The
split only moves code and changes imports.

## What I checked

1. **Every changed line under `src/`.** I read all of them in `split.diff`. Every change under `src/simcore/core/` is
   one of four kinds:
   - an import that now names the symbol's new module;
   - the single `Point` alias added to `geometry.py`;
   - the region block moved into the new `regions.py`;
   - `_new_region` now calling `regions.new_row`.

   No arithmetic, deposit rule, reduction or law changed. No file outside the diff differs between the base and HEAD
   `src/` exports (checked with `diff -rq`).

2. **The moved region code matches the old code byte for byte.** I cut the text from `REGION_NAME` to `CellState` out
   of the base `grid.py` and diffed it against `regions.py`. The only differences are:
   - `_EDITED_ONLY` and `_TABLES` stay in `grid.py`;
   - the duplicate `Point` line is dropped;
   - the class heading is replaced by `new_row`.

   `Bounds`, `Footprint`, `RegionEntry`, `Region` (with its `__post_init__` read-only check and its `cells` built from
   the frozen `ids == id` mask) and `MAX_REGION_ID` are unchanged. `new_row`'s body is the old `_new_region`'s check
   logic, applied to the same mapping, `self._regions`, which is passed in:
   - the name rule;
   - the `entity_key` clash test, iterating in insertion order;
   - `rid = len + 1`;
   - the cap.

   The `CellState` Protocol arrived in `reductions.py` unchanged.

3. **`Point` means the same thing everywhere.** It is `tuple[float, float, float]` in both old definitions and in the
   new one. It is a type alias only, with no runtime behaviour. The metre convention is unchanged and is now written
   beside the alias.

4. **No digest depends on a class's module path.** Moving `Footprint` and `RegionEntry` changes their `__module__`. I
   checked whether anything digests or serialises a type's module path:
   - `tick_digest.footprint_digest` digests `bounds_m` and `centroid_m` values through c14n-1;
   - member 4 reads `id`, `solid` and the footprint digest;
   - `checkpoint` rebuilds `RegionEntry` from its fields;
   - `test_determinism.digest` hashes the `repr` of the footprint, and `Footprint`'s `repr` holds no module path.

   None of these reads `__module__` or `__qualname__`. Dataclass equality compares class identity, and there is still
   exactly one `Footprint` and one `RegionEntry` class.

5. **No stale references remain.** No code in `src/`, `scripts/` or `tests/` still reaches `grid.Point`,
   `grid.Footprint`, `grid.Bounds`, `grid.Region`, `grid.RegionEntry`, `grid.CellState`, `grid.REGION_NAME` or
   `grid.MAX_REGION_ID`. Leftover mentions exist only in historical review reports under `docs/design/reviews/`, which
   record past rounds. The two `monkeypatch.setattr` sites now patch `regions.MAX_REGION_ID`, the module where both
   readers (`new_row` and `imagination.judge`) look the cap up at call time. Patching it reaches both, so neither test
   is vacuous.

6. **Base and HEAD produce identical state (my own measurement).** I copied HEAD to `review_split/physics_copy`, and
   the base `src`/`tests` plus HEAD's unchanged `data/` to `review_split/physics_base`. Under each I ran
   `<scratchpad>/cmp.py` with `simcore.__file__` asserted to point into that copy. The script runs
   `test_determinism`'s scenario: Ignite 500 kW on the crate and a 2e7 J strike on the wall at tick 1, then physics
   steps. It records:
   - `test_determinism.digest`, which covers material, original_material, integrity, temperature, each region's cells
     mask, footprint and solid, debris, sources, clock and frame;
   - a hash of every tick's `TickReport.digest` (`sha256/raw-3`);
   - `reductions.region_integrity` for every region.

   Results:

   | dx | ticks | state digest (base = HEAD) | tick-digest chain | integrity (crate / wall) |
   |---|---|---|---|---|
   | 0.2 m | 360 (180 s) | `8bafd223…2568` | `2f98f8ca…` | 0.99999845 / 0.87848723 |
   | 0.1 m | 360 (180 s) | `1f972222…c655` | `fe6f22f5…` | 0.99999845 / 0.88556784 |
   | 0.05 m | 60 (30 s) | `00c3a829…acf1` | `d46e1025…` | 0.99999845 / 0.88664538 |

   Base and HEAD are bit-identical at every spacing. This run exercises heat deposit by source exposure, thermal and
   mechanical damage, destruction and debris, strike ownership by region footprint, and the region reductions.

7. **The physics and ownership tests pass on the HEAD copy.** I ran `test_heat`, `test_cross_tier`, `test_deposit`,
   `test_exposure`, `test_damage`, `test_frames`, `test_determinism`, `test_tick_digest`, `test_ownership`,
   `test_imagination`, `test_scene_v1` and `test_replay` at the default tiers: 576 passed, 3 skipped, 5 xfailed,
   0 failed, in 51 s. The 0.05 m verification tier of those suites was not run; item 6's direct comparison at 0.05 m
   stands in for it on this path. The imagine path was not in my comparison run; `test_imagination` covers it and
   passed.

## Would the existing tests catch a physics change here?

Yes, for this diff. A behavioural change would have to come through:
- a different `Point` meaning: impossible for a type alias;
- a changed `Region` or `Footprint`, or `new_row` logic: it was moved byte for byte;
- or a different id order.

The committed tick-digest and replay fixtures (`test_tick_digest`, `test_replay`'s bar 4 and one-quantum test), the
closed-form heat tests and the cross-grid tests all pass unchanged. The direct comparison in item 6 adds evidence the
suite alone could not give: the state is identical to the base's, not just within tolerance.

## Findings

- BLOCKER: none.
- SHOULD-FIX: none.
- NIT: none in this lens. One observation, not a finding: `regions.Bounds` is still spelled
  `tuple[tuple[float, float, float], tuple[float, float, float]]` rather than `tuple[Point, Point]`. The two are the same
  type, so there is no physics consequence.

## Counts

BLOCKER 0, SHOULD-FIX 0, NIT 0.
