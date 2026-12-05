# Step 6a delta round: Performance lens

**Scope.** The fold's diff only, `git diff 53f351e 9d614ef`, read against my round-1 report
(`round1_performance.md`), the author's fold notes in `README.md`, and `sim_core.md` §7, §9 and §10 at `9d614ef`. I
archived `53f351e` (whose `src/` is `bbe21d3`'s, the tree round 1 reviewed) and `9d614ef` to
`/tmp/claude-501/dlt-perf/{old,new}` with `git archive` and ran each on the worktree's `.venv` with
`PYTHONPATH=<tree>/src`. Nothing in the worktree was edited except this file. The scene is the T3 tile,
`tests/fixtures/scenes/alley_box.yaml` (12 × 4 × 4.8 m: 230,400 cells at 0.1 m, 1,843,200 at 0.05 m), with six
regions, or 130 with round 1's 124 added wooden boxes. **Machine load:** the Mac (8 cores) ran at a load average of
76–131 throughout. Best-of-N medians were 10–40 times the best, and at 0.05 m even the best times were 20 times round
1's (five fields: 222 ms best of 15, against 11.8–12.5 ms in round 1). I therefore use no 0.05 m wall time from this
round. Where a cost is new I count it exactly (bytes hashed, from the code's own counters) and convert with round 1's
SHA-256 throughput (2.6 GB/s, measured at load 6–10); the 0.1 m best-of-N times are given as a cross-check only. The
scripts are in `/tmp/claude-501/dlt-perf/s/` (not durable).

**Counts:** 0 BLOCKER, 0 SHOULD-FIX, 1 NIT.

## Round-1 findings

| Finding | Status | Evidence at `9d614ef` |
|---|---|---|
| P1 SHOULD-FIX, frames don't share region masks | **fixed** | `grid.py::CellStore.regions` caches its `Region` table, keyed on `(field_version("region_id"), _topology_version, len(_regions))`. Rerun of round 1's `mem.py` (130 regions, 0.1 m, two consecutive physics-tick frames, every region read): `53f351e` 0 of 130 masks shared, `9d614ef` **130 of 130**. A frame whose regions were all read again holds no private masks (30.0 MB per frame at 0.1 m before). A `regions` read is now a cache hit: about 0.5 µs, against 7 µs (6 regions) and 137 µs (130) before, best of 3,000. Only `Topology.paint` and naming write `region_id` (`grid.py` lines 406–426); a strike's destroy doesn't, so strikes don't invalidate the cache. A rebuild inside a window now builds over `_frozen("region_id")`, a counted copy (0.46 MB at 0.1 m, 3.7 MB at 0.05 m), paid only on a tick that paints or names and then reads regions. |
| P2 NIT, §9 measured a tick that never happens | **fixed** | §9 now says "a tick rehashes only what it wrote, adding 30–40% to a physics or strike tick". Checked below. |
| P3 NIT, `tobytes` copy before hashing | **fixed** | `tick_digest.py::array_member` hashes `np.ascontiguousarray(values, dtype=le)` through its buffer. `s/eq.py` on the new tree, 0.1 m, after six ticks: every cell field's digest equals the old `sha256(...tobytes())` digest and `nbytes` equals the array's, for all five fields; a non-contiguous big-endian array also gives the old digest (`ascontiguousarray` copies then, as it should). Per-tick counters (`counters.py`, ticks 2–13 with a fire and a strike) are byte-identical between the trees: `digest_bytes_hashed` 1,844,082 on a physics tick, 922,530 on the strike, 882 on a quiet tick; `cells_copied` 2,995,200 and 2,764,800. The golden moved only because member 4 gained a column (W2), not because of this change. The 0.37 ms per physics tick at 0.05 m saved is round 1's measurement; I could not remeasure it at this load. |
| P4 NIT, `region_id` copied in windows that don't write it | **deferred, trigger accepted** | Left, with "B5's profile pass" as the trigger (README, open items). B5 is where `cells_copied` gets its budget, so the cost will be weighed there. The copy is still 2 bytes per cell per window (`cells_copied` 13 field widths on a physics tick, unchanged). I would also have accepted 6.0a's fuel fields as the trigger, since they add to the same copy. |

## New findings

### DP1 NIT: `simulation.py::Simulation.checkpoint`: every member is rehashed on each call, even when the live digest already holds it at the same key

**Cost.** Before the fold a checkpoint reused the last tick's member digests: 0.011–0.03 ms at both spacings. Now it
builds a fresh `StateDigest` and hashes every state member. By the code's own count (`StateDigest().rest(...)`'s return
value, `s/bytes.py`) that is **3,687,107 bytes at 0.1 m and 29,491,907 at 0.05 m** (16 bytes per cell: material 1,
original_material 1, integrity 4, temperature 8, region_id 2). At round 1's 2.6 GB/s that comes to about **1.4 ms at
0.1 m and 11.3 ms at 0.05 m**, plus member 4: `footprint_digest` costs about 31 µs per region (0.19 ms for 6 regions,
4.1 ms for 130, best of 75). With 130 regions the total is about 5.5 ms at 0.1 m and 15.5 ms at 0.05 m. At the max
profile's 5×10⁶ cells it is about 80 MB, roughly 31 ms. Cross-check at 0.1 m under this load: checkpoint best of 15 was
2.44 ms (six regions), against 2.14 ms for the five fields plus 0.19 ms for the regions in the same run. The parts add
up.

**Why it is only a NIT.** Nothing on the shipped path calls `checkpoint()` yet (`grep` over `src/` and `scripts/`
finds only its definition). Step 9's save will also write those 29 MB, and serializing them will cost about as much as
hashing them, so for a save it doesn't matter. It becomes a cost when a caller checkpoints often: rollback snapshots,
replay seek keyframes, or a per-tick autosave would add about one physics tick's digest cost (+11 ms at 0.05 m) each
time.

**The cost buys nothing over the key check.** The docstring gives two reasons for hashing fresh: `imagination.place`'s
between-tick window, and a publication that raised. Both move the keys the per-tick digest already trusts
(`place` moves `field_version` and the topology version; a rolled-back or unpublished tick moves `field_version`
through the window or the rollback). `test_a_region_named_between_ticks_moves_the_regions_member_and_still_restores`
relies on exactly that: the live run's member 4 follows `place` through its key. If the keys are trusted for every tick
digest, a key-checked `rest` over a copy of the live `MemberDigests` gives the same members and hashes only what moved:
zero bytes in the common case. If they are not trusted, the per-tick digest has the same hole.

**Fix (unverified, not run):** copy the live `MemberDigests` (its `_held` dict) and call `rest` on the copy, so the
live digest and its counters stay untouched, as the docstring requires. Or keep the fresh hash and put its cost
(16 bytes per cell plus about 31 µs per region) in §9's cost line, so that the first caller that checkpoints often
sees it. **Trigger if left:** the first caller of `checkpoint()` on the shipped path that runs more than once per load
or save.

## Other new costs I checked and found negligible

- **The region cache and its key, on every `regions` read:** a key tuple plus a dictionary compare. At about 0.5 µs a
  read, it is cheaper than before the fold at every region count (above). `CellFrame.of` still copies the mapping
  (`dict(grid.regions)`), but the `Region` objects and their masks are shared.
- **`Checkpoint.check`:** 2 µs (6 regions) and 8 µs (130), best of 300, independent of spacing. It runs once per
  restore, next to a restore that rehashes every member (round 1: 6.1 ms at 0.1 m, 48.8 ms at 0.05 m).
- **Member 4's `solid` column:** the regions member takes 0.190 ms against 0.194 ms before (6 regions) and 4.12 ms
  against 4.19 ms (130), best of 75, so the column costs nothing measurable. The cost is `footprint_digest`, about 31 µs
  per region, which predates the fold. Member 4 is rehashed only when the topology version moves: quiet ticks still hash
  882 bytes. Every naming or paint at rest rehashes all R footprints (4 ms at 130 regions). That predates the fold too,
  and it is per edit, not per tick.
- **`Simulation.__init__` now builds frame 0 before `_adopt`:** the same `CellFrame.of` call as before, moved. No change.
- **`restore` republishing the checkpoint's `Frame`:** it saves the `CellFrame.of` call restore used to make. A
  checkpoint now keeps its frame alive. The frame's arrays are the read-only owners the checkpoint already shares, and
  its masks are the store's shared cache, so it pins no extra memory beyond masks already read.
- **`encoding.CHANNELS` lookup in `snapshot`:** one dictionary `get` per field. The keys and arrays are those of round
  1, whose encoder measured 2.42–2.59 ms at 0.1 m. Not remeasured at this load.

## Claims checked

- **§9 "adding 30–40% to a physics or strike tick":** round 1 measured +29–33% (physics, 0.1 m), +37–42% (strike,
  0.1 m), +39% (physics, 0.05 m) and +41% (strike, 0.05 m). P3 takes about 5% off the digest's share (0.37 of 5.9 ms
  for `temperature` at 0.05 m), which puts the physics tick at 0.05 m near +37% and the strike near +39%. "30–40%" is
  correct to within the scatter of those runs. It slightly understates the round-1 strike figure at 0.1 m (42%, measured
  before P3) and slightly overstates the low end of the physics figure (29%). True as a range.
- **§9 "Combining takes 6–10 µs":** brackets the author's 6.4 µs and my 10.4 µs from round 1. True.
- **§9 "the five cell fields hash in 1.6 ms at 0.1 m (12.7 ms at 0.05 m)":** these were measured with the `tobytes`
  copy, so after P3 they are an upper bound, by about 0.05 ms at 0.1 m and 0.37 ms at 0.05 m. True as written.
- **README P1 row, "Frames share masks again":** true, 130 of 130.
- **README P3 row, "no `tobytes` copy":** true, with the same digests.
- **`checkpoint.py` docstring, "shares them with the world it was taken from rather than copying them":** true for the
  arrays. It no longer says the checkpoint is cheap, which is correct, since DP1's hashing now dominates its cost.
