# Delta round: Wire integrity (agent line part 4, `phase1/agents-log`)

Reader: Wire integrity, the round-1 reader. Tree: `<export>` (`export_delta`), the fold read from `FOLD_DIFF.patch`.

**Tree caveat, first.** Another delta reader was mutating `<export>` while I read it: at 10:22, after the patch
(10:19), `src/simcore/host/lane_chains.py` held an unformatted `Chains(..., owners=...)` parameter and `recorder.py`
passed it, neither in the patch, and `tests/test_zz_probe_delta_arch.py` was present. I therefore copied the export
(spikes excluded) to a private tree, put those two files back to the patch's post-image, and checked that
`patch -R --dry-run FOLD_DIFF.patch` applies cleanly to every patched file. Every result below comes from that copy.
Files outside the patch whose mtimes were also later than the patch (`intent_log_v2.py` among them) could not be
confirmed pristine.

Ran, in the copy: `tests/test_formats.py`, `test_intent_log.py`, `test_agents_log.py`, `test_sem_lanes.py`,
`test_replay.py`, `test_stimuli_wire.py`, `test_checkpoint.py`, `test_bodies.py`, plus my probes
(`tests/test_zz_wire_delta_probe.py`, copy only). 4771 passed and 2 xfailed (the two unrelated body gaps). Four failed:
two are my probes for finding W-D1 below. The other two are
`test_replay.py::test_the_committed_golden_replays_digest_for_digest_where_its_bits_match` and
`::test_the_golden_is_the_scripted_session_recorded_on_linux`, which fail with `FileNotFoundError` because
`tests/fixtures/replay/v3/alley.log` is missing. That golden was already known to be absent and is still to be
recorded. Until it is, the branch's suite is red and the gate cannot pass.

