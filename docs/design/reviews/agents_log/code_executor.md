# Code round, Executor lens: agent line part 4 (`phase1/agents-log`), CODE_DIFF.patch

Reader: Executor. Tree: the branch's exported working tree. All runs used the copy's own `src/` and
`tests/` (`PYTHONPATH=$PWD/src:$PWD`, `PYTHONDONTWRITEBYTECODE=1`). Every mutation was restored after its run.

## What I checked

- **Baseline.** `tests/test_agents_log.py`, `tests/test_intent_log.py`, `tests/test_replay.py`, `tests/test_sem_lanes.py`
  and `tests/test_formats.py`: 4554 passed, 1 xfailed (the O268 gate) and 2 failed. Both failures are the missing
  `tests/fixtures/replay/v3/alley.log` (FileNotFoundError), as the brief says. With `tests/test_bodies.py` added and
  branch coverage over `simcore`, the changed modules are at 86–99%. The uncovered diff lines are listed under S8.
- **Paths read end to end.** `Simulation.step` → `batch.apply_batch` → `Standing.digests` → `NpcLanes.digests`;
  `Simulation.restore(tables=)`; `Recorder.step` (`_stamped`, `_lanes_after`, `Chains.saw` and `advance`);
  `read_log` (`Header.read`, `FORMS`, `to_v2`/`from_v2`, `TickRule.check` and `close`, `Chains.placed`); `replay`
  (`_Lanes.__init__`, `joined`, `compare`, `check_bound`); `LogRecord`/`check_pid`; `Join`, `_lanes` and
  `read_line`; stage 2's `join` and `_check_bindings`.
- **Mutations run against the tests** (the two missing-golden tests deselected so `-x` reaches the rest). These went
  red, so their tests can fail:
  - M1: skip the join key comparison in `_Lanes.joined`.
  - M2 and M3: delete each `check_bound` refusal.
  - M4: drop the joins' lanes from the reserve.
  - M5: delete `_check_standing`.
  - M6: delete `if not t.binds`.
  - M7: delete `check_pid`'s version check.
  - M8: digest receipts unsorted.
  - M13: delete `from_v2`'s `hash_seed` WireName check.
  - M17: drop `changed` from `check_bound`.
  - M18: delete `TickRule.close`'s `saw`.
  - M19: delete `Recorder.step`'s `saw`.
- **Mutations that survived** (every test still passed): M9, M10, M12, M14, M15, M16 and M20. They are under S8 and N1.
- **Probes on the shipped path.** Rejoin under the same `body_key`; a restore with two bodies; a publish that raises
  on a join tick; a non-ASCII `body_key`; a table naming an unknown row; a phantom per-NPC lane in `lane_chains`;
  a null `run_seed` in a v3 header; a v2 header with a non-null `hash_seed`; tables passed to a restore with no
  producer; and the largest-table gate run outside its xfail. The xfail fails where its reason says: over_budget at
  14,655,470 bytes. Its precondition `read_binding_table` accepts the table, so the gate does reach its bar.

## Findings

### B1 BLOCKER: `log_header.py::_check_standing` refuses the writer's own header when one body key is a prefix of another

The check rebuilds the expected order as each body's two lanes, with the bodies taken in sorted *body-key* order.
The writer lists standing lanes by sorted *lane name* (`Standing.standing_keys` sorts the names), and so do
`Chains`, `TickReport.lanes` and `npc_lanes.md` §2 ("Lanes sort by their names' bytes"). The two orders differ
whenever a key is followed by a character below `:` (0x3A): a digit, `-`, `.`, a space, and so on. Take the keys
`runner` and `runner2`. By name, `runner2:bound` < `runner:bound`. By body, `runner` < `runner2`.

