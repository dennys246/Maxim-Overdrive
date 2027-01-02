# Code round, Determinism and replay lens: agent line part 4 (`phase1/agents-log`)

Reader: Determinism and replay. Tree: the export `rx_determinism/` (CODE_DIFF.patch against the docs-only commit,
REVIEW_DIFF.patch against main). All probes live in `rx_determinism/probes/` and were run with the agents-log venv;
`src/` was restored after each fix trial.

## What I checked

- Read `npc_lanes.md` (all), `sim_core.md` §9 and §14, `boundaries.md` §6.2–§6.3 and `sem_stimuli.md` §5, then
  `core/batch.py`, `core/stimuli/{npc_lanes,standing,lane_names,receipts}.py`, the `simulation.py` diff,
  `core/lines.py` (Join), `host/{lane_chains,replay,recorder,intent_log,intent_log_v2,log_step,environment}.py`
  and `sem_of` in `log_header.py`.
- Tests: `test_agents_log.py`, `test_replay.py`, `test_intent_log.py` and `test_sem_lanes.py` give 330 passed,
  1 xfailed (O268) and 2 failed. The 2 failures are the golden tests, failing only because `v3/alley.log` is not
  recorded yet. `test_determinism.py` and `test_formats.py` give 4358 passed.
- **Hash seed (probe3):** I recorded an 80-tick session under PYTHONHASHSEED 0, 1 and 12345: the scripted session
  with two bound joins, a leave, a rejoin of `runner_a` at tick 42 and a row lane. All three runs gave identical log
  bytes (sha256 `ec734f0d…`, 113 lines), and the log replays exact. Lane digests sort by (name, bytes), receipts
  sort by `seq`, and `Standing.commit` sorts its joined set. `left`/`present` sets are used for membership only. I
  found no iteration-order leak.
- **Rolled-back tick (probe5):** a producer that raises on the join tick rolls the tick back. The standing set stays
  empty (`Standing.draft` copy, commit after the window), the log ends `rolled_back`, and replay agrees.
- **Unrecorded inputs:** the producer's identity is in the world part, and a mismatch is refused before tick 1.
  Restore `tables` are unrecorded in the checkpoint, but the header's `standing` keys hold `bindings_digest`, so a
  wrong table is refused (test exists). Receipts are derived only from logged records' stage-2 outcomes, and the
  producer is called once per body per tick.
- **Writer/reader agreement:** I checked refused joins, unpublished ticks, leaves, no-row logs and segment > 0
  through `Chains.advance` against `Chains.placed`, and found no log the writer writes that the reader refuses.
  `_stamped` refuses a non-WireName key before logging.

## Findings

### D-1 BLOCKER: replay never binds or key-checks a join applied in an unpublished tick
`host/replay.py::replay` and `_Lanes.joined`. `lanes.joined` runs only when `report is not None`. An `unpublished`
tick, where the window committed and publication raised, has no report. Its join is applied and its body's lanes
stand from the next tick, but:
1. its keys are never compared with the replaying world's;
2. its two lanes never enter `self.bound`.

**Scenario (probe2):** `_publish` raises at tick 1, the tick of a bound join, and the session runs 105 ticks.
- Replaying with a producer nudged one quantum from call 50 returns `Replay(exact=False, lane_difference=50,
  lanes=('runner_a:bound',))`. It is not refused, though `npc_lanes.md` §5 says any per-NPC lane difference is.
- Replaying with `BOUND_FRAME_VERSION` moved (a key change) returns with no lane finding and no refusal at all. Only
  `unchecked=(1,)` makes it inexact.

Rarity: it needs publication to raise. But this is the exact case a bug report carries, and the contract's refusal
silently becomes "inexact".

The same gap gives a false difference on a **v2 log** with a join in an unpublished tick. The lanes are never added
to `_unlaned`, so our combined chain includes per-NPC lanes the log never had (by reading; not run, there is no such
fixture).

