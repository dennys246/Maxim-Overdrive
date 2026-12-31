# Determinism and replay, round 1: the grid.py split (42f6e0a0)

## Summary

I found no BLOCKER, no SHOULD-FIX and no NIT under this lens. With a different hash seed in each run, base and HEAD
wrote byte-identical logs for the scripted golden session: the header, including the registry digest, and all 40 tick
digests. A mutation that changes only the region member's bytes goes red on this Mac in a test with a pinned digest that
does not depend on the platform.

## What I checked

**The diff.** I read all of `split.diff`, concentrating on the parts this lens cares about:
- the new `src/simcore/core/regions.py`;
- `grid.py::MaterialGrid._new_region`, which now calls `new_row`;
- `tick_digest.py::_regions` and `footprint_digest`;
- `checkpoint.py`, where the region table goes into a state and comes back out of it;
- `imagination.py::judge` and its `MAX_REGION_ID` read;
- the moves of `Point` and `CellState`.

**What could feed a digest, a save or a comparison.** I grepped `src/simcore` for `__qualname__`, `__module__`,
`__name__`, `pickle`, `copyreg`, `repr(`, `inspect.` and `asdict`, then traced every hit:
- `__name__` only appears in error messages, plus `log_step`'s exception class name, which is unrelated to these types.
- `repr` only appears in `digest.py`'s float text and `checks.shown`.
- `asdict` only feeds the registry digest (`FIELDS`, `INPUTS`), the config, the budget and intents. `fields.py` is not
  in the diff.

**The region member and checkpoints.**
- `_regions` hashes plain values in a fixed order: `(name, id, int(solid), footprint_digest(...))`, sorted by name.
  `footprint_digest` hashes the float values in c14n-1. Neither the class's identity nor its module enters the bytes.
- `checkpoint.py` rebuilds `RegionEntry(r.id, r.footprint, r.solid)` from values and checks that ids run 1..n.
- Dataclass `__eq__` compares `__class__`, but `RegionEntry` and `Region` moved together, so their relationship is
  unchanged.
- Nothing pickles these types, and no save format holds them yet.

**`new_row` against the old `_new_region` body.**
- The name check, the clash scan in insertion order, `rid = len(table) + 1` and the cap check are the same statements
  in the same order.
- `_new_region` passes `self._regions` itself, so the table keeps insertion order.
- `MAX_REGION_ID` is still read as a module global at call time, by both `new_row` and `judge`
  (`regions.MAX_REGION_ID`). The two monkeypatching tests therefore reach both readers, as before.

**Import order.** `regions.py` imports only `checks`, `geometry`, `readonly`, `refusals` and `schema`, none of which
imports `grid`, so it adds no import cycle. It holds no mutable module state; `REGION_NAME` is a constant `Text`.

**Scans.** The nondeterminism scan (`test_determinism.py`, `SRC/CORE` rglob) and the ownership scans (`SRC.rglob`) find
files by glob, so they cover `regions.py` automatically. `pyproject.toml` lists `simcore.core.regions` in both forbidden
lists.

**Stale references.** No code in `src/`, `tests/` or `scripts/` still reads `grid.MAX_REGION_ID`, `grid.REGION_NAME`,
`grid.Point` or `grid.CellState`. The remaining mentions are in historical review records under `docs/design/reviews/`,
which is correct.

## What I ran

All runs were in `<scratchpad>/review_split/determinism_copy`. I confirmed that `simcore.__file__` pointed into the copy
each time.

1. **Base against HEAD, bit for bit.** I built `_base/` inside my copy from the base export's `src/` and `tests/`, plus
   HEAD's `data/` and fixtures, which the diff doesn't touch. I ran `test_replay.record_golden()` on each:
   - HEAD with `PYTHONHASHSEED=$RANDOM`, base with `PYTHONHASHSEED=12345`.
   - Leaving out the environment block, the two logs (64 lines each) were **IDENTICAL**: the header (registry, scene,
     content, budget and navigation digests) and all 40 tick digests.
   - The session names a region through `imagine` at tick 4 and destroys cells at ticks 3 and 5, so it moves the
     regions member and the debris members.
2. **The lens's tests at HEAD.** `pytest tests/test_tick_digest.py tests/test_checkpoint.py tests/test_replay.py
   tests/test_determinism.py -n 4`: **209 passed**. That includes `test_runs_in_processes_with_different_hash_seeds_agree`
   and both bar-4 replay tests.
3. **Would the tests catch a change?** I mutated `regions.new_row` to store a footprint whose centroid moved by 1e-9 m,
   a change only the regions member's bytes can see.
   - The same four modules gave **1 failed, 208 passed**. `test_tick_digest.py::test_the_digest_of_one_tick_is_its_golden_bytes`
     went red: `f398e04b…` against `5e971a52…`.
   - The scripted session's digest moved from tick 1.
   - The guard is a pinned golden that does not depend on the platform. It catches a change in the region rows' bytes
     on any machine, not only on CI's Linux image.
   - I restored the file and diffed it clean against the export.

## Pre-existing, not this diff

On this Mac the committed golden (`tests/fixtures/replay/v2/alley.log`) splits from a local recording at tick 3. That is
expected, because the bit entries differ, and it means
`test_the_committed_golden_replays_digest_for_digest_where_its_bits_match` compares no digest off CI. It is the existing
known gap `replay-across-environments-checks-no-outcome-class`. Step 1 above covers this diff's equivalence on one
machine instead.

## Findings

- **BLOCKER:** none.
- **SHOULD-FIX:** none.
- **NIT:** none under this lens.

A note outside the lens, for the Architecture reader if they want it. `grid.py` still imports `Footprint`, `Region` and
`RegionEntry`, so `from simcore.core.grid import Region` still resolves as an implicit, undeclared re-export. The
commit's "no re-export through grid" is true of the importers in the tree, but nothing stops a new one. It has no effect
on determinism.

## Counts

BLOCKER 0, SHOULD-FIX 0, NIT 0.