Scenario (run): join `runner` (actor 1) at tick 1 and `runner2` (actor 2) at tick 2, take a checkpoint, call
`Simulation.restore(cp, documents=...)`, then build `Recorder(restored, segment=1, ...)`. The recorder raises
`Refused bad_shape sem.standing: standing lanes are null or each standing body's two, in name order`. No restored
segment can be logged while bodies such as `guard` and `guard2`, or `npc-1` and `npc`, stand together. The tests use
only `runner_a` and `runner_b`, where `_` (0x5F) sorts after `:`, so they can't see it.

Fix (*verified*): compare against `tuple(sorted(n for b in bodies for n in lane_names(b)))`. The probe's header is
then accepted, and `tests/test_agents_log.py` passes (75 passed, 1 xfailed). Add a two-body restore test with
prefix-related keys.

### B2 BLOCKER: `recorder.py::Recorder._stamped` and `npc_lanes.py::bound_rows` raise KeyError on a table that names an unknown row, so W1's logged `bindings_invalid` is never reached

`read_binding_table` accepts any identity key as a row. `validate_bindings` (stage 2) is what refuses "names no row
…", with `bindings_invalid`. But the recorder stamps the join's lanes *before* stage 2: `lane_keys` → `_bound_key` →
`bound_rows` → `schema.row(name)`, which is `_BY_NAME[name]`, and that raises `KeyError`. Replay's `joined` uses the
same call, but only after a success.