**Fix (verified):** call `joined` for every tick that isn't `rolled_back`. When `report is None`, take a join's
success from `simulation.lanes.standing.joined`. With that change, probe2 refuses both plants by name ("bound lanes
differ: runner_a:bound"; "tick 1: lanes … have other keys"). The three test modules then show 159 passed and 1
xfailed; the only failures are the 2 golden-missing ones.

Residual edge: a join and a leave of the same actor in one unpublished tick are not seen this way. Having
`TickRaised` carry the outcomes, or the standing draft's joins, would close it (unverified).

### D-2 SHOULD-FIX: a body rejoining the tick after its leave continues the old body's chain
`host/lane_chains.py::Chains.advance`. Lanes are keyed by name only:
`self._chains.get(name, _START)`. A leave at T keeps the lane in T's digests, because it stands through its leave's
tick. A rejoin of the same `body_key` at T+1 (a new `actor_id`) therefore chains from the departed body's last chain,
not 32 zero bytes. A rejoin at T+2 or later restarts correctly.

This contradicts `sim_core.md` §14 ("from 32 zero bytes at … the lane's entry") and `npc_lanes.md` §5 ("its chain
restarts at its entry … pairs the two by `actor_id`, never by name alone"). Nothing in the code pairs by `actor_id`.

**Probe1:** leave at 4, rejoin at 5. The logged tick-5 chain for `runner_a:bound` ≠ SHA-256(0³² ‖ tick-5 digest).
Replay is still exact, because the writer and replay share the bug.

Chain bytes are log format. Once logs (and the v3 golden) are written this way, fixing it later changes replay
results of committed logs and needs a version bump. There is no test of a rejoin anywhere (grep for
rejoin/restart).

**Fix (unverified):** the `TickReport` (or the batch's applied joins) names the lanes entered this tick, and
`advance` resets those to `_START`. Alternatively, `Chains` retires a left body's lanes after the leave tick's
advance. Add a test: leave at T, rejoin at T+1, chain equals SHA-256(0³² ‖ digest).

### D-3 SHOULD-FIX: a bound key change or named bound difference is not refused once a later tick differs
`host/replay.py::replay`, where `if first is None: lanes.check_bound()`. When any tick later ends otherwise, the
whole bound check is skipped. That includes bound lanes whose key changed in the header (known before tick 1) and
bound differences already named at an earlier `lane_chains` line.

**Probe4:** a restored segment replayed with another table (standing bound key changed), plus a tampered last
digest. Result: `Replay(exact=False, first_difference=7, sem=('lanes.runner_a:bound',))`, not refused. Without the
tampered digest the same replay is refused (`test_a_standing_lane_whose_key_moved_refuses_the_replay`). So a
*further* defect turns a refusal into a report.

**Fix (verified):** always refuse on `(named | changed) & bound`, and skip only the unnamed-difference and
unchecked-tick rules past a first difference (`check_bound(whole=first is None)`). With it, probe4 is refused
"bound lanes differ: runner_a:bound", and the three modules pass apart from the 2 golden-missing failures.

### D-4 SHOULD-FIX: a pre-v3 join whose `body_key` is a valid identity key but not a WireName rolls its tick back
`core/stimuli/npc_lanes.py::NpcLanes.digests` (via `lane_names`) and `core/lines.py::Join.__post_init__`.
`Join` still accepts any `identity_key` (printable Unicode, inner spaces). The simulation opens lanes for *every*
successful join regardless of the log's version, and `lane_names` raises `Refused` inside the window.

**Probe7:** `sim.step([join(1, tick=1, key="café")])` (lanes None, as a v2 log reads it) raises "a joined body's key
must be printable ASCII", and the tick rolls back. So:
- a v2 log that applied and published such a join now replays as a first difference, although `npc_lanes.md` §2
  says such a join "opens no lanes";
- any caller stepping a `Join` without going through `Recorder._stamped` gets a rolled-back tick, where the contract
  wants a stage-1 `bad_identity_key` refusal.

**Fix (unverified):** decide at the type. Either `Join` holds `body_key` to `WireName`, which breaks v2 reads of such
keys (so it needs a migration decision), or a join without lanes opens none in `Standing`, the simulation being told
"unlaned", and the WireName rule is applied at stage 1/2 as a refusal rather than a raise in step 4. The owner of
`npc_lanes.md` §2 should rule on which.

### D-5 SHOULD-FIX: the previous live golden `v2/alley.log` is no longer read or replayed by any test
`tests/test_replay.py`. `GOLDEN` moved to `v{INTENT_LOG.version}` (v3, not yet recorded). `v2/alley.log` is the only
committed Linux-recorded log with real `join`/`leave` lines, and no test references it now: `v0`/`v1`/`alley-raw2`/
`alley-3a` are each tested, and it is not.

Its world part still matches today's (probe6: no `content_mismatch`; on this Mac the run differs at tick 3, with bit
entries differing, as expected off the image). On CI's Linux image it is the one real evidence that v2→v3 migration
(null `lanes` joins, null producer, the `hash_seed` drop) replays bit-for-bit. That matters most while the v3 golden
doesn't exist.

**Fix (unverified):** add it to the older-golden tests. Read whole, migrated, joins' `lanes` None, and replayed
exact where bits match, the v3 golden's own rule.

### D-6 NIT: `Simulation.restore` accepts tables with no producer
`core/simulation.py::Simulation.restore`. Probe8: `restore(..., producer=None, tables={1: TABLE})` is accepted, and
every later `step` raises `ValueError` ("has a binding table and the world no producer") and rolls back. It should be
refused at restore, as a join with a table in a producerless world is refused at stage 2. Fix (unverified): check in
`Standing.__init__` that `producer is not None` when any joined body has a table.

### D-7 NIT: every logged record of a joined actor gets a receipt
`core/batch.py::apply_batch`. Any `LogRecord` whose actor is joined gets a receipt. `npc_lanes.md` §3 says `speak`'s
receipt stays host-side and contributes none, and rank-35 host records (whose `seq` is an index) are not intents.
Neither kind exists in the vocabulary yet, so today this is harmless. When they land they will silently enter the
bound lane, a lane-format change. A guard such as "kinds with a receipt" would make it explicit (unverified).

### D-8 NIT: an unpublished tick's receipts are certified by no lane
`npc_lanes.md` §7, `host/lane_chains.py`. Chains advance on published ticks only, so receipts digested at an
unpublished tick are never chained, and the next tick's world digest does not cover them. Replay already marks the
tick unchecked, so it is not exact, but §7's list of what lanes leave unchecked omits this case. Fix: a doc line in §7.

## Summary
BLOCKER 1 (D-1), SHOULD-FIX 4 (D-2–D-5), NIT 3 (D-6–D-8). Hash-seed independence, rollback of the standing set, and
writer/reader agreement hold in every case probed.
