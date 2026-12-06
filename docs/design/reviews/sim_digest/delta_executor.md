# Step 6a, delta round: Executor

## Scope

I read only the fold's diff, `git diff 53f351e 9d614ef` on `phase1/sim-digest` (`checkpoint.py`, the new `config.py`,
`fields.py`, `grid.py`, `simulation.py`, `tick_digest.py`, `protocol/encoding.py`, the changed tests, `sim_core.md`
§2, §6 and §9, O119, `CLAUDE.md`), against my round-1 report, the README's fold notes and stop rule, and the brief.
What I ran, never touching the worktree's files or git state:

- the brief's exit test in the worktree, read-only (`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`): the three
  greps pass, `test_tick_digest.py` and `test_checkpoint.py` give 43 passed, and `lint_standards.py` exits 0;
- the whole suite on an untouched `git archive` copy of `9d614ef`: 4,544 passed, 13 failed, 34 skipped, 11 xfailed
  (47 minutes on a machine other sessions were loading). Eleven failures read the tree through git or lint the
  repository, and fail only because the copy is not one (round 1 saw 10 of that kind; the two specgen1b spike tests
  and `test_lint_standards`' document test join them here). I reran four of them in the worktree: the two spike tests
  and the lint document test pass, and `test_records.py::test_record_text_is_the_readers_inverse` failed again on
  Hypothesis's 200 ms deadline (562 ms). That test is outside the fold's diff and timed out under load; it is noted
  here, not a finding, and the author's gate (`prepush.sh` on a quiet machine or the mini) decides it;
- eight planted defects, each on its own archive copy (`plant.sh`, kept outside the tree), listed under "Claims checked";
- three scratch scripts (`exp1.py` to `exp3.py`, outside the tree) for E1, DE1 and DE3.

## Round-1 findings: status read from the tree at `9d614ef`

| Finding | Status | What I checked |
|---|---|---|
| E1 (SHOULD-FIX): `checkpoint()` took stale member digests and a stale frame | **fixed** | `Simulation.checkpoint` now hashes a fresh `StateDigest` from the state it takes, and the checkpoint carries the published `Frame` object. My round-1 scenario (`step`, `place` a crate, `restore(checkpoint())`) now restores, and every later digest equals the live run's (`exp1.py`). The publication-raise case: restore republishes the frame the run showed (sequence 6, tick 15 on both sides after the run), and every later digest and `WorkCounters` equals the live run's (`exp2.py`). Taking a checkpoint before every tick leaves the live run's digests and `WorkCounters` bit-identical to a run that takes none, so the docstring's "touches none of this simulation's own digests or counters" holds. The fix leaves one gap of its own on the `place` path (DE1). |
| E2 (SHOULD-FIX): member 4's key had no test that failed when it broke | **fixed** | `test_a_region_named_between_ticks_moves_the_regions_member_and_still_restores`. My round-1 plant (the regions key in `StateDigest.rest` replaced by the constant `0`) goes red at `test_tick_digest.py:207`, the live run's member-4 assertion. The commit is right that the E1 fix alone hid this plant from the restore: the checkpoint's own fresh member 4 is correct either way, so only the last assertion catches it. Reverting the E1 fix (`members=self._state_members()`) goes red at `:204`. |
| E3 (NIT): temperature's registry default is never read for a new grid | **fixed** | `FieldSpec`'s docstring now says temperature's new-grid value is the scene's ambient, and `empty` says so at the special case. The generated `default` column (20) is then what an older save lacking the field gets, which the docstring's first clause states. Code and words agree. |
| E4 (NIT): `restore` verifies only members 1–4 | **deferred** (law tuple), partly fixed | `Checkpoint.check` now refuses a tick below 1, a frame tick outside `0..tick-1`, an exposure start outside `1..tick`, a live value whose since-tick is after the tick, sources that aren't the live values, and region ids not `1..n`; `restore` calls it first. I accept the README's trigger for the law tuple (6c's log header or step 9's save, whichever reads a checkpoint back first). Two things the check still can't see are outside that open item as written; DE3. |
| E5 (NIT): test comments claiming more than the tests do | **fixed** | The `at` parameters now include 2 and 11, so every record tick (2, 7, 8, 11) is covered and the comment says so; the unfailable "refusals left the good one usable" line is gone; the zero-power test's first assertion says it holds through the records member and that the next one is the guard. |
| E6 (NIT): `Region.ids` defaulted to a wrong-shaped array | **fixed** | `ids` has no default, so a `Region` built without it is a `TypeError`, and `__post_init__` refuses a writable array. A caller can still pass a read-only array of the wrong shape (`Region(id, fp, solid, frozen(np.zeros(0)))` builds, `exp3.py`), but the only constructor is the store's, which passes its own `region_id`. Nothing more is needed now. |

## New findings in the fold's diff

No BLOCKER. No SHOULD-FIX.

### DE1, NIT: `simcore/core/checkpoint.py::Checkpoint` (and `sim_core.md` §9), after an out-of-tick edit a restore matches the live run's digests but not its `WorkCounters`

The E1 fold turns a loud refusal into a silent difference. After `imagination.place` edits cells between ticks, the
live run's `StateDigest` still holds members keyed on the pre-edit versions, and its physics caches still hold the
pre-edit state; the restored run builds both fresh from the placed state. So the tick after the checkpoint rehashes
the edited fields in the live run and not in the restored one, and the next physics tick rebuilds caches in the live
run and not in the restored one.

Measured with `exp1.py` (determinism scene, 0.2 m, `place` of a 0.4 m wood crate after tick 2, then
`restore(checkpoint())`, both runs stepped to tick 8): the digests are equal on every tick, but on tick 3
`digest_bytes_hashed` is 19,224 in the live run and 882 in the restored one, and on tick 5 the live run counts
`stable_dt_evaluations` 1 and rebuilds `heat/deposit` and `heat/face_conductances` once each, against 0 and none.
The same happens with the checkpoint after tick 3. The cache part existed before the fold (round 1 never reached it,
because the restore refused); the digest part is the fold's design.

`Checkpoint`'s docstring promises "the same digests, work counters and frames", and §9 says "a replay hashes the
live run's bytes"; both are false on this path. `test_a_region_named_between_ticks_moves_the_regions_member_and_still_restores`
asserts that the restore is accepted and compares no counters, so nothing records the difference.

How bad: `place` has no caller outside tests, the outcome (digests) is preserved, and 6b moves imagined objects into
a tick's window, after which no edit happens between ticks and the difference cannot arise. Trigger: 6b. Until then
the docstring's claim is the thing that is wrong; a one-clause correction, or a note in 6b's checklist that its
`imagine` intent removes this case and should add a counters assertion to that test, would record it.

### DE2, NIT: `simcore/core/checkpoint.py::Checkpoint.check`, the live since-tick clause has no test that fails when it breaks

Planted defect: delete `or any(since > self.tick for _, _, since in self.live)`. `test_checkpoint.py` and
`test_tick_digest.py` stay green (43 passed). `test_a_checkpoint_whose_parts_disagree_is_refused` has no parameter
for it; `exposure-start` covers only the other half of that `if`. The clause does refuse a future since-tick on the
unplanted tree (`exp3.py`). Member 2 hashes the since-tick from `live`, so a since-only edit is still caught by the
digest; the clause is what refuses a checkpoint whose members agree with a future since-tick, which is the case
step 9's file reader meets. Failure scenario: a later edit drops or inverts the clause, and such a checkpoint
restores with no test going red. One more parameter (`live` with `since = tick + 1` and its members recomputed) closes
it.

### DE3, NIT: `simcore/core/checkpoint.py::Checkpoint.check`, two disagreements it still accepts, outside the README's open item

- A frame from another run: `dataclasses.replace(cp, frame=<the 0.1 m run's checkpoint frame>)` on a 0.2 m checkpoint
  restores, and the restored run's first frame has `dx_m` 0.1 over 0.2 m cells (`exp3.py`). `check` compares only the
  frame's tick. The frame can't be checked against the cells (after a raising publication they legitimately differ),
  but its geometry and sequence can.
- `topology_version`: `replace(cp, topology_version=cp.topology_version + 5)` restores, and every later tick digest
  differs from the live run's (round 1 E4's example, still true).