## Round-1 statuses (read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| B-1 (unknown row crashes the writer) | **fixed** | `npc_lanes.bound_rows` intersects with `schema.ROW_NAMES`. `test_a_join_with_a_table_its_world_cannot_hold_..._consumes_its_id[None-_UNKNOWN_ROW / Stub-_UNKNOWN_ROW]` is my round-1 probe, with and without a producer: the join is logged, refused `bindings_invalid`, its id consumed, and the replay is exact. The key of a refused join is compared with nothing (`replay._Lanes.joined` checks applied joins only), so leaving that row out of its key changes nothing a reader checks. `_check_tables` runs `validate_bindings` on restore. |
| B-2 (standing order with prefix keys) | **fixed** | `_check_standing` now compares with `sorted(...)` over the bodies' lanes. Pure probe (`npc1`/`npc10`) passes. `test_a_restored_segment_whose_body_keys_share_a_prefix_reads_and_replays_exactly` passes. |
| S-1 (rejoin keeps the old chain) | **fixed for a live segment; open on a restored one** | `Chains` pairs a lane by name and `owners` (`LaneKeys.owners`). `test_a_body_that_rejoins_the_tick_after_its_leave_...` passes. The same defect remains for a restored segment's standing lanes: new finding W-D1. |
| S-2 (v2 held to v3's chain rule) | **fixed** | `Chains(joins_carry_lanes=header.forms.joins_carry_lanes)` in `TickRule` and in `replay._Lanes`. `saw` is a no-op before v3. `test_a_v2_log_with_row_lanes_and_a_join_is_held_to_its_own_chain_rule` rebuilds my round-1 probe (a v2 header, a row lane, a join with no `lanes`, chains on the first line only): the log reads and replays exactly. |
| S-3 (`body_key` not a WireName) | **fixed** (O297) | `Join.__post_init__` applies `WireName`, so a key like `café` is refused `bad_identity_key` at construction (`test_a_join_whose_body_key_no_lane_can_name_is_refused_at_stage_1`). My probe: a v2 join line with `café` gets `read_line(lanes=False)`'s `bad_identity_key`, with "a log before v3" in the message. No `Join(` constructor in `src` outside `lines.py`, so no other producer exists. `npc_lanes.md` §2 is amended as O297 rules. |
| S-4 (more than 1,024 lanes) | **fixed** (one NIT, W-N4) | `Recorder._check_budget` refuses `over_budget` (`field="lanes"`) when `_lanes_after` exceeds `MAX_LANES`. That count includes the chains' lanes, the world's standing lanes and the batch's joins. `test_the_writer_refuses_a_tick_with_more_lanes_than_a_tick_line_lists` passes. |
| S-5 (SEM version orphaning) | **fixed** (one NIT, W-N3) | `_check_sem_versions` refuses only a version above this reader's. My probe: `bound_frame_version` 0 reads, 2 is refused `bad_version`. `replay._Lanes.sem` reports the version slots through `_differ`, since only `lanes` and `standing` are excluded. A bound lane's key holds the versions, so a bound lane under an older version is refused, as the code comment says. |
| S-6 (no goldens for v3's non-null forms) | **fixed** | The four new goldens are in `GOLDEN` / `GOLDEN_RECORDS` in `test_intent_log.py` and are compared byte for byte (`text == encode_line(GOLDEN[name]())`), then read back. `join_bound` uses the v1 table and the keys a world with a producer gives it, so a change to key derivation fails it. `header_restored` pins `producer` and `standing` with real keys. `record_pid` pins a non-null pid. `tick_npc` pins one row and two per-NPC chains read under the restored header. |
| N-1 (two constants) | **fixed** | `MAX_PID_BYTES` lives in `checks.py` only, imported by `intents.py` and `wire.py`. `RUN_SEED_MAX = RUN_SEED_LIMIT - 1`. |
| N-2 (key rows inline) | **fixed** | `_bound_key` uses `LaneKey(...).document()`. `_pairs` is gone. |
| N-3 (restatements) | **fixed** | `boundaries.md` §6.2 gives the `lanes` member without its form and points to `npc_lanes.md` §2. §2's standing span points to `sim_core.md` §14. |
| N-4 (restored row lanes not bound) | **deferred** (reader's status) | Trigger: part 11. `docs/plans/checklists.md:670` names it ("Wire N-4"). |

## New findings (fold-added code only)

### W-D1 SHOULD-FIX: a restored segment's standing body that leaves on the segment's first published tick, rejoined the next tick under its key, continues the old chain

`src/simcore/host/lane_chains.py::Chains.__init__` / `_last_of`, with `recorder.Recorder.__init__` and
`replay._Lanes.__init__`. Standing lanes start with owner `None` (`dict.fromkeys`), and `_last_of` extends any lane
whose recorded owner is `None`. `advance` keeps the old owner only if one was recorded:
`owners.get(name, self._owners.get(name))`. When the standing body leaves on the segment's first published tick, its
lanes are still in that tick's digests but already gone from `owners` (as I measured: `owners` is `{}` after the leave
tick), so the owner stays `None`. A rejoin on the next tick, under a new `actor_id`, then extends the old chain.
`npc_lanes.md` §5 and `sim_core.md` §14 say a rejoin's chain restarts at 32 zero bytes. The writer and replay share
the rule, so the replay is exact (probe `test_restored_leave_rejoin_replays` passes), but the log's bytes contradict
the format's owner, just as S-1 did. No golden pins the case.

Scenario (verified, copy): join `runner_a` (actor 1) at tick 1, run 2 ticks, checkpoint, restore with `tables={}`,
record segment 1: `Leave(3, 1)` at tick 3, then `join(2, tick=4, key="runner_a")` at tick 4. Tick 4's `runner_a:bound`
chain is `de4295ed…`, not `SHA-256(0³² ‖ digest)` = `17076fe8…`. The pure form: `Chains((), ("a:bound",))`, then
`advance(5, d, {})`, then `advance(6, d, {"a:bound": 2})`, gives a different chain from a fresh lane's.

Fix (verified, copy `wire_fix`): give `Chains.__init__` a keyword `owners` that seeds `_owners` for the standing lanes.
Pass `simulation.lanes.owners` from `Recorder.__init__`, and the replaying simulation's `lanes.owners` from
`replay.replay` into `_Lanes.__init__`. With that, the e2e probe restarts the chain and still replays exactly, and
`test_agents_log`, `test_intent_log`, `test_replay` (less the absent golden) and `test_sem_lanes` pass. **Seed both
sides.** Seeding only the writer, as the mutation I found in the shared export did, makes replay extend the chain the
writer restarted, so a valid log stops replaying. Add the scenario as a test.

### W-N1 NIT: the cap's derivation builds a join its reader refuses

`tests/test_agents_log.py::_longest_join`. The store keys are `wide * 63 + chr(0x10000 + i)`. Code points
U+10000–U+1003F include unassigned ones (U+1000C, U+10027, U+1003B, U+1003E), which are not `isprintable()`. So
`read_line(..., lanes=True)` on the cap test's own line refuses `instance.initial_stores[12].need`
`bad_identity_key` (verified). The **number** is still right. Every printable astral character is 4 bytes in UTF-8, so
a readable join of the same length exists. I swapped in `chr(0x1F600 + i)` (64 assigned emoticons): the line is
1,048,576 bytes, decodes (`_decoded`), reads back equal, and the cap tests still pass (verified). But as written, the
test proves the arithmetic, never that the reader accepts the line O295 says it accepts, and it relies on which code
points this Python's Unicode tables call printable.

Fix (verified): use `chr(0x1F600 + i)`, and have `test_the_table_cap_is_what_the_longest_join_line_leaves` read the
capped line back through `_decoded` and `read_line(lanes=True)`.

Otherwise the derivation holds as the longest a reader accepts. I checked each member against its reader:
- `apply_tick` < 2⁵³ and `actor_id` < 2³².
- Identity keys are at most 64 characters, and the `isprintable` rule excludes every 6-byte `\u00XX` escape, so 4 bytes
  per character is the maximum.
- `body_key` is printable ASCII, where `"` and `\` each take 2 bytes.
- The CIELAB ranges are `l` 0..10,000 and `a`/`b` ±12,800.
- `MAX_ENTRIES` = 64 stores, with values in `Real(±1e12)`, whose longest `repr` is 24 characters.
- The two lane keys have a fixed length.
- The writer logs a line of exactly `MAX_LINE_BYTES` including its newline (`> MAX_LINE_BYTES`), and the reader decodes
  it without the newline.

### W-N2 NIT: the v3 header's null-seed refusal names no line

`src/simcore/host/intent_log.py::read_log` line 302 calls `FORMS[...]` (`_as_written`) outside `_at`. Every other
header refusal reads "intent log line 1: …", but this one reads "a v3 header records its run_seed". The code and field
are right (`bad_shape`, `run_seed` / `environment.unidata_version`), and `test_a_v3_header_records_its_run_seed_...`
covers both fields. `Header.read` alone still accepts a v3 document with a null seed, which is harmless because
`read_log` is the only log reader in `src` and `scripts` (searched `Header.read`). Fix (unverified): wrap the call in
`_at(f"{what} line 1", ...)`.

### W-N3 NIT: §6.3 doesn't state the SEM-version rule the code enforces

`docs/design/boundaries.md` §6.3 says the version slots are "judged through the lane keys holding them, else
reported". `log_header._check_sem_versions` also refuses a version above this reader's, `bad_version`. That is a reader
rule others depend on (a later engine's log is unreadable here), and today it is stated only in the code comment. Add
a clause to §6.3, keeping its word budget.

### W-N4 NIT: the writer's lane cap isn't stated where the format is owned

`Recorder._check_budget` limits a tick to `MAX_LANES` (1,024) standing lanes. In effect that is at most 512 bodies
with no row lanes, and fewer with rows. Hosts and the agent line will hit that limit, but neither `sim_core.md` §14
nor `npc_lanes.md` §2 states it (searched "1,024", "MAX_LANES", "at most").

## Other fold items checked, no finding

- **v2 reader's new refusals.** A v2 join with a non-null `bindings` gets `bad_shape` "null in a log before v3"
  (probe). A non-WireName `body_key` gets `bad_identity_key` (probe). Both refusals run before the instance is read.
  The removed `TickRule` check for the presence of `lanes` is still enforced: `read_line` requires `lanes` in a v3
  join and refuses it as an unknown key before v3 (`known_keys`).
- **`MAX_TABLE_BYTES` in `BindingTable.__post_init__`.** The counts are checked first, then the canonical size,
  `over_budget`. That covers the reader, `Join` and restore. The table's bytes in the join line are the same canonical
  text, through `binding_table_document`.
- **`replay._Lanes.joined` with no report.** A committed but unpublished tick's joins are key-checked when their actor
  stands. A pre-v3 join there goes to `_unlaned`.

## Counts

BLOCKER 0, SHOULD-FIX 1 (W-D1), NIT 4 (W-N1–W-N4).
Round 1: 10 fixed (B-1, B-2, S-2–S-6, N-1–N-3), 1 deferred (N-4), and S-1 fixed on its scenario with the residual
filed as W-D1.
