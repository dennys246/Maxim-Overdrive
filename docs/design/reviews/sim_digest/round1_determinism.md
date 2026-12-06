# Step 6a, round 1: Determinism and replay

Reviewer: Determinism and replay lens. Diff: `git diff origin/main...bbe21d3` (origin/main `ff025a9`). Scope: whether
`Simulation.restore(checkpoint)` is equivalent to the live run on every later tick (digest, `WorkCounters`, frames,
what an observer reads), whether the checkpoint misses state that `step` or the caches read, ordering and hash-seed
dependence, float paths, and whether the per-tick digest is a pure function of state and the tick's records. I read
`checkpoint.py`, `tick_digest.py`, `simulation.py`, `exposure.py`, `grid.py` (versions, rollback, region ids),
`physics.py`, `heat.py`, `deposit.py`, `frames.py`, the two new test files, and `sim_core.md` §2, §9 and §10. Probes
ran on an archive of `bbe21d3` outside the worktree (`<tmp>/rev-det/probes/p1.py`–`p3.py`); plants ran on separate
copies.

## Findings

### D1. SHOULD-FIX: a restore after a publication that raised gives its first frame the wrong cells

`src/simcore/core/simulation.py::Simulation._adopt`, `src/simcore/core/checkpoint.py::take` (and the comment on
`Checkpoint.frame_tick`).

**The defect.** `restore` rebuilds the first frame from the checkpoint's cells, stamped with the sequence and tick of
the live run's last published frame. That is correct only if no tick changed the cells after that frame was
published. The comment on `Checkpoint.frame_tick` claims exactly that: "no tick after it changed anything (a quiet
tick writes nothing)". The claim is false for a tick whose publication raised. `step` commits the window, moves the
clock and updates the digest, then `_publish` raises. `step`'s docstring says the tick stands with no frame
(`test_a_publication_that_raises_leaves_the_tick_counted_so_no_retry_applies_it_twice`). A checkpoint taken after
that pairs the earlier frame's sequence and tick with the newer cells.

**Failure scenario (probe `p2.py`, part A, run).** Run the checkpoint test's records to tick 10. At tick 11 (the strike)
make `_feed.publish` raise `MemoryError` once, then `checkpoint()` and `restore()`:

```
A after raising publication at 11: live latest 5 10 tick 12
A (seq/tick/time same, cells same) = (True, False)
   material cells differing: 27
   integrity cells differing: 81
   region_id cells differing: 0
  later ticks equal
```

Frame sequence 5 at tick 10 holds the pre-strike crate in the live run and the post-strike crate in the restored run.
An NPC reading frames after the restore sees the strike's damage one frame early, at `time_s` 1.0. One sequence names
two cell states, which is the replay-fidelity break the author's own flag says the "last frame" rule exists to
prevent. Digests and work counters on later ticks still match, so neither new test notices. This is rare (it needs a
publication that raises, for example `MemoryError`), but it is a soundness hole in a contract stated in `sim_core.md`
§2, and the false comment would mislead step 9 and 6c.

**Proposed fix (verified as a sketch).** Make the checkpoint carry the live run's latest `Frame` itself and have
`restore` republish that object instead of rebuilding a frame from the cells. A `Frame` is frozen, with read-only
arrays, so sharing it costs nothing. I patched a copy (`<tmp>/rev-det-fix`: a `last_frame` field filled by `take` and
used by `_adopt` in place of `CellFrame.of`). Probe A then prints `(True, True)` with 0 differing cells, and
`tests/test_checkpoint.py` passes (17 passed). The other option is for `take` to refuse when the state moved past the
last frame, which would need a flag that `_publish` clears. Either way, add a test: restore after a raising
publication on a cell-changing tick, then compare the first frame's cells.

### D2. NIT: no test restores right after a rolled-back tick or a raising publication

`tests/test_checkpoint.py::test_a_restore_matches_the_live_run_on_every_tick_after_it`

The brief asks for "restore at every kind of tick". The parametrization (`at` ∈ {0, 3, 5, 7, 8, 12}) covers
construction, mid-interval, a physics tick and each record tick. It doesn't cover a restore taken just after a
rolled-back tick (where `StateDigest.rest` and the rollback counter in `field_version` are involved), or after a
raising publication (D1). It also leaves out the tick just before a physics tick (4 or 9), where the exposure's
`start` and live `since` matter most. I ran all three, and today they pass:

- `p1.py` part C: restore at every tick 0–15 at 0.2 m, comparing digest, work and the frame (sequence, tick,
  `time_s`, every field) on every later tick. No mismatch.
- `p2.py` part B: roll back with `SourceExposure.end_tick` raising inside the window, after the records applied, at
  ticks 2, 7, 8, 11 and 15. Then restore from the rolled-back simulation and run to 16 against an uninterrupted
  run. `mismatches: []` for all five. (`p1.py` part B did the same with heat raising at physics ticks 5 and 10, also
  clean.)

So nothing is broken except D1, but a later change to `rest()` or to how `field_version` keys rollbacks has no test
holding a restore after a rollback to the live run. Trigger: D1's fold, which adds the raising-publication case
anyway.

### D3. NIT: `restore` checks members 1–4 but not the rest of what it adopts

