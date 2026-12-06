# Step 6a, round 1: Executor

## Scope

I read the diff `origin/main...bbe21d3` (`ff025a9..bbe21d3`) on `phase1/sim-digest`: `tick_digest.py`, `checkpoint.py`
and the changes to `simulation.py`, `grid.py`, `fields.py`, `frames.py`, `exposure.py`, `work.py` and
`protocol/encoding.py`, the new and changed tests, and the edits to `sim_core.md` §2, §7 and §9, the checklist, the
roadmap and the Known gap. I read them against the brief (`docs/plans/next_steps/6a_digest_and_load.md`), `rules.md`,
the review README and `sim_core.md` §2, §7, §9 and §10. What I ran:

- the brief's exit test in the worktree, read-only (`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`): every line
  passed, 29 tests in `test_tick_digest.py` and `test_checkpoint.py`, and `lint_standards.py` exited 0;
- the whole suite under branch coverage, on an untouched `git archive` copy of `bbe21d3`: 3,878 passed and 10 failed.
  All 10 failures read the tree through git (`test_lint_ids`, `test_lint_paths`, `test_records`, `test_tooling_config`'s
  ruff and tracked-file checks, `test_validation`'s shipped-file check) and fail only because the copy is not a
  repository. The eight changed source modules show 794 statements and 130 branches, 100% covered;
- five planted defects on a second copy, each against the whole suite or the modules that should catch it (listed
  under the findings and the checked claims);
- two scratch scripts, `place_ckpt.py` and `regions_member.py`, kept in my scratchpad and outside the tree, for E1
  and E2.

## Findings

### E1, SHOULD-FIX: `simcore/core/simulation.py::Simulation.checkpoint` takes stale member digests and a stale frame when the cells changed between ticks

`checkpoint()` copies the member digests that `StateDigest` held at the end of the last tick (`_state_members()`), and
the latest published frame's sequence and tick. It recomputes neither. That holds only if nothing changes the cells
between one tick's end and the checkpoint. `Checkpoint.frame_tick`'s comment says so ("no tick after it changed
anything"), and so does `restore`'s docstring ("the quiet ticks since changed nothing"). Two paths in this tree break
that assumption:

- `imagination.place` (the `TEMPORARY(phase1/sim-clock)` path that 6b replaces) opens its own window between ticks and
  paints cells and names a region on a grid the simulation already owns.
- A publication that raises after the commit. `step`'s docstring keeps it on purpose: the tick stands, with no frame.

Failure scenario, measured with `place_ckpt.py`: `from_scene` with the determinism scene at 0.2 m, then `step(())`,
then `place(grid, CRATE, (2.2, 2.2, 0.0))` (it succeeds), then `Simulation.restore(sim.checkpoint())` raises
`ValueError: the checkpoint's state does not match its digests`. The checkpoint is genuine and was taken at rest, yet
it is refused. If restore didn't check, the restored first frame would carry the placed crate under the live run's
frame sequence and tick, whose cells don't hold it. In the publication case, the restored first frame would carry the
committed tick's cells under the previous frame's sequence and tick.

How bad: `place` has no caller outside tests today, and 6b removes the path. The publication raise is hard to trigger.
Even so, the public `checkpoint()` makes a claim its own tree can falsify, and nothing tests or refuses it. Two fixes,
both unverified. Either `checkpoint` refuses when a member's key has moved since the last tick (a check that hashes
nothing), or the frame and members are taken from the state itself. Silently re-seeding the digest in `checkpoint()`
is not a fix: a run that checkpoints would then count different `digest_bytes_hashed` from one that doesn't.

### E2, SHOULD-FIX: `simcore/core/tick_digest.py::StateDigest.rest`, member 4's key has no test that fails when it breaks

§9 says member 4 (regions) is rehashed when the topology version moves. `rest` keys it on
`grid.field_version("regions")`. Planted defect: replace that key with the constant `0`, so member 4 is hashed once at
construction and never again. The whole suite stays green: the same 10 git-only failures as the unplanted copy, and
nothing else. No test changes the region table after construction and then looks at member 4.

Failure scenario: a region named mid-run, as 6b's `imagine` will do, leaves member 4 stale in the live run. The tick
digest still moves on that tick, but only through `topology_version` in the combination. The checkpoint then carries
the stale member 4, and `restore`, which recomputes it, refuses. Without that check, a replay from a loaded state
would have a different digest from the live run on every later tick. Measured with `regions_member.py`: on `bbe21d3`,
`place` of a new region followed by `step(())` moves member 4 and the restore succeeds; with the plant, the same
script's restore raises `ValueError`.

Proposed fix (verified as a test, by the run just described): a test that names a region between construction and a
tick, for example through `place` until 6b gives `imagine` a kind, then asserts that member 4 differs after the next
tick and that the restore succeeds. It goes red under the plant.

### E3, NIT: `simcore/core/grid.py::MaterialGrid` (the empty-grid constructor), temperature is special-cased by name, so the registry's `default` for it is never read

`values = {f.name: ambient_c if f.name == "temperature" else f.default ...}`. `FieldSpec`'s docstring says `default` "is
a new grid's value unless construction paints another", and `docs/generated/fields.md` now publishes
`temperature`'s default as 20. A scene whose ambient isn't 20 °C gets `ambient_c`, and no code path reads
`temperature`'s registry default. Either the docstring or the generated column claims something the code doesn't do.

### E4, NIT: `simcore/core/simulation.py::Simulation.restore` verifies only members 1–4, while the checkpoint holds more

Restore refuses a checkpoint whose cells, sources, `source_exposure` or regions don't match their digests. It doesn't
check `topology_version`, `exposure_start`, `tick`, the frame fields, `config`, or that `laws` equals the law tuple
the run used (a checkpoint taken under one tuple restores silently under `DEFAULT_LAWS`). For example,
`dataclasses.replace(cp, topology_version=cp.topology_version + 1)` restores without complaint, and every later tick's
digest differs from the live run's. The docstrings claim no more than the check does, and a checkpoint is an
in-memory value today. This becomes a trust question when step 9 reads a file; record it as that step's input rather
than leaving it implicit.

### E5, NIT: test comments that claim more than the tests do

- `tests/test_checkpoint.py::test_a_restore_matches_the_live_run_on_every_tick_after_it` labels `at` as "each
  record's tick". The records fall on ticks 2, 7, 8 and 11. The parameters cover 7 and 8; 12 is the tick after the
  strike, and neither 2 nor 11 is covered.
- `tests/test_checkpoint.py::test_a_checkpoint_whose_state_does_not_match_its_digests_is_refused` ends with "the
  refusals left the good one usable". Every restore builds new cells from an immutable checkpoint, so that line can't
  fail. It proves nothing about the refusals.
- `tests/test_tick_digest.py::test_a_zero_power_source_alone_moves_the_digest`: the first assertion,
  `a.digest != b.digest`, holds through the records member alone, because one run has a record and the other has none.
  The second assertion, on the sources member, is the guard. The test name overstates the first assertion.

### E6, NIT: `simcore/core/grid.py::Region.ids`, a default that gives a wrong-shaped mask without any error

`ids` defaults to `np.zeros(0, "uint16")` so that the dataclass's field order works. A `Region` built without `ids`
has `cells` of shape `(0,)`, not the grid's shape, and nothing refuses it. The only constructor in the tree passes
`ids`, so nothing fails today.

## Claims checked and found true

- The exit test passes as written. The marker and its roadmap bullet are gone.
- §9's byte form: `array_member`, `record_member` and `combine` are checked against an independent re-encoding in
  `test_tick_digest.py`. The member rows match §9's list: member 2's key, point, radius, power and since tick;
  member 3's key, value and ticks; member 4's name, id and c14n-1 footprint digest; member 5's index, refusal number,
  effect count and effects.
- §9's member order (fields in registry order, then sources, `source_exposure`, regions, records, pilots) holds through
  `MemberDigests`' insertion order, and the golden bytes for tick 1 pin it.
- `source_exposure.closed` is sorted by key and stably by tick, in the live run and after `SourceExposure.restored`
  alike.
- The commit's planted defects that I re-ran went red as claimed:
  - no reseat after a rollback: `test_a_rolled_back_tick_leaves_no_cache_a_later_state_reuses` and
    `test_a_retried_tick_counts_the_same_work_as_one_that_never_failed` (strike, quiet) fail;
  - an unnamed paint that keeps the owner: `test_each_cell_has_one_owner_and_ids_are_given_in_naming_order` fails;
  - the first frame stamped at the checkpoint's tick: `test_a_loaded_state_publishes_its_first_frame_at_its_own_tick`
    and four parameters of the restore-matches test fail.
- A checkpoint mid-interval (`at` = 3, 7, 8) restores with closed segments present, and every later tick's digest,
  `WorkCounters` and outcomes equal the live run's at 0.2 m and 0.1 m.
- `digest_bytes_hashed` holds exact values on a quiet tick (the combination alone) and on a physics tick
  (`temperature` plus the combination).
- `region_id` is u16. Ids run from 1 in naming order, and the 65,536th region is refused (`OUT_OF_RANGE`, as the
  README states). `region_id` is in `_EDITED_ONLY` and isn't handed out writable even to construction.
- The registry's readers: a planted cell field appears in storage, the frame, the snapshot and the digest. Snapshot
  keys keep their pre-change order (`material`, `crack`, `glow`, `temperature_c`), and `region_id` has no snapshot
  channel.
- `sim_core.md` goes from 3,764 to 3,760 words, as the commit says.
- The checklist items marked done have the tests they cite.
- The first frame's deviation from the brief (the run's last frame, not one stamped at the checkpoint's tick) is
  flagged in the README as a matter for the owner. As built, it matches the new §2.