Scenario (run): a `Join` whose table is `{"sensor": "core", "row": "no_such_row", "sites": [{"id": "body"}],
"receptor": "thermo_core"}`, passed to `Recorder.step`, raises `KeyError: 'no_such_row'`, with a producer or without
one. Nothing is logged, no `actor_id` is consumed and no `agent_failed(build)` follows. Given the same join, a bare
`Simulation.step` returns the correct `bindings_invalid` outcome. So item 7 ("every rejection path tested") fails on
the shipped path, and untrusted input escapes as a bare `KeyError`. The W1 test covers two of the reasons
`validate_bindings` refuses (no producer, and a site outside the archetype's set), but not this one.

Fix (*verified* in its crude form): let the key tolerate a row v1 doesn't have. For example, `bound_rows` can skip
names outside `_BY_NAME`; `bindings_digest` already covers the table. With that change the join is logged, refused
`bindings_invalid`, and replays exactly, with and without a producer. The author should choose the key's form; one
option is to keep the unknown name with a null `derivation_version`. Add one parametrize case per `validate_bindings`
reason: unknown row, wrong receptor, and a single-site class over two sites.

### S1 SHOULD-FIX: `lane_chains.py::Chains.advance` doesn't restart a rejoined lane's chain, contrary to `npc_lanes.md` §5 and `sim_core.md` §14

`advance` takes `self._chains.get(name, _START)`. At a leave's tick the retired lane is still in the digests, so its
chain survives into `_chains`. When a new actor joins under the same `body_key` on the next published tick, its lane
continues the old life's chain instead of starting from 32 zero bytes.

Probe: actor 1 `runner_a` joins at tick 1 and leaves at tick 3; actor 2 `runner_a` joins at tick 4. Tick 4's
`runner_a:bound` chain is `b1cfcbd4…`, where a fresh chain over the same digest is `17076fe8…`. The writer and replay
share `Chains`, so the replay still comes out exact. But the stated contract ("its chain restarts at its entry …
replay pairs the two by `actor_id`, never by name alone") is implemented nowhere: lanes are keyed by name throughout
`Chains` and `_Lanes`. A second reader written to the contract would disagree with every log that has a rejoin. No
test has a rejoin.

Fix (*unverified*): key the chains by `(name, actor_id)`, or drop a retired lane from `_chains` at its retirement
tick. Add a rejoin test that asserts the entry chain is `sha256(0³² ‖ digest)`.

### S2 SHOULD-FIX: a join on an unpublished tick escapes the key comparison and the bound set, and the next tick's byte reserve undercounts it

`step_tick` raises `TickRaised("unpublished")` when the tick committed but its publication raised. Replay then has
`report is None` and skips `lanes.joined`. Probe: publication raises at tick 1, the tick of a bound join, and the
replaying world's `BOUND_FRAME_VERSION` is patched to 99. The replay returns `Replay(..., unchecked=(1,), lanes=())`
and is not refused, although §5 says a key that differs at the join refuses. The join's lanes never enter `bound`
either, so a later difference in them is only inexact.

The recorder has the matching hole. `_lanes_after` uses `self._chains.names`, which didn't advance on the
unpublished tick. Tick 2's reserve was therefore `tick_line_bytes(()) = 192` bytes while its line was 437 bytes, so
the log can pass `MAX_LOG_BYTES` by 245 bytes per such lane pair. An unpublished tick doesn't close the log.

Fixes: (a) *verified*: build the reserve from the simulation's standing set,
`{*self._chains.rows, *(n for n, _ in self._sim.lanes.standing_npcs), *opened}`. The probe then reserves both
lanes, and `tests/test_agents_log.py` and `tests/test_intent_log.py` pass (246 passed). (b) *unverified*: in replay,
compare join keys from the world's standing set after any tick that committed, not from the report's outcomes.

### S3 SHOULD-FIX: `replay.py::_Lanes.check_bound` treats a per-NPC lane on the log's side only as unbound (inexact, not refused)

The `bound` set holds only the lanes opened by a compared join, plus standing ones. `Chains.placed` accepts any
per-NPC name in `lane_chains`. Probe: append `ghost:bound` to tick 1's `lane_chains` and recompute `lanes`. Replay
returns `lane_difference=1, lanes=('ghost:bound',)`, exact False, and does **not** refuse. That happens both with a
real bound body present and in a rows-only log. `npc_lanes.md` §5 says both per-NPC lanes are bound, any difference
is refused, and a lane on one side only is refused.

Fix (*verified*): count a name as bound when `n in self.bound or per_npc(n)`. Both probes are then refused
(`bound lanes differ: ghost:bound`), and `tests/test_agents_log.py`, `tests/test_sem_lanes.py` and
`tests/test_replay.py` pass (159 passed, goldens deselected).

### S4 SHOULD-FIX: `lines.py::Join.__post_init__` (stage 1) doesn't hold `body_key` to a `WireName`, as `npc_lanes.md` §2 says it must

`body_key` is checked with `identity_key`, which admits non-ASCII; the `WireName` rule applies only when `lanes` is
set. Probe: `join(1, key="café")` constructs. `Simulation.step([it])` then raises `Refused bad_identity_key` from
`Standing.digests` *inside the window*, which rolls back the whole tick, every other record included.
`Recorder.step` refuses the whole batch from `_stamped`. Neither is the stage-1 refusal of that one line that §2
promises. Fix (*unverified*): apply `WireName` to `body_key` in `Join.__post_init__`. Say what happens to a v2 log
whose join used a non-ASCII key: it was legal there, and now it can't open lanes.

### S5 SHOULD-FIX: `log_header.py::HEADER` accepts `run_seed: null` in a header written at v3

`run_seed` is `nullable=True` so that a migrated header can hold null. But a v3 line carrying null reads whole:
probe, `read_log` of a recorded log with `run_seed` set to null succeeds. O272 says v3 records the run seed, a whole
number below 2⁵³. The writer never writes null, so this is a second form of the header, and a log from which no
agent's stream can be rerun. `unidata_version` null in v3 is accepted the same way. Fix (*unverified*): in
`Header.read`, refuse null for these when `written >= 3`.

### S6 SHOULD-FIX: `simulation.py::Simulation.restore` takes `tables` with no producer, and the first step then fails inside the window

Probe: `Simulation.restore(cp, documents=..., tables={1: TABLE})` with no producer is accepted. Its first `step([])`
raises `ValueError: actor 1 has a binding table and the world no producer`, and the tick rolls back, as does every
step after it. The tables aren't checked against the archetype (`validate_bindings`) either. Part 11 owns restores,
but this part added the parameter. Fix (*unverified*): refuse at restore, as a join's stage 2 would.

### S7 SHOULD-FIX: `log_header.py::_check_standing` and the reader's `Chains.placed` accept lane names a join never opened

This is the reader half of S3. It's noted separately because the reader is the trust boundary: `placed` admits any
`per_npc` name, and replay is what has to catch it. With S3 fixed, replay does. No change needed beyond S3; listed
so the Trust boundary lens can confirm.

### S8 SHOULD-FIX: new branches and mechanisms that no test can fail on (mutation survivors and uncovered lines)

Each of these passed every test in the five modules after the mutation:

- **M9** `standing.py::Standing.commit`: keep a left body's lanes (drop `if a not in left`). The lanes then stand
  forever after a leave, and no test sees it. Add: after a leave, `report.lanes` drops the body's lanes from the
  next tick.
- **M10** `npc_lanes.py::NpcLanes.digests`: `table = body.table` for an absent body. No test has a *bound* body
  leave. Probe: with the mutation, the leave tick raises `ValueError: one value per binding: 0 for 1`. Add a bound
  body's leave tick to a test.
- **M15** `replay.py::_Lanes._kept`: drop the `_unlaned` exclusion. Lines 118–119, the `_unlaned` update, never run,
  so no test replays a migrated v2 log through a successful join (§2's "a join from before v3 opens none"). The v2
  `alley.log` reads and replays here, to tick 3 on this Mac, but no test replays it.
- **M16** `replay.py::_Lanes.joined`: drop "a row lane a logged NPC's table binds is bound". No test has it.
- **M20** `simulation.py::Simulation.restore`: delete the "tables for actors with no body" raise. Untested.
- **M12** `intent_log_v2.py::to_v2`: ignore the line's `hash_seed` (`seed = None`). Every v2 fixture has
  `hash_seed: null`, and no test reads a v2 header with a non-null seed. Probe: the original reads one with `"7"`;
  the mutant would refuse it. Real v2 logs were written with `capture()`'s `PYTHONHASHSEED`, so any host with it
  set wrote non-null.
- **Uncovered trust-boundary paths** in `lines.py`: line 126 (`_lanes`: names not the body's two in order, which
  the recorder's content_mismatch test never reaches), line 231 (`_join_fields`: `lanes` not a list) and line 92
  (`bindings` of the wrong type). Also `recorder.py` line 143 (a join that arrives already stamped with matching
  lanes).

### N1 NIT: `intent_log.py::TickRule.check`'s join-lanes form check is unreachable (M14 survives; lines 193–195 uncovered)

The reader's `read_line` already requires or forbids `lanes` by version through `known_keys`, and the recorder
stamps every join before `check`. Either test it through a direct `TickRule` or remove it.

### N2 NIT: `npc_lanes.py::NpcLanes.keys` has no caller (lines 203–204 uncovered)

Delete it, or give it its caller ("a fix ships with a caller").

### N3 NIT: `intents.py::check_pid`'s 128-byte bound is unreachable, and its test case doesn't test it

A pid's parts bound it below 128 bytes: 64 + 1 + 32 + 1 + 16 = 114. The "past 128 bytes" case,
`'1' * 100` as the seq, is refused by the seq's 2⁵³ bound instead. Either drop the case's comment or build a case
that fails only on length (none exists while the parts are bounded).

### N4 NIT: `tests/test_replay.py::test_a_reader_refuses_a_sem_format_version_it_does_not_know_by_name`'s docstring names the wrong plant

The docstring says the plant is "`BOUND_FRAME_VERSION` bumped in `stimuli/wire.py`". The test patches
`log_header.SEM_VERSIONS`, which is captured at import time, so bumping wire's constant at runtime wouldn't reach
it. The patch does stand in for "a reader built after the bump", but the commit's plant claim should say what was
actually patched.

## Counts

BLOCKER 2 (B1, B2), SHOULD-FIX 8 (S1–S8), NIT 4 (N1–N4).
