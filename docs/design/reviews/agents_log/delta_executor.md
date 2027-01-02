# Delta round, Executor lens: agent line part 4 (`phase1/agents-log`), FOLD_DIFF.patch

Reader: Executor (round 1's). This is the last round. Tree: the fold's export.

**The export was contaminated, and every result below comes from a private copy.** Other readers' mutations
passed through the shared `<export>` while I worked. I saw `_Lanes._kept` without its `_unlaned` exclusion in
`replay.py`, and replay.py, recorder.py and intent_log.py had mtimes from edits that weren't mine. So I copied the
export, without `spikes/`, to a private directory taken after `replay.py` was restored. `git apply -R --check
FOLD_DIFF.patch` passes on that copy, and no added line is missing from any `src/` or `tests/` file. My early runs in
the shared export are discarded. The baseline, every mutation and every probe below were rerun on the private copy,
with `PYTHONDONTWRITEBYTECODE=1` and `PYTHONPATH=<copy>/src:<copy>`. I restored every mutation (`finally` restores,
checked with `cmp`). I made one edit in the shared export: a probe of the fix proposed in N-B1 below, on
`lane_chains.py`. I restored it from a backup and checked its `advance` line and the fold's hunk against the patch.

**Baseline (private copy).** `test_agents_log`, `test_replay`, `test_intent_log` and `test_sem_lanes`: 369 passed,
with the two `v3/alley.log` golden tests deselected. That golden is still absent, so those two still fail with
FileNotFoundError, as in round 1. The README says it is re-recorded after the folds. Branch coverage over those
modules plus `test_formats`, `test_checkpoint` and `test_stimuli_wire` reaches every line and branch the fold added
in `lines.py`, `recorder.py`, `lane_chains.py`, `replay.py`, `log_header.py`, `intent_log.py`, `intent_log_v2.py`,
`standing.py`, `npc_lanes.py` and `wire.py`. In `simulation.py`, `_check_tables` is fully covered too.

## Round-1 findings: statuses read from the tree

"Red" means I put the original defect back (or deleted the fix) and the named test failed. Then I restored it.

| Finding | Status | Evidence |
|---|---|---|
| B1 standing order (prefix keys) | **fixed** | `_check_standing` compares with `sorted(...)` over each body's two lanes. Red when the per-body order is put back: `test_a_restored_segment_whose_body_keys_share_a_prefix_reads_and_replays_exactly` (`npc1`/`npc10`). |
| B2 unknown row crashes the writer | **fixed** | `bound_rows` intersects with `ROW_NAMES`. Red when the intersection is dropped: the `_UNKNOWN_ROW` cases of `test_a_join_with_a_table_its_world_cannot_hold_…`, with a producer and without, logged and refused `bindings_invalid`, replaying exactly. Residue: the wrong-receptor and single-site cases I suggested go only through `test_stimuli_rows`, not through the log path. Those reasons can't crash the writer (the row exists), so the residue is not a finding. |
| S1 rejoin continues the old chain | **fixed** for the rejoin | `Chains` keys a lane by name and `actor_id`. Red when `_last_of` keys by name alone: `test_a_lane_whose_body_is_another_restarts_its_chain` and the rejoin-the-tick-after test. **But the mechanism breaks every leave tick: see N-B1.** |
| S2 unpublished join (replay) | **fixed** | `joined` runs on every committed tick, and a reportless tick takes the joins whose actors stand. Red when only joins with a report count: `test_a_join_in_an_unpublished_tick_binds_its_lanes` (both the nudge and the moved key). |
| S2 unpublished join (writer reserve) | **fixed** | `_lanes_after` adds the world's standing lanes. Red when they're dropped: `test_the_reserve_after_an_unpublished_join_counts_its_lanes`. |
| S3 phantom per-NPC lane | **fixed** | `check_bound` binds every `per_npc` name. Red when `per_npc` is dropped: `test_a_per_npc_lane_no_join_opened_is_refused`, with a bound body and in a rows-only log. |
| S4 `body_key` not a WireName at stage 1 | **fixed** (O297) | `Join.__post_init__` uses `WireName`, and a pre-v3 line is refused `bad_identity_key` by name (`_named_before_v3`, covered in `test_intent_log`). Red when `identity_key` is put back: `test_a_join_whose_body_key_no_lane_can_name_is_refused_at_stage_1`. This matches O297 as decided. |
| S5 null `run_seed` / `unidata_version` in v3 | **fixed** | `_as_written` refuses null. Red when the refusal is disabled: `test_a_v3_header_records_its_run_seed_and_unicode_data_version` (both fields). |
| S6 restore tables without a producer | **fixed** | `tables` is required, and `_check_tables` refuses a table without a producer or one its archetype can't hold. Red for each check deleted on its own: `test_a_restore_refuses_tables_its_world_would_have_refused_at_their_joins`. The rest carries a `TEMPORARY(phase4/agent-save)` marker. I did not run the marker lint; the gate checks it. |
| S7 reader admits phantom names | **fixed** (through S3, as round 1 said) | The reader still admits them. Replay refuses them now. |
| S8 M9 (left body's lanes stand) | **fixed** | Red: `test_a_bound_body_that_leaves_stands_through_its_leave_tick_and_retires`. |
| S8 M10 (absent body's table) | **fixed** | Red: the same test. |
| S8 M12 (`to_v2` ignores the line's seed) | **fixed** | Red: `test_a_v2_header_with_its_hash_seed_reads_in_its_own_form`. |
| S8 M15 (`_kept` without `_unlaned`) | **fixed** | Red: `tests/test_replay.py`. Its new `test_v2s_golden_replays_through_its_joins_where_its_bits_match` fails. |
| S8 M16 (row lane an NPC binds) | **fixed** | Red: `test_a_row_lane_a_logged_npc_binds_is_bound`. |
| S8 M20 (tables for absent actors) | **fixed** | Red: `test_a_restore_refuses_tables_for_actors_with_no_body`. |
| S8 uncovered paths (`lines.py` lanes order, lanes not a list, bindings type; recorder's already-stamped join) | **fixed** | Each has a test (`test_a_join_holds_its_lanes_and_table_to_their_types`, `test_a_join_line_whose_lanes_are_no_list_is_refused`, `test_a_join_already_stamped_with_its_worlds_lanes_is_logged_as_it_is`). Coverage now reaches all of them. |
| N1 unreachable `TickRule` lanes check (M14) | **fixed** | Removed. `read_line` holds the form by version. |
| N2 `NpcLanes.keys` has no caller | **fixed** | Removed. |
| N3 the pid length case | **fixed** | The comment now says the seq bound refuses it, and that the parts bound a pid to 114 bytes. |
| N4 docstring names the wrong plant | **fixed** | The test was rewritten for Wire S-5. It patches nothing, and its docstring makes no plant claim. |

## New findings (only in text or code the fold added)

### N-B1 BLOCKER: `lane_chains.py::Chains.advance` / `_last_of` restart every leaving body's chains on its leave tick

`advance` passes `owners.get(name)` to `_last_of`. On a leave's tick, the body's lanes are still in the digests,
since they stand through it (§14). But `Standing.commit` has already dropped the body, so `owners` no longer names
it, and the owner passed is `None`. `_last_of` then tests `self._owners[name] not in (None, None)`, and the stored id
(say 1) is not in that tuple. So it returns `_START`. The line after it in `advance` does keep the old id, as its
comment says, but only after the chains have been computed.

Scenario (run on the clean private copy): a bound `runner_a` joins at tick 1 and leaves at tick 3, and the run goes
to tick 4. Tick 3's logged `lane_chains` are `runner_a:bound 17076fe8…, runner_a:events 2d7387f4…`. Those are
`SHA-256(0³² ‖ d₃)`, a fresh chain. §14's rule, which the pre-fold code followed, gives `35e1deff…` and `b551ad22…`,
the extension of tick 2's chain. `sim_core.md` §14 says a per-NPC lane stands "from its `join`'s tick through its
`leave`'s" with its chain "from 32 zero bytes at … the lane's entry". `npc_lanes.md` §5 says the chain restarts only
for a new body.

The writer and replay share `Chains`, so replay still reports exact, and no test checks a leave tick's chain value.
The rejoin test checks only the rejoin tick, and the leave test checks only names. Every v3 log with a leave
therefore carries chains that a reader written to §14 refuses. The fold traded a rare defect (a rejoin, round 1's
S1) for one on every leave.

This is a blocker and not a should-fix because `session()`, the two-body script the pending `v3/alley.log` golden
records, has a `Leave` at tick 38. Recording that golden now freezes the wrong rule into a committed format fixture,
and undoing it later needs a re-record or a version decision.

Fix (*verified*): in `advance`, pass `owners.get(name, self._owners.get(name))` to `_last_of`. With that change the
probe's tick 3 gives `35e1deff…` and `b551ad22…`, the rejoin tests still pass, and the four modules pass (369
passed). Add a test that asserts a leave tick's chain is `SHA-256(previous chain ‖ digest)`. Plant: the current line.

### N-N1 NIT: `replay.py::_Lanes.joined` on a reportless tick counts a refused join as applied when its `actor_id` stands

On an unpublished tick, a join counts as applied when `record.actor_id in standing` after the tick. A join refused
at stage 2 for an `actor_id` that already stands (a duplicate id) passes that test. Its lanes and its table's rows
then go into `bound`, although it opened nothing. The effect: a row lane only that refused table names becomes
bound, so a difference on it is refused rather than reported. That needs an unpublished tick and a duplicate-id join
together. Found by reading, not run.

## Unverified

- O295's derivation, that `_longest_join` really is the longest join line, other than the test's own equality. I
  checked only that `identity_key` excludes characters c14n-1 would escape to more than 4 bytes (`isprintable`),
  and that the writer's bound (`> MAX_LINE_BYTES`, newline included) matches the test's measure. The Wire lens owns
  this.
- The `TEMPORARY(phase4/agent-save)` marker's roadmap listing (the gate's lint).
- That an earlier SEM version, now read (Wire S-5), refuses each bound lane through its keys. That is the Wire
  lens's question; I ran only the test the fold added.

## Counts

Round 1: 14 findings (B1, B2, S1–S8, N1–N4), all fixed. The S8 survivors M9, M10, M12, M15, M16 and M20 were each
replanted and went red. New: BLOCKER 1 (N-B1), SHOULD-FIX 0, NIT 1 (N-N1).
