# Step 7: the host loop and protocol v1 (`phase1/protocol-2`)

Step 7's first half merged before 5a's clock (#57; guest text's rulings #65, #66). The rest is `checklists.md`'s "Step
7", "Remaining", plus the items carried into it since: 6c's (the read budget, torn lines, `-0.0`, live tick fields,
typed identity, the `_blas` bound), content identity's wire half, 6a's W4, and O155's host as its own process. **Start
when step 5b's code, 6.0b, the content store, the imagination budget step and the reviewer status pass on
`boundaries.md`'s world half (O202; "boundaries before step 7", owner) have merged, that pass leaving no BLOCKER the
owner hasn't ruled on** (6c has; item 5's fuel tables need 6.0b's `FuelStore`, `fire_solid.md` §5.6); if any hasn't,
stop and tell the owner. 6.1 and 6.1b may run beside you. Step 8 follows you and 6.1b. Follow [`rules.md`](rules.md).

**Your one job:** the game launches the host as its own process; the host builds its world from its documents,
steps it only through the `Recorder`, answers every intent with an `intent_result`, and streams `tick`, `regions`
and frames that the client decodes, so a session over the socket replays tick for tick.

## First: measure and cut

This is the largest step left before the exit. Before code, count the remaining items' lines and tests as
`reviews/planning_step6/audit.md` did for 5a's PR 4b, and propose a cut to the owner if it passes about 1,500 lines.
A natural cut: **7a** the host loop and log (items 1, 2, 6), **7b** the messages (items 3, 4), **7c** the fuel tables
and the shipped path (item 5). Each part gets its own brief from your audit, in this file's form, with the owner's
approval.

## What depends on the 5b design's question 4 (planning_3 question 2)

Read the answer in the tree; you start after 5b's code.
- **A per-tick binary `bodies` message in 5b's protocol bump** (with `i16`, `i32` and a Godot decoder): build `tick`
  on that protocol version and bump it again; the bodies and pilots tables are not yours.
- **5b waited for `tick`:** `tick` carries the bodies and pilots tables as JSON with integer columns, with TP11's
  `i32` and both decoders; TP11's typed tables are dropped, and `tile_and_client.md` §3 says so in place.
- **Either way:** TP11's tick-past-2³² refusal is as the 5b design leaves it; and your bump takes the next protocol
  version after whatever merged before you (5b's, or K1's if K1 put `pose_um` on the wire), never a number used.

## Scope

1. **The host logs its session** (`sim_core.md` §14): `Simulation.from_documents` from the documents the file gates
   read; stepped only through `simcore.host.recorder.Recorder`; a session over the socket replays tick for tick
   (`simcore.host.replay`). With 6c's carried items, each with its test: the derived read budget (B5; re-measured with a
   committed probe), the session's behaviour at the log's budget until step 9 opens segments, a torn last line, `-0.0`
   once client positions reach a record, live `observed_tick` and `issued_tick` on the host recorder's paths (6c's BF3,
   the player's half; the agent port's half is the agent line's), identity as a typed value and `_laws` from `Physics`
   (A9), typed tick fields and `Header(doc)` (A13), and `environment._blas` held to the 64-character bound. A13 and the
   agent line's part 4 (`agents_4_log.md`, items 3 to 5: per-NPC lanes, the header's SEM slots, the tick line's bytes)
   reshape the same header and tick lines: whichever of you merges second takes the log version from `main`, rebuilds
   its header and tick-line items on the other's types, and re-records the replay golden.
2. **The host as its own process** (O155): tokens, the 0600 token file `NetClient.token_from_environment` reads,
   `start`, the hello deadline, session and guest caps read from `data/server/` through a file gate in
   `adapters/loaders.py`: a versioned `Format`, a gate row, a refusal test and golden fixtures under
   `tests/fixtures/formats/`; `dispatch` through a bounded
   per-session queue to the simulation lane, never touching the world on the network loop (C3).
