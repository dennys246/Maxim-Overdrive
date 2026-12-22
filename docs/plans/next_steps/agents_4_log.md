# Agent line, part 4: the intent log's SEM side (`phase1/agents-log`)

Part 4 of the agent line's cut (O228; the cut's one owner is `docs/design/reviews/agents_audit/audit.md` §3). It gives
the intent log the bound lane and per-NPC lanes the SEM 5a half handed on (O191, O195), and the binding table's refusal
(O184 W1). **Start when** part 1 and 5b PR (2) have merged (5b PR (2) moves the header to `log_header.py`, takes log v2
and brings `join`); if either hasn't, stop and tell the owner. Step 7 may run beside you: it also changes the log (A13's
typed tick fields and `Header(doc)`, the header's `protocol` key), in the same `log_header.py` and `lines.py`. Whichever
of you merges second takes the log version from `main`, rebuilds its header and tick-line items on the other's types,
and re-records the replay golden; step 7's brief does not yet say so (audit §5). Follow [`rules.md`](rules.md).

**Your one job:** replay refuses a log whose bound lanes don't match, every way they can fail to, and the header and
tick lines carry what an NPC's lanes need.

## Scope

The items are `checklists.md`'s "The agent line's PR", "From the SEM 5a half (O191)", unless named:
1. **The bound lane's key**, as `sem_stimuli.md` §5 defines it (its one owner; every field it names), logged with the
   bindings on `join`; each plant in item 2 varies one of its fields.
2. **Replay refuses** a bound lane whose key changed, that is missing on one side, or whose chains differ under an
   equal key (`sem_stimuli.md` §5; BIO-1), each with its plant; a difference no `lane_chains` line names, refused when
   any lane in the log is bound (O191; plant: a bound lane diverging in a log's last 99 ticks); an unchecked tick,
   likewise (O195 item 1; plant: delta D2-BF-1). `host/replay.py` already reports what these read
   (`lanes_unchecked_from`).
3. **Per-NPC lanes** listed after the header, and the format bump they need (DE N2), with its migration, carrying the
   segment number and `session_id` fields part 0 settled at `sim_core.md` §14 (their behaviour is part 11's), so part 11
   needs no second bump.
4. **The header's SEM slots** filled from part 1's versions (`stimulus_schema_version`, `bound_frame_version`,
   `receipt_version`, `binding_vocabulary`, `rows`, `id_maps`, `lanes`), each null's meaning tested until filled.
5. **The tick line's bytes** with per-NPC lanes, measured against the writer's reserve before the budget is set.
6. **Replay refuses an unknown format version by name,** planted by bumping `BoundFrame`'s version (W11, D-BIO-4).
7. **O184 W1:** a `join` with an invalid binding table is refused as a logged `agent_failed(build)`, consuming its
   `actor_id` (`sem_stimuli.md` §3.2), in the line form part 0 ruled, its stage-2 code `bindings_invalid` registered in `refusals.py`, every rejection
   path tested.

**Not yours:** segments and `session_id` across restores (part 11); W8/D6, rows across a restore (part 11); the host
loop that writes these lines live (step 7, part 8).

## Files you may touch

`src/simcore/core/stimuli/lanes.py`, `src/simcore/core/lines.py`, `src/simcore/host/log_header.py`,
`src/simcore/host/intent_log.py`, `src/simcore/host/replay.py`, `src/simcore/host/recorder.py`,
`scripts/gate_rows_agents.py`, `tests/`, `tests/fixtures/` (log goldens, migrations, the replay re-record on CI's Linux
image, O152 (4)), `docs/design/sem_stimuli.md` §5 and `docs/design/sim_core.md` §14 (in place),
`docs/plans/checklists.md` (as state), `docs/roadmap.md` (the Agents row) and `docs/design/reviews/agents_log/`.

## Review

Executor, Architecture, Wire integrity, Determinism and replay, and Bio-faithful integration. One round, one delta,
then stop ([`rules.md`](rules.md)).

## Ids

Ask the coordinating session before minting any id, then mint it as `records_layout.md` §5 says (O200).

## Exit test

```bash
set -e
.venv/bin/pytest -q tests/test_replay.py tests/test_intent_log.py tests/test_formats.py
ls tests/ | grep -q 'agents_log'   # the key, the refusals and their plants, the lanes, W1
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Each refusal in item 2 and 6 is proved red by its named plant in the commit. Then `prepush: PASS <sha>` and every CI
job read as `rules.md` says (six jobs since O169).
