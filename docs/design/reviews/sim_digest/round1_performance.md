# Step 6a round 1: Performance lens

**Scope.** The diff `origin/main...bbe21d3` (origin/main is ff025a9). I archived both trees outside the worktree
(`git archive`) and ran each on the worktree's `.venv`, with `PYTHONPATH=<tree>/src`. Nothing in the worktree was
edited except this file. The scene is the T3 tile, `tests/fixtures/scenes/alley_box.yaml` (12 × 4 × 4.8 m, six
regions: 230,400 cells at 0.1 m and 1,843,200 at 0.05 m), with one 60 kW fire on the crate and, where named, a 2×10⁵ J
strike on `wall_north` on a tick that runs no physics. For the many-region cases I added 124 wooden 0.4 m boxes in two
layers (130 regions). Each timing is the best of N, with N stated. Medians are given where they say something. The Mac
was shared and loaded: the load average was 6–10 for the per-tick and component figures below, then rose to 24–37,
which made the whole-run (bar 7) timings unusable (see "Bar 7"). What I measured: hashing per field; combining; the
digest's quiet-tick bookkeeping; physics, strike and quiet ticks in both trees at 0.1 and 0.05 m; per-tick
`cells_copied` and `digest_bytes_hashed`; a cProfile of 40 ticks in both trees at 0.05 m; `Region.cells` and
`CellStore.regions`; frame reads with 6 and 130 regions; mask sharing between frames; snapshot encoding; scene build;
checkpoint and restore. The scripts are in `/tmp/claude-501/rev-perf/s/`, which is not durable.

**Counts:** 0 BLOCKER, 1 SHOULD-FIX, 3 NIT.

## What the change costs per tick (measured, T3 tile)

| Tick | origin/main | bbe21d3 | Δ | Where it goes |
|---|---|---|---|---|
| physics, 0.1 m (N = 64, two runs) | 2.60 / 2.83 ms | 3.46 / 3.59 ms | +0.76–0.86 ms (+29–33%) | `temperature` rehashed: 1.84 MB, 0.76 ms |
| strike without physics, 0.1 m (N = 64, two runs) | 1.25 / 1.37 ms | 1.78 / 1.85 ms | +0.48–0.53 ms (+37–42%) | `integrity` rehashed: 0.92 MB, 0.38 ms |
| quiet, 0.1 m (N = 192) | 0.007 ms | 0.025–0.027 ms | +0.02 ms | records member, source rows, combine |
| physics, 0.05 m (N = 16) | 20.65 ms | 28.62 ms | +8.0 ms (+39%) | `temperature`: 14.75 MB, 5.9 ms |
| strike without physics, 0.05 m (N = 16) | 10.22 ms | 14.40 ms | +4.2 ms (+41%) | `integrity`: 7.37 MB, 2.9 ms |

The per-tick counters agree. On a physics tick `digest_bytes_hashed` is 1,844,082: `temperature` alone, plus 882 bytes
for the records, pilots and combine. On the strike tick it is 922,530: `integrity` alone. On a quiet tick it is 882.
`cells_copied` on a physics tick went from 2,534,400 (11 × 230,400) to 2,995,200 (13 × 230,400), as claimed. The
cProfile of 40 ticks at 0.05 m puts the difference in `_hashlib.openssl_sha256`: 72 ms over 16 hashing ticks, against
the 70 ms the per-field hash times predict. The rest is `tobytes` (+7 ms) and region_id's copy at window open. The heat
substep, strike loss and thermal step are unchanged.

So the digest adds about a third to every tick that writes cells. Per world second at 0.1 m (two physics ticks and
eight quiet ones) that is 5.3 ms before and 7.1 ms after (+35%). No stated budget is broken (bar 7, below; B5 has no
committed baseline). It is the price of §9's design: SHA-256 runs at about 2.6 GB/s here, on the hardware SHA path, so
a full-field hash cannot get much cheaper. I record the number so that B5's baseline is taken knowing what it includes,
not as a defect.

## Findings

### P1 SHOULD-FIX: `grid.py::CellStore.regions` / `grid.py::Region.cells`: each frame recomputes and holds its own copy of every region mask it reads

**Defect.** `CellStore.regions` builds new `Region` objects on every access. `CellFrame.of` takes one such table per
published frame, and `Region.cells` is a `cached_property` on that object. So the first read of a region on each new
frame computes `region_id == id` over the whole grid and then `frozen()`, a second whole-grid copy. The frame keeps the
result for as long as the frame lives. On origin/main a region's mask was stored once and shared by every frame until a
paint changed it. Now nothing is shared, although `region_id` changes only in Topology's batches, which are rare: no
physics or strike tick writes it.