Neither can happen today: a checkpoint is an in-memory value only `take` builds. The README's open item names only
the law tuple; these two belong under the same trigger (6c's log header or step 9's save), named there so step 9's
reader inherits the list rather than rediscovering it.

### DE4, NIT: `tests/_imports.py::_NAMES_CORE`, a blank line left inside the frozenset

Removing `"typing.TYPE_CHECKING",` left an empty line in the middle of the `# fmt: skip` literal. Harmless; cosmetic.

## Claims checked and found true

- The exit test passes as written (above).
- The commit's planted guards. I re-planted each of the three the commit says first stayed green, and all are red now:
  - writable ids after an in-window edit (`regions` built over `self._channels["region_id"]` instead of `_frozen`):
    `test_a_region_reads_only_a_read_only_region_id` and one more test fail (`Region.__post_init__` refuses inside
    the window);
  - the cache key's row count (`len(self._regions)` dropped): `test_a_region_named_inside_a_block_is_in_the_table_at_once`
    fails;
  - member 4's live key: red at `test_tick_digest.py:207` (E2 above).
- Other plants, all red: `restore` without `checkpoint.check()` fails five of the six `parts_disagree` parameters (the
  sixth, `solid`, is the digest's case and stays green, as designed); the solid flag dropped from member 4's rows
  fails the tick-1 golden, `test_a_regions_solidity_is_in_its_member` and the `solid` parameter; `Simulation(world)`
  without the `authored` check fails `test_a_mid_run_state_is_refused_as_an_authored_world`; `checkpoint()` with the
  last tick's members fails the E2 test.
- The region cache's key is sound for every path I traced: an edit pops the field's view and bumps its version only
  when a value changed (an unchanged paint keeps a cached view whose content is equal); `region_id` is never handed
  out writable, so commit does not bump it and the in-window table stays valid after commit, its ids equal to the
  committed array; a rollback restores the versions and bumps `_rollbacks`, so no key reached in a rolled-back window
  recurs; a name that takes no cell moves only the row count, which is in the key. The gate's `require_read("regions")`
  runs before the cache, so a cached table never skips the read check.
- A2/W1: a checkpoint's world is not authored (`MaterialGrid.authored` defaults to `False`, only `empty` sets it), and
  `Simulation(world)` refuses it, as the new test shows at 20 ticks. `authored` is a plain constructor keyword, so it
  is a convention a caller could defeat by passing `True`; no code in the tree does.
- `array_member` hashes the contiguous little-endian array through its buffer and counts `nbytes`; the tick-1 golden
  (re-recorded for the solid flag only) and the independent re-encoding tests still pass.
- O119's `CHANNELS`: the snapshot's keys are pinned in order by the new W6 test, every `CHANNELS` key is a registry
  cell field, every channel is its own field or a quantization, and the planted `smoke` field is drawn raw under its
  name.
- `sim_core.md`: 3,764 words at `9d614ef`, the same as `main` (`ff025a9`); the round-1 tree had 3,760, so the fold
  put back 4 words and the document has not grown against its base. The commit's "stays at 3,764" is true against
  `main`.
- `SimConfig` and `T3` moved unchanged into `config.py`; `simulation.py` re-exports both, `config` joined the core's
  public surface and the membrane's forbidden list, and `typing.TYPE_CHECKING` left the core allowlist.
