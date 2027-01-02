# Re-check, Determinism and replay lens: agent line part 4 delta fold (`phase1/agents-log`)

Owner-ordered re-check of `DELTA_FOLD.patch` (tree 59e7d14b to b9bacc74), not a new round. Work copy:
`<scratchpad>/dd2_priv`, copied from `<export>` (export_dd2) and used by no one else. `simcore` imports from the copy
(`dd2_priv/src/simcore/__init__.py`). Every plant ran with `PYTHONDONTWRITEBYTECODE=1`, restored byte for byte, and
after all runs `diff -r` of `src/` and `tests/` against `<export>` shows no difference (only `__pycache__`).
Probes: `<scratchpad>/dd2_probes/` (`plant.py`, `test_zz_probe_dd2.py`).

## Suite counts

`test_agents_log`, `test_replay`, `test_intent_log`, `test_sem_lanes`, `test_checkpoint`, `test_stimuli_wire`, `-n 4`,
the two v3-golden tests deselected (golden not recorded yet; not a finding):
- default hash seed: **467 passed, 0 failed**
- `PYTHONHASHSEED=12345`: **467 passed, 0 failed**

## Fold statuses (set by this reader, read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| Determinism N-1 = Executor N-B1, BLOCKER (leave tick restarted its chains) | **fixed** | `lane_chains.py::Chains.advance` computes `now = owners.get(name, self._owners.get(name))` once and uses it for `_last_of` and the stored owners: exactly the fix my delta report verified. Plant (decide on `owners.get(name)` alone): `test_a_leaving_bodys_lanes_extend_their_chains_on_its_leave_tick` red. Shipped path checked by probe (below). |
| DA-1 = W-D1 = Determinism N-2 (restored segment's rejoin kept the old chain) | **fixed** | `Chains.__init__` seeds `_owners` from `owners=`; `Recorder.__init__` passes `simulation.lanes.owners`, `replay` passes the replaying simulation's, both read before any step (`owners` is a fresh `MappingProxyType` snapshot, so no aliasing). The reader (`TickRule`) passes none and never advances. Three plants, each red on `test_a_rejoin_over_a_restored_segments_standing_body_restarts_its_lanes_and_replays_exactly`: owners ignored in `Chains` (log chain differs), recorder only (log chain differs), replay only (`Refused: bound lanes differ: runner_a:bound, runner_a:events`). |
| DA-N1 (`joins_carry_lanes` defaulted) | **fixed** | Keyword-only, no default. `Chains(())` raises `TypeError: missing 1 required keyword-only argument`. All three production call sites pass it (`recorder.py:91` True; `intent_log.py:163` and `replay.py:100` from `header.forms`). |
| DA-N2 = Determinism N-3 = Executor N-N1 (refused join counted applied in an unpublished tick) | **fixed** | `replay` snapshots `before = frozenset(owners.values())` ahead of `step_tick`; `_Lanes.joined` uses `standing - before`. Plant (drop `- before`): `test_a_refused_join_in_an_unpublished_tick_binds_nothing` red, `Refused: bound lanes differ: core_temperature`. Remaining hole checked: two joins of one `actor_id` in one tick can't reach replay, since `TickRule.check` refuses a second line of one kind for one actor as out of key order, and stage 2 refuses an actor id that isn't above the last. |
| Wire W-N1 (unassigned code points in the cap's derivation) | **fixed** | `_longest_join` uses `chr(0x1F600 + i)`, i < `MAX_ENTRIES` (64): U+1F600 to U+1F63F, all assigned, still 4 UTF-8 bytes, so `MAX_TABLE_BYTES` is unchanged. The cap test now reads the line back. Plant (back to `0x10000 + i`): red, the reader refuses `initial_stores[12].need` (U+1000C is unassigned). |
| Wire W-N2 (header-form refusal named no line) | **fixed** | `read_log` wraps `written(...)` in `_at(f"{what} line 1", ...)`. `_at` keeps code and field; the test asserts both and anchors the message with `^intent log line 1:`. Plant (unwrapped): red, message `'a v3 header records its run_seed'`. |
| Bio-faithful N-4 (gap gave no numbers) | **fixed** (this lens checked the citations only) | `MAX_POINTS = 256` (`body/spec.py:30`), rows `core_temperature` and `tissue_temperature` (`stimuli/schema.py`), and `test_shipped_worlds_build_no_producer` (`test_agents_log.py:488`) all exist. "512" is an upper bound (two rows at 256 sites each). Whether `kind` should stay `trust boundary` is Bio-faithful's call. |
| Determinism N-4 (join and leave of one actor in one unpublished tick never key-checked) | **deferred**, reason: no chain is lost (the lanes never stand on a published tick), and the fix belongs with the saved-tick outcomes. Trigger: part 11's save step, as the README says. | Unchanged by the fold. |

## Chain rule against sim_core.md §14 and npc_lanes.md §5

§14: a chain starts "from 32 zero bytes at the segment's start or the lane's entry", and a per-NPC lane stands "from
its `join`'s tick through its `leave`'s". §5: "a lane is its name and its join's `actor_id`". The probe builds each
expected chain by hand from the `TickReport` lane digests and compares it with the logged `lane_chains`:

- **Leave tick** (bound join at 1, leave at 3): tick 3's logged chains = SHA-256(chain₂ ‖ d₃). They extend; they do
  not restart. Passes on the fold. With the N-1 plant, the probe goes red, so the probe exercises the shipped
  writer's path, not only `Chains` in isolation.
- **Rejoin the next tick** (actor 2 takes `runner_a` at 4): tick 4's chains = SHA-256(0³² ‖ d₄). Replay exact.
- **Rejoin within a restored segment, mid-segment** (`runner_a` standing in the checkpoint, segment 1 from tick 4,
  leave at 6, rejoin by actor 2 at 7): tick 4 starts at 32 zero bytes (segment start), tick 6 extends, tick 7
  restarts. Replay exact. The first-tick-leave case is the fold's own DA-1 test, planted red above.
- **v2 log**: `Chains.saw` is a no-op when `joins_carry_lanes` is false, and replay filters a pre-v3 join's lanes
  (`_unlaned`) out of what it advances, so `owners` can't affect a v2 replay. A v2 header's `standing` is null, so
  `owners` seeds nothing. `test_a_v2_log_with_row_lanes_and_a_join_is_held_to_its_own_chain_rule` and the v2 golden
  replay test pass.

## Determinism across hash seeds; writer and replay agreement

Both probe logs (leave/rejoin, and the restored segment) were recorded under `PYTHONHASHSEED` 0, 1 and 12345. They
were byte-identical (`093b284f…`, `a779db3d…`), and each replayed exactly under every seed. `now` is built in digest
order (sorted names) and `before` is used only for set difference and membership, so neither introduces an order. The
writer and replay build `Chains` from the same world state (owners before the first step), share `advance`, and are
fed the same `TickReport.lanes`. Every probe and every fold test replays exactly.

## New findings

**R-1 NIT, deferred.** `tests/test_agents_log.py::test_a_leaving_bodys_lanes_extend_their_chains_on_its_leave_tick`
is a unit test on `Chains`, fed `{}` as the leave tick's owners. That `{}` assumes what the world hands over at a leave
tick. Failure scenario: if `Standing.commit` ever kept a leaving body in `owners` until the tick after, or dropped it a
tick early, the unit test would stay green while the shipped writer's chains moved. No committed test asserts a leave
tick's logged chain end to end. Today my probe shows the world hands over exactly what the test assumes (the N-1
plant turns it red). Trigger: recording the v3 golden. The scripted session leaves at tick 38, so the golden pins
that tick's chain on the shipped path. If the golden is recorded without it, add the probe's leave-tick assertion as
a test. Proposed fix (verified as a probe, not as a committed test): `<scratchpad>/dd2_probes/test_zz_probe_dd2.py::test_leave_tick_then_rejoin_next_tick_shipped_path`.

No BLOCKER and no SHOULD-FIX. No README claim is false, and every fold's guard goes red when its fold is removed.

## Plants run (all restored, copy checked against `<export>`)

1. N-1: `_last_of(name, owners.get(name))` → leave-tick test **red**; the shipped-path probe **red**.
2. DA-1, `Chains` ignores `owners` (`dict.fromkeys`) → restored-rejoin test **red**.
3. DA-1, recorder passes no `owners` → **red**.
4. DA-1, replay passes `owners={}` → **red** (`bound lanes differ`).
5. DA-N2, drop `- before` → refused-join test **red**.
6. W-N1, back to `chr(0x10000 + i)` → cap test **red** (read-back refuses).
7. W-N2, drop the `_at` wrap → header test **red**.
8. DA-N1: `Chains(())` → `TypeError` (a direct call, not a test plant).

## Not verified

- The v3 golden's own tests (not recorded yet; deselected).
- The full gate (`scripts/prepush.sh`), mypy and ruff: not run in this re-check.
- The CI Linux image's bit-for-bit agreement: only this Mac was run.
- Whether `core_temperature`'s site set can actually reach 256 points (the gap's "512" is stated as an upper bound).