**Measured** (`s/mem.py`, `s/reads.py`):
- Sharing between two consecutive physics-tick frames, 130 regions, 0.1 m: origin/main 130 of 130 masks shared;
  bbe21d3 0 of 130. A frame whose regions have all been read holds 30.0 MB of masks of its own at 0.1 m. By the same
  count (130 × 1.84 MB) that is about 240 MB at 0.05 m, and about 650 MB at the max profile's 5×10⁶ cells.
- First read of one region on a fresh frame: 0.047 → 0.069 ms at 0.1 m (N = 7), and 0.279 → 0.414 ms at 0.05 m
  (N = 5), for `temperature_mean`, whose own work is a single boolean index. The mask alone costs 0.015 ms at 0.1 m
  and 0.104 ms at 0.05 m (`ids == id` is 0.007 / 0.058 ms; `frozen()` copies the rest).
- Reading every region × every quantity is dominated by the reductions themselves (about 0.2 ms each at 0.1 m), so
  with 130 regions the whole sweep was 109–112 ms in both trees. The mask is 2–3% of that sweep, but up to +48% for a
  sensor that reads temperature alone.

**Failure scenario.** `phase1/agents` pins one frame per NPC (B5's owed "frames pinned per agent" row, which budgets a
frame as about one grid). Take ten NPCs each holding a different frame, in a scene of 130 regions at 0.05 m. On
origin/main the masks cost 240 MB once, shared. Here they cost up to 2.4 GB, ten private copies of identical masks.
On CPU, every frame (two physics frames a second, plus one per record tick) pays R × 0.10 ms at 0.05 m to rebuild masks
the previous frame already had: 13 ms per frame at 130 regions, about 26 ms per world second, which grows linearly
with the region count. Fire's solids and fuel objects (6.0a and later) are what add regions. Today's six-region tile
pays 0.1 ms per frame, so nothing fails now. The cost moved from memory held once to memory and CPU paid per frame,
and neither §7 nor B5 records the change.

**Fix (verified as a prototype, not as shippable code).** Cache the masks in the store, keyed on
`field_version("region_id")`, and hand that shared dict to every `Region` built at rest. The key moves on every paint
or naming and on every rollback, so a stale mask can't be served. Inside a window, use a fresh dict. What I ran: a
patched copy (`/tmp/claude-501/rev-perf/fix`, about ten lines in `grid.py`) restored sharing to 130 of 130.
`tests/test_checkpoint.py`, `test_tick_digest.py`, `test_frames.py`, `test_simulation.py`, `test_act_validation.py`,
`test_ownership.py`, `test_sem_bridge.py` and `test_imagination.py` passed on it (452 passed, 1 skipped, 5 xfailed). I
did not run the full suite, mypy or the lint on it. If the author keeps the per-frame design, the cost and the memory
model belong in §7 and in B5's pinned-frames row, with these numbers.

### P2 NIT: `docs/design/sim_core.md` §9 "Cost on the T3 tile": the measured case is a tick that never happens

§9 states the cost "on a tick that writes them all". No shipped tick writes all five fields. A physics tick hashes
`temperature` (plus `integrity` once thermal damage starts): 0.76–1.14 ms at 0.1 m and 5.9–8.8 ms at 0.05 m. A strike
hashes `integrity` (plus `material` when it destroys cells). `region_id` and `original_material` are hashed only on
Topology's paints. The upper bound is correct, and my figures are within 5%: five fields 1.47–1.52 ms at 0.1 m and
11.8–12.5 ms at 0.05 m, N = 15. The number B5 and bar 7 compare against, though, is the per-tick increase: +29–33% on a
physics tick and +37–42% on a strike at 0.1 m. §9 doesn't state it. **Fix (unverified):** state the physics-tick and
strike-tick costs, or the relative increase, beside the five-field bound. It is an in-place edit of one sentence.

### P3 NIT: `tick_digest.py::array_member`: an avoidable whole-field copy before hashing

