# Code round: Wire integrity (agent line part 4, `phase1/agents-log`)

Reader: Wire integrity, independent. Tree: the `rx_wire` export (CODE_DIFF.patch against the design-docs commit).
Probes live in `tests/test_zz_wire_probe.py` in that export (not in the branch). Ran: `tests/test_formats.py`,
`tests/test_intent_log.py`, `tests/test_agents_log.py`, `tests/test_sem_lanes.py` (4516 passed, 1 xfailed, the known
O268 gate), `lint-imports` (18 kept, 0 broken) and `lint_gates.check_gates` over src, scripts and tests (no problems).

## Contract table

| Contract | Owner | Producers before → after | Consumers before → after | What each consumer gets, before → after |
|---|---|---|---|---|
| Log header v3: `run_seed`, `producer`, `sem.standing`, SEM versions filled | `boundaries.md` §6.3; versions `sim_core.md` §14 | `recorder.header_of` (now requires `run_seed`), `log_header.sem_of`/`world_of` | `Header.read`, `read_log`, `replay._check_world`, `replay._Lanes`, tests | v2 doc → v3 doc with `run_seed`, `producer` (world part, refused on mismatch), `standing`, and the three SEM versions (refused unless equal to this engine's) |
| `environment.unidata_version` replaces `hash_seed` | `boundaries.md` §6.3 | `host/environment.capture` | `Header.read` (ENVIRONMENT), `replay._differ` (reported) | `hash_seed` (host env var) → `unidata_version`; no remaining reader of `hash_seed` except `intent_log_v2` (migration). The agent channel's `PYTHONHASHSEED` derives from a caller's `run_seed`, unchanged; nothing ties it to the header's `run_seed` yet (step 7) |
| v2→v3 migration and per-version line forms | `sim_core.md` §14 | `intent_log_v2.from_v2`/`to_v2`, `FORMS`, `Header.written`, `Header.forms` | `read_log`, `TickRule`, `read_record`/`read_line` (`join_lanes`) | v2 logs read at record v1, joins without `lanes`; but the tick-line chain rule is v3's for every version (finding S-2) |
| Record v2 `invocation` pid | `boundaries.md` §6.2 (grammar `agent_channel.md` §9) | `LogRecord`, `check_pid` | `read_record`, `record_document`, `batch.apply_batch` → `logged_receipt` → bound digest | null only → pid or null, v2 records only |
| `join.lanes` | `npc_lanes.md` §2 (also stated in `boundaries.md` §6.2) | `Recorder._stamped` via `Simulation.lanes.joining` | `read_line`/`_join_fields`, `TickRule.check`, `replay._Lanes.joined` | new member; v3 only, exactly the body's two names, digest keys |
| `join.bindings` | `sem_stimuli.md` §3.2 | callers of `Join` | `stage2.join` (`_check_bindings`), `npc_lanes.lane_keys`, `Join.document` | always null → `BindingTable` or null; key computation reads `row()` before stage 2 validates (finding B-1) |
| Tick line `lanes`/`lane_chains` with per-NPC names | `sim_core.md` §14; names `npc_lanes.md` §2 | `Chains.advance` (writer and replay) | `_TICK` (`LaneName`), `Chains.placed`, `replay._Lanes.compare` | header rows only → rows plus each standing body's two lanes; chains due after a join or leave line |
| `TickReport.lanes` | `npc_lanes.md` §3 | `Standing.digests` | `Recorder`, `replay` | row digests → row plus per-NPC digests, sorted by name |
| `Simulation.lanes` | (code) | `Simulation` | `sem_of`, `Recorder._stamped`, `replay._Lanes.joined`, tests | `tuple[LaneKey]` → `LaneKeys` view (`.rows`, `.joining`, `.standing_npcs`); every caller updated (searched `\.lanes` across src, scripts, tests) |
| `Simulation.__init__/from_scene/from_documents(producer=)`, `restore(producer=, tables=)` | `npc_lanes.md` §4 | — | tests only (no src or scripts caller; searched `.restore(`, `from_documents(`) | new keywords, defaulted |
| `BodyState.start(..., binds=)` | (code) | — | `Simulation._window`, `tests/test_bodies.py` (5 sites updated) | new required keyword |
| `bindings_invalid` at stage 2 | `sem_stimuli.md` §3.2 | `stage2._check_bindings` | applier outcome, `receipts._JOIN_ONLY` | no producer, or `validate_bindings` failure → `bindings_invalid` |
| Gate rows | `scripts/gate_rows_agents.py` | — | `lint_gates` | rows for `check_pid`, `lane_names`, `from_v2`/`to_v2`, `Join.stamped`, `Forms`, `Header.standing`, `Chains.*` (lint clean) |
| Import contracts | `pyproject.toml` | — | `lint-imports` | new modules added to three forbidden lists; `lane_names` deliberately left importable by the host (kept) |
| Golden fixtures | `tests/fixtures/formats/v3/`, `schemas.txt` | — | `test_formats` | v3 header, join, record, act, tick; replay golden `v3/alley.log` absent (known) |

Searches with no other consumer: `hash_seed` (only migration, gate row name of `agent_channel.hash_seed`, tests),
`header_of(`/`Recorder(` (src: none outside `recorder.py`; tests via `tests/_log.recorder`), the client's GDScript
(`client/`) reads no log member.

## Findings

### B-1 BLOCKER: a join whose table names an unknown row crashes the writer with `KeyError`, never reaching `bindings_invalid`

`src/simcore/core/stimuli/npc_lanes.py::bound_rows` (via `_bound_key`, `lane_keys`, `Standing.npc_keys`,
`LaneKeys.joining`, `src/simcore/host/recorder.py::Recorder._stamped`). `Binding.row` is any identity key, so
`read_binding_table` accepts `"row": "no_such_row"`. The recorder stamps the join's lanes before stage 2 runs, and
`bound_rows` calls `schema.row(name)`, which raises `KeyError`. `sem_stimuli.md` §3.2 lists "the row exists" as the
first check, and says an invalid table is logged, refused `bindings_invalid` at stage 2 with its id consumed, and
followed by `agent_failed(build)`. Instead `Recorder.step` raises an uncaught `KeyError`: nothing is logged and the id
isn't consumed. This happens with and without a producer.

Scenario (verified): `tests/test_zz_wire_probe.py::test_unknown_row_takes_bindings_invalid[None|stub]` runs one tick
with `_bound_join(table)`, where the table's one binding names row `no_such_row`. Result: `KeyError: 'no_such_row'` at
`schema.py:137`. The W1 test (`test_a_join_with_a_table_its_world_cannot_hold_is_refused_bindings_invalid...`) plants
only a bad site with a valid row, so it can't catch this.

Fix (unverified): the key of a join that stage 2 will refuse is never compared (replay only checks applied joins), so
`_bound_key` has to give some value without calling `row()` on an unknown name. One option: key unknown rows by name
alone. Another: have the writer run `validate_bindings`'s row check first. Either is a contract choice for
`npc_lanes.md` §2, and it needs a plant for every `validate_bindings` reason.

### B-2 BLOCKER: the header refuses the writer's own `sem.standing` when one standing body key is a prefix of another

`src/simcore/host/log_header.py::_check_standing`. The writer (`Standing.standing_keys`) sorts lanes by **name**, as
§2 says. The reader rebuilds its expected list as `sorted(body keys)`, each expanded to `(bound, events)`. When one key
is a prefix of another and the next character sorts below `:` (digits, `-`, `.`, `/`), the two orders differ:
`npc10:bound` < `npc1:bound` because `0` < `:`, but `npc1` < `npc10`.

Scenario (verified): `test_two_standing_bodies_npc1_npc10` joins `npc1` (tick 1) and `npc10` (tick 12), checkpoints,
restores, and opens a segment-1 recorder. `Refused: a new log's header: standing lanes are null or each standing
body's two, in name order`. So no restored segment can be logged while bodies like `npc1`/`npc10` or
`runner`/`runner-2` stand. Pure check:
`_check_standing(sorted(['npc1:bound','npc1:events','npc10:bound','npc10:events']))` refuses.

Fix (unverified): compare `names` with `tuple(sorted(n for b in bodies for n in lane_names(b)))`, and add the
prefix-key case to `test_the_header_refuses_standing_lanes_in_another_form`'s positive side.

### S-1 SHOULD-FIX: a rejoin on the next published tick keeps the old lane's chain instead of restarting it

`src/simcore/host/lane_chains.py::Chains.advance` (`self._chains.get(name, _START)`). `npc_lanes.md` §5 says a
`body_key` is free after its leave, a rejoin opens a new lane of the same name whose "chain restarts at its entry
(`sim_core.md` §14)", and replay "pairs the two by `actor_id`, never by name alone". `Chains` is keyed by name only.
A leaver's lane stands through its leave tick, so on the next published tick the name is still in `_chains`, and a
rejoin there continues the old chain. Writer and replay share the rule, so replay doesn't catch it, but the log's bytes
disagree with the format's owner. The v3 golden would then fix the wrong bytes, and correcting them later means a
format bump.

Scenario (verified): `test_rejoin_restarts_chain`: `runner_a` joins (actor 1) at tick 1, leaves at 3, and rejoins as
actor 2 at 4. Tick 4's `lane_chains` `runner_a:bound` is `b1cfcb…`, not `SHA-256(0³² ‖ digest)` = `17076f…`.

Fix (unverified): `advance` (or `saw`) needs the tick's retired lanes, so `Chains` drops a lane at its leave tick's
advance. The cleanest way is for the report to name lanes by `(name, actor_id)`.

### S-2 SHOULD-FIX: v2 logs are held to v3's chain rule; a valid v2 log with row lanes and a join is refused

`src/simcore/host/intent_log.py::TickRule.close` → `Chains.saw` → `_due`. The v2 writer put `lane_chains` only on a
segment's first published line and every 100 ticks. The reader now also requires them on the first published line
after any `join`/`leave` line, for every log version. §14 says "an older log's lines are held to their own version's
one form".

Scenario (verified): `test_a_v2_log_with_row_lanes_and_a_join_reads` writes a v2-form log (v2 header with
`hash_seed`, the join without `lanes`, row-only chains on tick 1 only, as the old `Chains` wrote) with a `ProbeRow` and
a join at tick 3. `read_log` refuses line 5: `lane_chains ride a segment's first published line, the first after a
join or leave…`. The same log without the join reads (`test_control_v2`). Shipped v2 logs have no rows: the v2 replay
golden reads, as I checked. So the exposure is test or row-bearing v2 logs, but the per-version form contract is
broken.

Fix (unverified): gate `saw` on `header.forms.joins_carry_lanes` in `TickRule` (the writer is always v3), and add a v2
fixture with rows and a join.

### S-3 SHOULD-FIX: `Simulation.step` accepts a join whose `body_key` isn't a `WireName`, then raises inside the window

`src/simcore/core/stimuli/standing.py::Standing.digests` → `lane_names` (also `Join.__post_init__`, which checks only
`identity_key`). `npc_lanes.md` §2 says such a join "is refused `bad_identity_key` at stage 1". Only the recorder's
`_stamped` does that. Stage 2 accepts the join (identity keys allow non-ASCII printable text), and step 4 then raises
`Refused` mid-window, rolling the tick back. The spec also says joins read from a log before v3 "open no lanes", but
the `Simulation` opens lanes for every applied join; replay just ignores them (`_unlaned`). Together: a v2 log, whose
join `body_key` could legally be `café`, now replays as a rolled-back tick where it published.

Scenario (verified): `test_non_ascii_body_key_join_in_step` calls `sim.step([join(1, tick=1, key="café")])` and gets
`Refused: a joined body's key must be printable ASCII` from `lane_names`.

Fix (unverified): refuse at `Join` construction or stage 2 (`bad_identity_key`, before the id rule? state which), and
state in `npc_lanes.md` §2 how a pre-v3 join's body is handled in the `Simulation`.

### S-4 SHOULD-FIX: the writer can write a tick line its reader refuses once 513+ lanes stand

`src/simcore/host/recorder.py::Recorder.step` / `_lanes_after`. `_TICK`'s `lane_chains` is
`ListOf(..., MAX_LANES=1024)`. The writer's reserve counts bytes (`tick_line_bytes`), but nothing caps the lane
count, and no body cap exists (searched `MAX_BODIES`, "at most … bodies"). At 512 joined bodies with one row, or 513
with none, a due line holds 1025 or more chains.

Scenario (verified at the reader): `_TICK.read` on a tick line with 513 bodies' chains → `Refused: lane_chains holds
at most 1024 items`. `tick_line_bytes` for it is 100,064, well inside the byte reserve, so the recorder writes it.
Plan item 5 asked that the tick line's budget be set from measurement.

Fix (unverified): refuse the join (or the tick) at the writer when standing lanes would pass `MAX_LANES`, or derive
`MAX_LANES` for tick lines from a stated body cap. Record which in §14.

### S-5 SHOULD-FIX: the SEM version check's "reported, never refused" path is dead; a version bump orphans every v3 log

`src/simcore/host/log_header.py::SEM_VERSIONS` / `_check_sem_versions`. The comment says "a known value that differs
from the replaying world's is reported, never refused (BF1)". But each slot knows exactly one value, the engine's own,
so any other value is refused `bad_version` at `Header.read`. When the stimulus-laws step bumps
`BOUND_FRAME_VERSION` or `STIMULUS_SCHEMA_VERSION`, every v3 log already written becomes unreadable, the v3 golden
included, unless the log format bumps too. The "reported" path in `replay._Lanes.sem` never fires for these slots.

Scenario: monkeypatch `log_header.SEM_VERSIONS["bound_frame_version"]` to 2 and read any committed v3 header fixture
→ `bad_version` (unverified by run; follows from the code). Fix (unverified): keep a set of known versions per slot,
refuse only unknown ones, and say so in §6.3.

### S-6 SHOULD-FIX: v3's new forms aren't pinned by committed golden fixtures

`tests/fixtures/formats/v3/`. The header fixture has `producer: null` and `standing: null`. The join has
`bindings: null` and placeholder keys. The records have `invocation: null`. The tick line names only a row lane. The
non-null forms this branch introduces (a producer, standing lanes, a join with a table and real keys, a non-null pid,
a tick line with per-NPC chains) are checked only by round trips in `test_agents_log.py`, never byte for byte. A
change to their encoding (key order inside `lanes`, the pid's form) would pass. AGENTS.md: "a round trip plus
committed golden fixtures". Fix: add those fixture variants to the v3 directory and to `test_formats`' list.

### N-1 NIT: two constants for one contract

`src/simcore/core/intents.py::MAX_PID_BYTES` duplicates `stimuli/wire.py::MAX_PID_BYTES`. `log_header.RUN_SEED_MAX`
(2⁵³−1, inclusive) restates `checks.RUN_SEED_LIMIT` (2⁵³, exclusive). Import one from the other.

### N-2 NIT: the bound key's `rows` entry restates `LaneKey.document()`

`npc_lanes.py::_bound_key` builds `{name, derivation_version, producers}` inline. `npc_lanes.md` §2 defines it as "its
row-lane key document". Build it through one function (a `LaneKey(...).document()` over the `StimulusRow`), so an edit
to the row-lane key can't miss it.

### N-3 NIT: contract restatements in the design text

The join's `lanes` member is stated in both `boundaries.md` §6.2 ("`lanes`, its per-NPC lanes as `{name, key}`") and
`npc_lanes.md` §2 ("A `join` carries `lanes`, `{name, key}` per lane in name order"), and `npc_lanes.md` says the join
line is §6.2's. The standing set's span ("from its `join`'s tick through its `leave`'s") is stated in both
`sim_core.md` §14 and `npc_lanes.md` §2, and `npc_lanes.md` names §14 its owner. Keep one, link the other (B36).

### N-4 NIT: rows a standing body binds are not bound in a restored segment's replay

`replay._Lanes.__init__` binds only the standing per-NPC names. A row lane bound by a standing body's table (not in
the header) stays unbound, so its difference only makes the replay inexact. This waits on part 11's tables-across-
restore, and should be named there.

## Counts

BLOCKER 2, SHOULD-FIX 6, NIT 4.
