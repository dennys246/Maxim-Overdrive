# Delta 1 status pass: Determinism and replay

| Finding | Status | Read from the tree |
|---|---|---|
| DR-D1 SF clock reachable through the channel | **deferred**. Trigger: `agent_channel`'s first import of the clock. Reason: no module imports the clock yet, so the hole is not reachable on this branch. Recorded in `docs/plans/checklists.md` lines 641–643 (AR-D1, DR-D1) | The checklist row is there and the fold does not touch `pyproject.toml`. The contract's comment (`pyproject.toml` line 322) still says the channel alone "reaches that clock ... at any depth", which the finding asked to correct. That part is not folded, and the trigger should fix it too. |
| DR-D2 SF shipped stream keys unpinned | **fixed** | `test_the_shipped_stream_keys_are_pinned` is in `tests/test_agents_worker_streams.py`. I ran the module in the export: 18 passed. I renumbered `speed_trait` 2 to 9 in `streams.yaml`: 1 failed, 17 passed. Then I restored the file. |
| DR-D3 NIT CLAUDE.md's guard green under spawn-order keying | **fixed** | CLAUDE.md's Determinism `Guard:` now lists `test_one_npcs_first_draws_are_pinned`, which went red under the memoized-order mutation in delta 1. Residual: the test's comment at line 28 still says "built before and after, in either order", and that is still untrue. |
| DR-D4 NIT two refusal kinds; `TypeError` for range | **open** (in part) | In `agent_data.py`, `RUN_SEED_LIMIT` now sits above the `WORKER_LIMITS` comment, so that part is fixed. `hash_seed` still raises `TypeError` for an out-of-range int (`agent_channel.py` around line 84). The author kept it, giving "one rule, two exception types" as the only reason, and that restates the defect. No reviewer has accepted it. |
| DR-D5 NIT doubles pin `Generator.random` only | **deferred**. Trigger: `npc_stream`'s first caller. Reason: nothing draws a normal yet. Recorded in `docs/plans/checklists.md` lines 643–644 (DR-S5, DR-D5) | The checklist row says the first caller "pins the draws of the distribution it uses". It also carries the DR-S5 tick-and-sensor keying, which my delta 1 asked for. |

## New, for the coordinator

None in the determinism lens. The fold changes no stream, seed or clock code. The `close` reorder in `agent_channel.py::Worker.close` is the concurrency readers' lens.