3. **Messages:** `intent_result`, `time_decision` (with `time.scale` as an integer rational, A6), `seq`,
   `observed_tick`, events' `cause`; `tick` as JSON with integer columns (DC-S9), events accumulated with a resync
   (DC-S4); `welcome`'s maps and a `snapshot` on join (WT-S6); the `regions` message (DC-B1); `tile_and_client.md`
   §3.3's table. **Content identity's wire half:** `welcome`'s region map and each `regions` entry carry the computed
   spec id, with goldens. **The bump's breaks:** the header records `protocol` as a world key, so the replay golden is
   re-recorded on CI's Linux image (O152 (4)) with the break named (`sim_core.md` §12); every earlier version's wire
   fixtures under `client/tests/fixtures/wire/` stay committed, each refused by version in a test. **6a's W4:**
   `client/tests/fixtures/snapshots/FIELDS.md`'s region note, as the `region` channel is wired.
4. **The deferred tests and NITs** checklist "Step 7" lists with this step's triggers: stage-1 fuzz reach,
   `bad_version`'s field, the client's code shape, the million-digit float, the 64 KiB fit of `welcome` and `tick`,
   the client's close code, the refused-guest-join red gate while real-Maxim NPCs are live (TB-B2), B25's
   engine/game check.
5. **The fuel tables and fuel view** (`client_objects.md` §3; `fire_solid.md` §5.6) with u32 and f32, the join cap
   counting fuel, the view's leak test, the fuel decoder's world-extent check, the encoder's clip of
   `surface_temperature_c`, and `encoding`'s `glow` key retired; the shipped path's encoder reading published frames.
6. **Inputs, pending the owner's rulings on #135** (`docs/plans/dev_velocity.md` §4, open in #135; planning_3 question
   11): a host-only single step while paused (one tick, or ten); a `note` message whose text, shown tick, camera pose,
   tier and pick the host appends to a versioned sidecar beside the log, never read into the simulation; debug granted
   by a host launch flag, never by the client's build; one launch command that writes the token file. Build only what
   the owner rules in.
7. **Budgets** (planning_3 question 10, EC4, if ruled in): turn time per profile measured in the host loop (B5).

**Not yours:** save v0 and log segments (step 9); the client scene, `NetClient.open`'s address and the debug keys
(step 8); guests beyond the machine (Phase 9).

## Files you may touch

`src/simcore/host/`, `src/simcore/protocol/`, `src/simcore/core/` (`simulation.py`, `intents.py`, `frames.py`,
`inputs.py`), `src/simcore/adapters/loaders.py` and `scripts/lint_inputs.py` (the caps' gate), `src/maxim_overdrive/`
(the launch), `data/server/`, `tests/fixtures/formats/`, `tests/fixtures/replay/` (the re-record),
`client/addons/engine/net/`, `client/tests/`, `client/tests/fixtures/`, `scripts/wire_fixtures.py`,
`scripts/lint_gates.py`, `scripts/gate_rows.py`, `pyproject.toml` (lane contracts), `tests/`,
`docs/generated/protocol.md`, `docs/design/tile_and_client.md` §3, `client_rendering.md` §4, `boundaries.md` §5.3 and
`sim_core.md` §14 (in place), `docs/known_gaps/`, `docs/plans/checklists.md` ("Step 7", as state), `docs/roadmap.md`
(the step 7 row and this step's), and `docs/design/reviews/protocol_2/`.

## Review

Executor, Architecture, Wire integrity, Trust boundary, Concurrency and lanes, Determinism and replay, Client and
rendering, Performance. One round, one delta, then stop ([`rules.md`](rules.md)), per part if the owner cuts it.

## Ids

For each id you need, mint it as `records_layout.md` §5 says (O200).

## Exit test

```bash
set -e
grep -qn 'intent_result' docs/generated/protocol.md          # the registry carries the message
grep -rqn 'Recorder' src/maxim_overdrive/ src/simcore/host/server.py
! grep -rn '"glow"' src/simcore/protocol/encoding.py || exit 1
.venv/bin/pytest -q tests/test_wire.py tests/test_replay.py tests/test_intent_log.py
.venv/bin/pytest -q -k 'socket and replay' tests/       # a session over the socket replays tick for tick
.venv/bin/python scripts/godot_check.py
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Then `prepush: PASS <sha>` and every CI job read as `rules.md` says (six jobs since O169, the Windows shader job
included).
