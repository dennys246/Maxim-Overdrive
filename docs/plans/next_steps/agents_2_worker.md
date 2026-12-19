# Agent line, part 2: the worker process (`phase1/agents-worker`)

Part 2 of the agent line's cut (O228; the cut's one owner is `docs/design/reviews/agents_audit/audit.md` §3). It builds
the worker as a process the test suite spawns, sealed and measured, before any codec. Its only callers are tests until
part 8 (O19). **Start when** O205's status pass and its fold session (NW1, NF-2, TB-1) have merged with no BLOCKER the
owner hasn't ruled on, and part 0 has merged; if either hasn't, stop and tell the owner. 5b PR (2) may still be open: it
edits `CLAUDE.md`, `pyproject.toml`, `gate_rows.py` and `tests/test_determinism.py` too, so merge `main` before your
gate as `rules.md` says. Follow [`rules.md`](rules.md).

**Your one job:** an agent worker process starts sealed (its environment, its stdio, its limits) on
POSIX and refuses elsewhere, with the tests that prove each seal.

## Scope

The items are `checklists.md`'s "The agent line's PR", unless named:
1. **Red-first test 2:** the worker's environment (`npcs_and_sem.md` §6.6), probed, with a planted real-home read;
   with no channel yet, the worker's seal is observed as its typed refusal to start (its exit status), never a
   test-only hook. Red-first test 1, the hash probe in the worker's first frame, needs a frame: part 3's.
2. **The spawn:** stdio not inherited (ATR-S1); rlimits and budgets for body and home (ATR-S10); the allowlist,
   with `MAXIM_OFFLINE`. The worker answers no message until part 3's codec exists.
3. **Platform and latch** (MS-S7, SEQ-S7): off POSIX the host refuses to spawn with a typed error; the pre-opened
   `socketpair` survives `engage()` (tell Maxim the residual is load-bearing, through the upstream lane);
   `maxim._offline` tests as part 5 writes them; Windows NPCs as part 0 ruled.
4. **Real Maxim off the test process** (TB-S4): a real-Maxim agent is built only inside a spawned worker; a test that
   `maxim.runtime` and `maxim.agents` are absent from pytest's `sys.modules` after the agent suite.
5. **Coverage follows the child** (ST-S2), its variables admitted by name through test 2's allowlist, and a test that
   the worker's main loop is measured.
6. **Determinism** (ST-S3): CLAUDE.md's one-`Generator` rule rewritten for per-NPC streams, and Philox admitted in
   `NUMPY_RANDOM_ALLOWED` for Overdrive's streams only, in one commit.
7. **`data/agents/`** (ST-S5, TB-S6): a `version`, closed schemas, tunables in YAML, each value tagged `verified`,
   `to_verify` or `engineering`, a loader test that fails on `to_verify` outside a fixture; NPC keys and stream names
   refused as `bad_identity_key` when they hold a `:` (step 3b), a rejection test per key.

**Not yours:** the channel codec, the double and the worker's checks (part 3); any host loop (part 8).

## Files you may touch

`src/simcore/adapters/agents/` (new, with its import contract and sealed set, `boundaries.md` §2), `CLAUDE.md` (the
determinism rule only), `pyproject.toml`, `src/simcore/adapters/loaders.py` (split it first if this part would take it
past 500 lines), `scripts/gate_rows.py`, `data/agents/`, `tests/` (`test_isolation.py`'s `ALLOWED_SPAWNS`,
`test_determinism.py`, new modules), `docs/plans/checklists.md` (as state), `docs/roadmap.md` (the Agents row),
`docs/known_gaps/` (if part 0 ruled a gap) and `docs/design/reviews/agents_worker/`.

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
ls tests/ | grep -q 'agents_worker'   # red-first 2, the latch, sys.modules, coverage, data/agents
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Red-first test 2 goes red first, then green; the planted real-home read and the planted `to_verify` are named in
the commit. Then `prepush: PASS <sha>` and every CI job read as `rules.md` says (six jobs since O169).
