# Agent line, part 3: the channel codec and the scripted double (`phase1/agents-codec`)

Part 3 of the agent line's cut (O228; the cut's one owner is `docs/design/reviews/agents_audit/audit.md` §3). It builds
the channel between host and worker, freezing every codec kind part 0 settled, and the scripted double that stands in
for Maxim behind it. Its only callers are tests until part 8 (O19). **Start when** parts 1 and 2 have merged (and so
O205's pass and fold, and part 0); if either hasn't, stop and tell the owner. Follow [`rules.md`](rules.md).

**Your one job:** host and worker speak one versioned, golden-fixtured codec, every kind in it from the first fixture,
and the double behind it behaves as the contract says a Maxim agent will, no more.

## Scope

The items are `checklists.md`'s "The agent line's PR", unless named:
1. **The codec** (`npcs_and_sem.md` §6.6 `codec.kinds`, as part 0 left it): every kind, including those whose
   behaviour lands later (`purge`, snapshot save and cancel pending: part 11's; the frame per perceiver), the
   invocation pid in `step_output` and `caused_by`; its version, refused when unknown; the gate rows for `welcome`
   and `step_output` (W13's half); a round trip, committed golden fixtures and a Hypothesis round-trip property
   (ST-S5). The precedence items (ATR-S3: a refused frame drops the frame, not the NPC; ATR-S9; ATR-N1; ATR-N2's
   `hello`) are tests or fixed kinds before the fixtures freeze.
2. **Red-first tests 1 and 3:** the hash probe in the worker's first frame, with its module's package-qualified
   exemption in `tests/test_determinism.py` (ST-S3); the codec refuses a pickle.
3. **Codec-level bounds** (§4.3's codec half): a worker whose decoder receives one byte at a time reassembles the frame
   (a host writer that never blocks the tick on a slow reader is part 8's); half a frame yields nothing; NaN, ±Infinity,
   `1e400` and `bool` refused, each planted. The host-level bounds (the world advancing past a silent worker, `hung`, a
   failed NPC's empty buffer) are part 8's.
4. **The scripted double:** a worker-side agent that answers frames from a script, mints its invocation pids from its
   own sequencer at dispatch (standing in for G17 and Maxim's `EventSequencer`; the host copies, never mints: a test
   plants a host-side mint and goes red), and emits arrival records in part 0's shape. Its pids take `PhysicalEventId`'s
   shape as part 0 settled, and it has a null-pid mode, as real pymaxim at the lock behaves, with its own golden
   fixture; what a null pid breaks downstream is a strict red gate in part 5. It invents no behaviour the contract
   doesn't give Maxim.
6. **The worker's lifecycle:** the channel loop, `hello` carrying the seal's success report (part 2's exit status keeps
   refusals only), part 2's seal tests re-pointed onto `hello`, named in the commit, and the test that the worker's main
   loop is measured (`checklists.md`, ST-S2).
5. **The worker's checks** (§4.4): the value check before each push, a bite counted, planted with a stub modulator
   writing during cognition (X1, Y2); `world_owned_sensors` equals the bound set, an anonymous `world_set_axis` on a
   bound sensor returns `False`, planted with an empty tuple (Y8); the thread baseline at `agent_ready` by name
   multiset, planted with a new thread at the third park (C2); each re-baseline logs its delta (R4); one
   `evaluate_failures` per agent step on a cognition tick (D2-S2, B-F-N4); the worker refuses
   `MAXIM_ENABLE_BODY_STATE_PROMPT` (D2-S3); the bindings-digest refusal, planted by editing only the worker's copy
   (W4). OD-EA7's real-pymaxim step-and-park is part 5's.

**Not yours:** any host loop, barrier or pump (part 8); the efference copy's host behaviour and settle invariant
(part 9); restore (part 11).

## Files you may touch

`src/simcore/adapters/agents/`, `pyproject.toml`, `scripts/gate_rows_agents.py`, `scripts/lint_inputs.py` (the codec's
channel reads, if `FS_METHODS` flags them), `tests/` (new test modules, `test_determinism.py`'s exemption),
`tests/fixtures/` (the codec's goldens), `docs/generated/`, `docs/design/npcs_and_sem.md` (errata only, in place),
`docs/plans/checklists.md` (as state), `docs/roadmap.md` (the Agents row) and `docs/design/reviews/agents_codec/`.

## Review

Executor, Architecture, Wire integrity, Concurrency and lanes, Trust boundary, Determinism and replay, and
Bio-faithful integration (the double). One round, one delta, then stop ([`rules.md`](rules.md)).

## Ids

Ask the coordinating session before minting any id, then mint it as `records_layout.md` §5 says (O200).

## Exit test

```bash
set -e
ls tests/fixtures/ | grep -q 'agents'   # the codec's goldens, every kind
.venv/bin/pytest -q tests/test_determinism.py tests/test_formats.py
ls tests/ | grep -q 'agents_codec'      # red-first 1 and 3, bounds, the double, the worker's checks
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Every plant above is named in the commit with the test it turned red. Then `prepush: PASS <sha>` and every CI job
read as `rules.md` says (six jobs since O169).
