# Delta round, Determinism and replay lens: agent line part 4 (`phase1/agents-log`)

Reader: Determinism and replay. Tree: `<export>` (export_delta) and `FOLD_DIFF.patch`. Round-1 report:
`docs/design/reviews/agents_log/code_determinism.md`. Fold claims: the "code round" table in
`docs/design/reviews/agents_log/README.md`.

**A warning about the shared export.** Other readers mutate `src/` in `<export>` while they plant. My first runs
there gave results that changed from one run to the next. One of my "originals" of `host/replay.py` was copied while
another reader's plant was in it: `_Lanes._kept` had lost its `_unlaned` exclusion (the M15 / D-5 plant). My restore
at 10:25:01 wrote that plant back into `<export>`. At about 10:29 I put the folded line back
(`return name not in self._unlaned and (...)`, checked against rp3.bak's text). **Any run another reader made
against `host/replay.py` between 10:25 and 10:29 may have run against a planted `_kept`.** The v2-log tests in
`test_agents_log` and `test_replay` fail under it. After that I worked only in a private copy (`<scratchpad>/dd_priv`).
I checked it against `FOLD_DIFF.patch`: every `+` line is present, no stale `-` line is left, and `_kept` is the
folded one. All results below come from that copy.

Baseline (private copy, folded): `test_agents_log`, `test_replay`, `test_intent_log`, `test_sem_lanes`,
`test_checkpoint` and `test_stimuli_wire` give **464 passed, 2 failed**. The 2 failures are the known golden tests,
failing because `v3/alley.log` is absent.

## Status of round-1 findings

| Finding | Status | Evidence read from the tree |
|---|---|---|
| D-1 BLOCKER (unpublished join never bound or key-checked) | **fixed** | `replay.py::replay` calls `joined` on every tick that isn't `rolled_back`; with no report, success is read from the world's standing set. `test_a_join_in_an_unpublished_tick_binds_its_lanes` passes, and it covers probe2's two plants (producer nudged at call 50 refused by name; `BOUND_FRAME_VERSION` moved refused at tick 1). Plant: revert to `if report is not None` and the test goes red. Residual edges: N-3, N-4. |
| D-2 SHOULD-FIX (rejoin the tick after a leave continues the old chain) | **fixed for its scenario**, with a new defect the fix introduced (N-1, N-2) | `Chains.advance(..., owners)` and `_last_of` restart a lane whose `actor_id` changed. `test_a_lane_whose_body_is_another_restarts_its_chain` and `test_a_body_that_rejoins_the_tick_after_its_leave_restarts_its_lanes_and_replays_exactly` pass. My round-1 scenario (leave at T, rejoin at T+1) now restarts at T+1. |
| D-3 SHOULD-FIX (bound check skipped past a first difference) | **fixed** | `check_bound(whole=first is None)` always refuses `(named or changed) and bound`, and skips only the unnamed and unchecked rules. `test_a_bound_lane_is_refused_even_when_a_later_tick_differs` (probe4's scenario) passes. Plant: skip `check_bound` past a first difference and the test goes red. |
| D-4 SHOULD-FIX (non-WireName `body_key` rolls the tick back) | **fixed** | O297: `Join.__post_init__` holds `body_key` to `WireName`, and `_named_before_v3` refuses a pre-v3 log's join `bad_identity_key` by name. `test_a_join_whose_body_key_no_lane_can_name_is_refused_at_stage_1` passes. |
| D-5 SHOULD-FIX (v2 golden no longer replayed) | **fixed** | `test_v2s_golden_replays_through_its_joins_where_its_bits_match` reads `v2/alley.log` (written 2), replays it and asserts no lane is named. It passes here; exactness is asserted only where bits match, so it is exact only on CI's image. |
| D-6 NIT (restore accepts tables without a producer) | **fixed** | `simulation.py::_check_tables` refuses tables without a producer and tables the archetype can't hold, and `tables` is now required. A marked `TEMPORARY(phase4/agent-save)` sits on the parameter. `test_a_restore_refuses_tables_its_world_would_have_refused_at_their_joins` passes. |
| D-7 NIT (every logged record of a joined actor gets a receipt) | **deferred**: harmless until a `speak` or rank-35 record exists. Trigger: the first `speak` or rank-35 host record (README code-round row). | `batch.py` is unchanged by the fold. |
| D-8 NIT (unpublished tick's receipts certified by no lane) | **fixed** | `npc_lanes.md` §7 gains the "An unpublished tick's receipts" bullet. |

## New findings (in what the fold added)

### N-1 BLOCKER: a leaving body's lanes restart their chains at 32 zero bytes on the leave tick
`host/lane_chains.py::Chains.advance` / `_last_of`. At the leave tick the body's lanes are still in the digests (they
stand through the leave), but `Standing.commit` has already dropped the body, so `owners.get(name)` is `None`. In
`_last_of`, `self._owners[name] not in (None, owner)` with `owner=None` becomes `old_id not in (None, None)`, which is
true. So the chain is reset to `_START`. The fallback `owners.get(name, self._owners.get(name))` is applied only to
the *stored* owner on the next line, not to the owner `_last_of` is given.

**Scenario (probe `probe_leave.py`):** bound join at 1, leave at 3, 4 ticks. Tick 3's logged `lane_chains` for both
`runner_a` lanes equal SHA-256(0³² ‖ digest₃), not SHA-256(chain₂ ‖ digest₃). Replay is exact, because the writer and
replay share the rule.

This is on the shipped path, for **every leave**. It contradicts `sim_core.md` §14 ("from 32 zero bytes at the
segment's start or the lane's entry") and `npc_lanes.md` §5 (a lane is its name and its `actor_id`, and the
`actor_id` hasn't changed).
- Chain bytes are log format, and the v3 golden is about to be recorded on CI. If it records this rule, a later fix
  changes committed logs.
- It also weakens what the leave-tick line certifies. A bound-lane difference between the last chained line and the
  leave tick is no longer named at the leave line. A whole replay still refuses it, but only by the generic "no
  lane_chains line names it" rule. Past any other first difference (`whole=False`), it is not refused at all.
- No test checks a leave tick's chain: `test_a_bound_body_that_leaves_…` checks only the lane names.

**Fix (verified):** compute the owner once, with the fallback, and use it for both the restart decision and the
stored owner:
```python
now = {name: owners.get(name, self._owners.get(name)) for name, _ in digests}
self._chains = {name: _chain(self._last_of(name, now[name]), digest) for name, digest in digests}
self._owners = now
```
With it, tick 3 extends the chain, the rejoin-at-T+1 tests still pass, and the six modules show only the 2
golden-missing failures. Add a test: leave at T, and T's chain equals SHA-256(chain_{T−1} ‖ digest_T).

### N-2 SHOULD-FIX: in a restored segment, a standing body whose leave lands on the first published tick never gets an owner, so a rejoin the next tick continues its chain
`host/lane_chains.py::Chains.__init__` (`self._owners = dict.fromkeys(...)`), `host/recorder.py::Recorder.__init__`
and `host/replay.py::_Lanes.__init__`. Standing lanes start with owner `None` and learn it only at an `advance` where
the body is in `owners`. If the body leaves on the segment's first published tick, it never is in `owners`, the owner
stays `None`, and `None in (None, new_id)` keeps the chain for the next body that takes the key.

**Scenario (probe `probe_restored.py`):** a checkpoint with `runner_a` (actor 1) standing; segment 1 has a leave at 4
(its first tick) and a bound join of actor 2 as `runner_a` at 5. Tick 5's chain ≠ SHA-256(0³² ‖ digest₅). Replay is
exact, because both sides share the rule. This holds whether or not N-1 is fixed.

**Fix (verified):** give `Chains` the standing lanes' owners at construction. Add
`Chains(..., owners=simulation.lanes.owners)` in `Recorder.__init__`, and the replaying simulation's owners in
`_Lanes.__init__`; the reader needs none, since it never advances. With N-1's fix as well, the probe restarts at
tick 5, and `test_agents_log`, `test_replay`, `test_intent_log`, `test_sem_lanes` and `test_checkpoint` give 402
passed and the 2 golden-missing failures. Add a test with this scenario.

### N-3 NIT: in an unpublished tick, replay treats a join stage 2 refused as applied when its `actor_id` stands
`host/replay.py::_Lanes.joined`. With no report, a join counts as applied when `record.actor_id` is in the
post-tick standing set. A join refused `duplicate_id` because its `actor_id` already stands (a body joined earlier)
passes that test. Its lanes are then key-compared, and its table's rows are added to `self.bound`. That contradicts
`npc_lanes.md` §2 ("a `join` stage 2 refuses opens no lanes, and replay compares its `lanes` with none").

**Probe (`probe_refused_unpub.py`):** `runner_a` joins with no table at 1. At tick 2, publication raises on a batch
holding `Join(actor 1, "ghost", TABLE)`. The replay against a re-keyed `core_temperature` row is refused "bound lanes
differ: core_temperature", and that row is bound only by the refused join. The published control is refused too, but
by the unchecked-tick rule, because every per-NPC lane is bound. So today the effect is which refusal fires, not
whether one does; hence a NIT.

**Fix (unverified):** decide "applied" as newly standing: actors in the standing set after the tick and not before
(`set(simulation.lanes.owners.values())` read before `step_tick`), or have `TickRaised` carry the batch's outcomes.

### N-4 NIT (residual of D-1, still open): a join and a leave of one actor in one unpublished tick are never key-checked
The actor isn't standing after the tick, so `joined` skips it. Its lanes never stand on a published tick, so no chain
is lost, but a key difference on that body is unseen. N-3's "outcomes on `TickRaised`" fix would close both
(unverified).

## Other checks (no finding)

- **Hash seed.** `probe_seed.py` covers two bound joins (`runner_a`, `npc10`), an unbound `npc1`, a leave at 20 and a
  rejoin at 21 under the freed key, a row lane, then a restored segment with a leave at 61 and a rejoin at 62. Under
  PYTHONHASHSEED 0, 1 and 12345 it gives identical bytes for both logs (`0ffd382a…`, `255e780f…`), and both replay
  exactly. The new sets in `owners` (MappingProxy over the sorted joined dict) and in `joined` and `check_bound` are
  used for membership or sorted. `ROW_NAMES & names` is sorted.
- **`check_bound`, every per-NPC lane bound.** `per_npc(n)` over `named | changed` also covers a lane on one side
  only (Executor S3's test passes). v2 logs are not affected: their lanes are in `_unlaned`, so never named, and a v2
  header's `standing` is null (a v2 log could not restore a body).
- **Writer and reader agreement.** `Chains.saw` is a no-op before v3 on the reader and replay alike, and the writer
  is always v3. `_lanes_after` now also counts the world's standing lanes, so an unpublished join's lanes are
  reserved (`test_the_reserve_after_an_unpublished_join_counts_its_lanes`). The `MAX_LANES` refusal happens before any
  line is written.
- **Restore.** `_check_tables` iterates sorted, and `MAX_TABLE_BYTES` is measured on the c14n document. Both are
  deterministic.

## Counts

Round-1: fixed 6 (D-1, D-3, D-4, D-5, D-6, D-8), fixed-for-its-scenario 1 (D-2, with the new defects N-1 and N-2),
deferred 1 (D-7), open 0. New: **BLOCKER 1** (N-1), **SHOULD-FIX 1** (N-2), **NIT 2** (N-3, N-4).

Probes: `<scratchpad>/dd_priv/probes_dd/` (`probe_leave.py`, `probe_restored.py`, `probe_seed.py`,
`probe_refused_unpub.py`, `probe_refused_pub.py`). Every mutation was restored, and the private copy is at the folded
state.