`src/simcore/core/simulation.py::Simulation._adopt`, `src/simcore/core/checkpoint.py::Checkpoint`

The member check catches a changed cell field and a lost closed segment
(`test_a_checkpoint_whose_state_does_not_match_its_digests_is_refused`). Several adopted values are hashed by no
member and checked by nothing:

- `exposure_start`, the current physics step's first tick;
- the consistency of `sources`, which the applier reads and `end_tick` compares, with `live`, which member 2 hashes.
  Member 2 is built from `exposure.live()`, not from `world.sources`, so a checkpoint whose two disagree passes;
- `frame_sequence` and `frame_tick` (including `frame_tick < tick`);
- `tick` itself.

Today a `Checkpoint` is made only by `take`, so none of these can disagree on the shipped path. Plants confirm the
replay test catches a wrong `exposure_start` and a wrong live `since` on the ticks after: plant a (`exposure_start=tick`)
and plant b (`since := start` in `restored`) both fail `test_a_restore_matches_the_live_run_on_every_tick_after_it[3-0.2]`.
Plant c (`frame_tick = tick - 1`) fails the same test. When step 9's save reads a checkpoint back from a file, these
become fields a corrupted or hand-edited save can get wrong without being refused. Trigger: step 9's loader (the
save becomes a trust boundary).

### D4. NIT: the checkpoint doesn't carry the law tuple, and `restore` defaults it

`src/simcore/core/simulation.py::Simulation.restore` (`laws: Sequence[Law] = DEFAULT_LAWS`)

A checkpoint carries `config`, `limits` and `materials`, but not the laws the run was built with. Restoring a
checkpoint from a simulation built with a non-default tuple, without passing the same tuple, runs the defaults. The
member check passes (it covers state only), and every later tick diverges silently. The docstring for `Checkpoint`
says it holds what `restore` needs "to run tick `tick` and every tick after it as the live run does". Only the
default tuple is used on the shipped path today, so this is a NIT. The law tuple's names and versions belong where
6c's header puts them (§14); the checkpoint should carry them or `restore` should require them, so step 9's save
can't drop them. Trigger: 6c's header, or step 9's save.

## Claims checked true

- **The per-tick digest is a pure function of state and the tick's records.** Each member is a content hash, reused
  only while its key is unchanged. A cell field's key is `(rollbacks, version)`. `version` moves for every writable
  hand-out (`as_writer`'s revocation, the construction window's `_handed_open`) and for every `_set_cells` that
  changes a value. `rollbacks` never goes back, so no key a rolled-back window reached comes back with other content.
  The regions key is `(rollbacks, topology_version)`, and every table change sets `_edited`. The sources and exposure
  keys are their rows. Records are keyed by tick, so they are rehashed every tick.
- **Member order is fixed.** `MemberDigests._held` gets its keys in insertion order on the first `update` (registry
  fields, `sources`, `source_exposure`, `regions`, `records`, `pilots`), which is §9's order. Construction and restore
  both seed through `update`, so their order matches, and `restore`'s tuple comparison relies on that.
- **No hash-seed dependence.** No builtin `hash()` in `src/simcore/core`. Regions are sorted with `sorted()` over
  names, and exposure and sources over keys. Probe `p3.py` (a run to 7, restore, run to 16, all digests and work
  hashed) gives `320c4096…` under `PYTHONHASHSEED` 0, 1 and 12345.
- **Exposure order survives a restore.** `restored` rebuilds `_live` in sorted order and `_closed` sorted by key,
  where the live run has insertion order. Every consumer re-sorts stably by key (`values`, `closed`, `step`), and each
  key's segments keep their tick order. So the deposit sums its shares in the same order, and the power field gets
  the same bits.
- **The caches are a function of state.** `Deposit.keep` holds exactly the entries the current values need at
  `material`'s version, heat's faces are keyed on that version, and the bound is keyed on `bound_reads`' versions.
  `restore` starts versions and rollbacks at 0, but caches and member digests are built from scratch in the same
  `_adopt`, so the keys are consistent within the restored run. Rebuild counts match
  (`test_re_ignites_then_a_checkpoint_replays_the_live_runs_rebuilds`, and work equality in probes C and B).
- **Applier and physics hold no state across ticks outside the caches.** `Applier` holds only the world, and the
  damage laws are `STATELESS`. `Physics.work` is reset on each `start_tick`.
- **Region ids after a restore** come from `len(self._regions) + 1`, the same as in the live run.
- **The author's flag on the first frame is right for this lens,** apart from D1. Stamping the checkpoint's tick
  would give an observer another `time_s`, and the next published frame's sequence would then name two ticks. The
  last frame's sequence and tick reproduce the live `FrameView` on every later tick (probe C).
- **The tick 1 golden is machine-independent.** Tick 1 isn't a physics tick, so no law-computed float enters. The
  scene is boxes only, so footprints and centroids are plain Python IEEE arithmetic (no libm `pow`), and the masks are
  elementwise comparisons. Array members are hashed as little-endian bytes with an explicit `dtype.str`, and records
  have exact types. The golden stays valid while the material table and scene stay the same.
- **The new tests can fail.** Plants a, b and c (D3) each turn the replay test red, and the refusal test catches a
  hot temperature field and a lost closed segment.