`np.ascontiguousarray(values, dtype=le).tobytes()` copies the field into a new `bytes` before hashing it. The cell
arrays at rest are already contiguous little-endian arrays (`readonly.frozen`), and `hashlib.sha256` accepts the array
through the buffer protocol. Measured at 0.05 m (N = 15): `temperature` 5.90 ms with the copy against 5.63 ms without,
and the copy alone is 0.37 ms. That is 5% of the digest's cost on a physics tick, plus a transient 14.75 MB allocation
per physics tick (40 MB at the max profile). `nbytes` stays `values.nbytes`. **Fix (verified for the hash only):**
`hashlib.sha256(np.ascontiguousarray(values, dtype=le)).digest()` gives the same digest. I checked equality for all five
fields at 0.1 m (`s/eq.py`: all five equal) but did not run the golden-bytes test with it.

### P4 NIT: `grid.py::CellStore._open_window` / `_prepare_commit`: `region_id` is copied twice in every window that never writes it

Every window copies every channel at open and freezes every channel at commit. That pattern predates this diff, but the
diff adds a 2-byte field that no physics or strike tick writes. Cost: 0.012 ms per window at 0.1 m and 0.14 ms at
0.05 m (copy 0.067 ms + `frozen` 0.072 ms, N = 15), about 0.5% of a tick. It is also why `cells_copied` reads 13 field
widths, not 11. A copy-on-hand-out scheme would fix this and the same cost on `original_material`, but that is a window
redesign, outside this step. Recorded so the next field (6.0a's fuel tables) doesn't double it silently. **Fix:** none
proposed for 6a.

## Bar 7

Bar 7 asks that CPU per world second on the T3 tile at 0.1 m be no worse than PR 2's `advance(6.0)`, which
`reviews/sim_step/round1_det_perf.md` measured at 112–128 ms per 6 world seconds. From the per-tick figures above (load
7–8), 6 world seconds on bbe21d3 cost 12 × 3.46 + 48 × 0.025 ≈ 43 ms, about 0.34–0.38× PR 2's figure, against about
32 ms on origin/main. **Bar 7 holds, with margin.** My direct 60-tick runs (`s/bar7.py`, N = 7–12) ran at a load average
of 12–37 and gave 86–125 ms best case in both trees, with medians up to 268 ms. Those runs are contention, not the code,
and I don't use them. Rerun bar 7 on the mini before the hand-off if a whole-run number is wanted. B5's 20% regression
gate has no committed baseline yet. Had one been taken at origin/main, this diff would fail it: +35% per world second at
0.1 m. That is the reason for P2.

## Claims checked true

- **Five fields hash in 1.57 ms at 0.1 m and 12.7 ms at 0.05 m:** I measured 1.47–1.52 and 11.8–12.5 ms (best of
  15). The four fields before `region_id` (1.38 / 11.1 ms claimed) come to 1.33 / 10.3 ms. True within machine
  variation.
- **Combine in 6.4 µs:** I measured 10.4 µs over 10 members (best of 300, load 8). It is the same order. The old 0.7 µs
  was too low, as the author says. At 10 ticks a second it is negligible either way.
- **`cells_copied` 11 → 13 field widths on a physics tick:** true (2,534,400 → 2,995,200 at 0.1 m).
- **A member is rehashed only when its key moves:** true on the shipped path. Quiet ticks hash 882 bytes, physics ticks
  only `temperature`, strikes only `integrity`. After a rolled-back tick every cell field rehashes at rest (the rollback
  counter is in the key: 1.5 / 12 ms, counted in no tick). That happens only on a programming error, so it is not a
  finding.
- **A checkpoint copies nothing:** `Simulation.checkpoint()` takes 0.011 ms at 0.1 m and 0.012 ms at 0.05 m, the
  same at both spacings. `restore` takes 6.1 ms at 0.1 m and 48.8 ms at 0.05 m: the channels are frozen again and every
  member is hashed. That is below `from_scene`'s 11.0 / 66.1 ms, once per load, with no budget against it.
- **The snapshot's registry-driven encoder costs the same:** 2.35–2.41 ms on origin/main against 2.42–2.59 ms here
  (N = 30, 0.1 m), the same keys. That is noise.
- **Building scenes from `region_id`:** `from_scene` at 0.1 m takes 7.8 → 9.3 ms with six regions and 87.2 → 76.1 ms
  with 130 (N = 5). No regression worth a finding, and faster with many regions.
- **The digest's per-tick row building** (sources, exposure, records): `StateDigest.update` with no key moved takes
  4 µs. The closed segments are cleared every physics step (`SourceExposure.step`), so the rows stay bounded over a long
  run.
- **`CellStore.regions` per access:** 3 µs with six regions. The applier reads it three times per action and computes
  one mask (`_check_region`, 0.015 ms at 0.1 m). Per action, that is negligible.
