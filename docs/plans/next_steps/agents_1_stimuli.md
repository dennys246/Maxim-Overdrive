# Agent line, part 1: the stimulus contract in the core (`phase1/agents-stimuli`)

Part 1 of the agent line's cut (O228; the cut's one owner is `docs/design/reviews/agents_audit/audit.md` §3). It builds
the stimulus contract's core half, to the field sets part 0 settled, and freezes `wire.py`, the rows, `Receipt` and
`BoundFrame`. Its only callers are tests until part 8 (O19, "the agent line, as tests"). **Start when** O205's status
pass (merged, #181) and its fold session (`phase1/inference-fold`; O229 holds acceptance for it) have merged with no
BLOCKER the owner hasn't ruled on, and part 0, part 2 (which creates the package `agents-reads-body-frames` polices), 5b
PR (2) and 5b PR (3) have merged; if any hasn't, stop and tell the owner. Follow [`rules.md`](rules.md).

**Your one job:** the core's stimulus wire, rows and receipts exist as versioned, closed, tested formats, with the
import surface that keeps agents to them.

## Scope

The items are `checklists.md`'s "The agent line's PR", "The SEM stimulus contract's agent half", unless named:
1. **`core/stimuli/wire.py`** (importing only `checks`, `readonly`, `refusals` and numpy, O270) and `schema.py`'s rows,
   site sets and binding validation, before any codec (Y3, S-F2); stimulus rows' units (`checklists.md`, 5b's field
   items: "but for stimulus rows, `phase1/agents`").
2. **The surfaces:** `CORE_PUBLIC_SURFACE` gains both, `MEMBRANE_SURFACE` subtracts them (N-N1); the
   `agents-reads-body-frames` contract with `allow_indirect_imports = false` and a grimp closure test over
   `AGENTS_SURFACE`, planted with a surface module importing `body.spec` and a re-export in
   `core/stimuli/__init__.py` (W9, Y4, A3-S1, N-N2, W-N5), shaped by part 0's lock-135 A3 ruling.
3. **Versions and gate rows** for the binding table, `BoundFrame` and `Receipt` (W13's rows but `welcome` and
   `step_output`, which are part 3's), each refused when unknown.
4. **One `Receipt`** in `stimuli.wire`: `pid` per NPC (W14), the kinds part 0 settled (D15, `agent_down` among them),
   decided by stage 1, every stage-2 result `accepted`; mapped from `intents`' refusal codes by layer 6 (N-S1),
   with `no_igniter`, `over_item_max` and `no_regulation` each tested (`checklists.md`, 5b's held-act items). Not its
   delivery, gates or coalescing (part 9).
5. ~~The held-thing rows' delivery~~: moved whole to 5b PR (4), with the rows' writer, storage and first reader
   (O270, as O263 R2 set). Part 1 declares neither row.
5a. **Store reads** (Architecture A2, O269): `store_reads` on the law protocol, gated by the store, closed over by
   the lanes.
6. **`BoundFrame`**: its codec, version, round trip, committed goldens and a Hypothesis round-trip property
   (ST-S5), with part 0's retention rule.
7. **`L_us ≥ 1`** refused at 0, planted (X5, C3).

**Not yours:** the channel codec (part 3); the log's bound lane (part 4); receipt delivery, gates T4, T5, T11, T12
and coalescing (part 9); anything in `host/`.

## Files you may touch

`src/simcore/core/stimuli/`, `src/simcore/core/refusals.py` (the map's inputs only), `pyproject.toml` (import
contracts), `scripts/gate_rows_agents.py` (part 2's; never grow `gate_rows.py`),
`tests/` (new test modules, `test_tooling_config.py`'s surfaces), `tests/fixtures/formats/`, `docs/generated/`,
`docs/design/sem_stimuli.md` and `docs/design/contracts.md` (errata only, in place), `docs/plans/checklists.md` (as
state), `docs/roadmap.md` (the Agents row) and `docs/design/reviews/agents_stimuli/`. Added by ruling (O269, O270):
`tests/test_warmth.py`, the quantum gap's record, `core/checks.py`, `core/agent_data.py`, `adapters/agents/streams.py`
and its test; `core/law.py`, `core/body/store.py`, `body/tissue.py`, `body/needs/run.py`, `core/stimuli/lanes.py`,
`docs/design/sim_core.md` §5 and `tests/test_laws.py`. Touched as their consequence, not ruled: `core/physics.py` (the
orchestrator narrows the store), `host/agent_channel.py` (one import moved to `checks`), the cell laws and the test
fakes the protocol's new member reaches, and the call sites of the store's `narrow`.

## Review

Executor, Architecture, Wire integrity, Trust boundary, Determinism and replay, and Bio-faithful integration. One
round, one delta, then stop ([`rules.md`](rules.md)).

## Ids

Ask the coordinating session before minting any id, then mint it as `records_layout.md` §5 says (O200).

## Exit test

```bash
set -e
test -f src/simcore/core/stimuli/wire.py && test -f src/simcore/core/stimuli/schema.py
.venv/bin/pytest -q tests/test_tooling_config.py tests/test_formats.py
ls tests/ | grep -q 'stimuli'          # the wire, rows, receipt and BoundFrame tests
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

The closure test, the store-read gates and each version refusal are proved red by a plant, named in the commit.
Then `prepush: PASS <sha>` and every CI job read as `rules.md` says (six jobs since O169).
