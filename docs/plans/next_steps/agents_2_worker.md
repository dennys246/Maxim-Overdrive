# Agent line, part 2: the worker process (`phase1/agents-worker`)

Part 2 of the agent line's cut (O228; the cut's one owner is `docs/design/reviews/agents_audit/audit.md` §3). It builds
the worker as a process the test suite spawns, sealed and measured, before any codec. Its only callers are tests until
part 8 (O19). **Start when** O205's status pass (`phase1/inference-status`) and its fold session
(`phase1/inference-fold`; O229 holds acceptance for it) have merged with no BLOCKER the owner hasn't ruled on, and part
0 has merged; if either hasn't, stop and tell the owner. 5b PR (2) may still be open: it edits `CLAUDE.md`,
`pyproject.toml`, `gate_rows.py` and `tests/test_determinism.py` too, so merge `main` before your gate as `rules.md`
says. Follow [`rules.md`](rules.md).

**Your one job:** an agent worker process starts sealed (its environment, its stdio, its limits) on
POSIX and refuses elsewhere, with the tests that prove each seal.

## Scope

The items are `checklists.md`'s "The agent line's PR", unless named:
1. **Red-first test 2:** the worker's environment (`npcs_and_sem.md` §6.6), probed, with a planted real-home read; with
   no channel yet, the worker's seal is observed as its typed refusal to start (its exit status), never a test-only
   hook. The exit status carries refusals only: part 3 moves the success report to `hello` and re-points this part's
   seal tests onto it. Red-first test 1, the hash probe in the worker's first frame, needs a frame: part 3's.
2. **The spawn:** stdio not inherited (ATR-S1); rlimits and budgets for body and home (ATR-S10); the allowlist,
   with `MAXIM_OFFLINE`. The worker answers no message until part 3's codec exists.
3. **Platform and latch** (MS-S7, SEQ-S7): off POSIX the host refuses to spawn with a typed error; the pre-opened
   `socketpair` survives `engage()` (tell Maxim the residual is load-bearing, through the upstream lane);
   `maxim._offline` tests as part 5 writes them; Windows NPCs as part 0 ruled.
4. **Real Maxim off the test process** (TB-S4): a real-Maxim agent is built only inside a spawned worker; a test that
   `maxim.runtime` and `maxim.agents` are absent from pytest's `sys.modules` after the agent suite. `adapters.agents`
   becomes the second engine package that imports `maxim`: give it its row in `tests/test_input_allowlist.py` and its
   import contract, and correct CLAUDE.md's Layout line that names `sem/bridge.py` as the only one, in the same commit.
5. **One agent per worker** (`checklists.md`, "Replay ids", its last sentence): a worker steps one agent on one thread,
   never a pool, so it refuses to build a second agent, tested. The ids and the high-water mark in that item are part
   11's.
6. **Coverage follows the child** (ST-S2), its variables admitted by name through test 2's allowlist; the test that the
   worker's main loop is measured is part 3's, which builds that loop.
7. **Determinism** (ST-S3): CLAUDE.md's one-`Generator` rule rewritten for per-NPC streams, and Philox admitted in
   `NUMPY_RANDOM_ALLOWED` for Overdrive's streams only, in one commit.
8. **`data/agents/`** (ST-S5, TB-S6): a `version`, closed schemas, tunables in YAML, each value tagged `verified`,
   `to_verify` or `engineering`, a loader test that fails on `to_verify` outside a fixture; NPC keys and stream names
   refused as `bad_identity_key` when they hold a `:` (step 3b), a rejection test per key.
9. **The clock seam:** the named host-only timeout module `npcs_and_sem.md` §1 places in `adapters.agents`, the one
   injected host wall clock the worker's ceiling and the gateway's ceilings read (`inference_placement.md` §6.4), with
   its `NOT_SIMULATION` exemption in `tests/test_determinism.py`; part 6 uses it and builds no other.

**Not yours:** the channel codec, the double and the worker's checks (part 3); any host loop (part 8).

## Files you may touch

`src/simcore/adapters/agents/` (new, with its import contract and sealed set, `boundaries.md` §2), `CLAUDE.md` (the
determinism rule and the `maxim`-importer line only), `pyproject.toml`, `scripts/gate_rows_agents.py` (new: this line's
gate rows, so no part grows `gate_rows.py`), `scripts/lint_inputs.py` (`data/agents/`'s loader, a module of its own in
`INPUT_GATES`; `loaders.py` doesn't grow), `data/agents/`, `tests/` (`test_isolation.py`'s `ALLOWED_SPAWNS`,
`test_determinism.py`, `test_input_allowlist.py`, new modules), `docs/plans/checklists.md` (as state), `docs/roadmap.md`
(the Agents row), `docs/known_gaps/` (if part 0 ruled a gap) and `docs/design/reviews/agents_worker/`.

## Review

Executor, Architecture, Wire integrity, Concurrency and lanes, Trust boundary, and Determinism and replay. One round,
one delta, then stop ([`rules.md`](rules.md)).

## Ids

Ask the coordinating session before minting any id, then mint it as `records_layout.md` §5 says (O200).

## Exit test

```bash
set -e
test -d src/simcore/adapters/agents
.venv/bin/pytest -q tests/test_isolation.py tests/test_determinism.py tests/test_input_allowlist.py
ls tests/ | grep -q 'agents_worker'   # red-first 2, the latch, sys.modules, one agent, coverage, data/agents
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Red-first test 2 goes red first, then green; the planted real-home read and the planted `to_verify` are named in
the commit. Then `prepush: PASS <sha>` and every CI job read as `rules.md` says (six jobs since O169).
