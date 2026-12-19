# Agent line, part 5: the real-Maxim red gates (`phase1/agents-gates`)

Part 5 of the agent line's cut (O228; the cut's one owner is `docs/design/reviews/agents_audit/audit.md` §3). It
writes the strict red gates that hold real Maxim to the contract, each in a spawned worker, so every divergence the
line names is measured, not argued. **Start when** part 3 has merged; if it hasn't, stop and tell the owner. Follow
[`rules.md`](rules.md).

**Your one job:** every real-Maxim divergence the agent line names is a strict red gate that goes red for its cause
alone, with a passing control.

## Scope

The items are `checklists.md`'s "The agent line's PR", unless named. Each gate builds its agent only inside a spawned
worker, with the allowlist and `MAXIM_OFFLINE` (TB-S4), against the locked pymaxim, and states the narrowest `raises=`
(S-F5). Each gate is first classed as CLAUDE.md's three kinds say: verification and determinism (red-first 4's state
digest) are never future bars. A future bar is tracked, never dropped: each gets its Phase 3 row with the trigger that
flips it, a passing test that the membrane carries the stimulus, and a note citing the Maxim plan. The rows: red-first
4, OD-A15; red-first 6, OD-A18; OD-A20, a known divergence Maxim declined (no flipping trigger: say so); OD-EA7 and the
null-pid gate from part 3 (OD-EA16) are `embeddable_agent_DRAFT.md` items the Tier A paragraph carries, so cite that;
red-first 5 (credit at two step rates) and wall-clock forgetting (#1361 Q5) have no row yet, so add them (ask the
coordinator for ids).
1. **Red-first tests 4 to 6:** resume at the modelled landing tick with a state digest that can go red (the stepped
   `think`, OD-A15, is Maxim's: a strict red gate until it ships); credit shares at two step rates against pymaxim;
   a tool's duration from the host in world time, never `_observe_energy_cost`'s wall clock (`tool_dispatch.py:729`
   at Maxim `2f6aeb16d`).
2. **OD-EA7:** a real-pymaxim test that makes one LLM step and parks, `xfail(strict=True, raises=AssertionError)`
   (`LLMCall_0`; R1). Maxim merged its thread guard after 1.3.6 as a check on its own suite: re-read whether it gives an
   embedder anything before writing the reason.
3. **OD-A20's two gates, as part 0 redesigned them** (O204), each proven to measure the leak by a control that plants
   similarity at 1.0 and passes.
4. **Wall-clock forgetting** (`npcs_and_sem.md` §12.2; #1361 Q5), with its unshifted control.
5. **`maxim._offline`:** tests that need it name the release that ships it (POSIX only at 1.3.5).
6. **`raises=` on every gate** this line adds; a tooling test that fails on an `xfail` without one is B34's, so cite it.

**Not yours:** fixing any divergence (Maxim's, through its process); the four slice 2 gaps (Phase 4 bars, part 0).

## Files you may touch

`tests/` (the gate modules), `docs/roadmap.md` (the Phase 3 rows above, new or existing, and the Agents row),
`docs/plans/checklists.md` (as state) and `docs/design/reviews/agents_gates/`.

## Review

Executor, Bio-faithful integration, Determinism and replay, and Concurrency and lanes. One round, one delta, then stop
([`rules.md`](rules.md)).

## Ids

Ask the coordinating session before minting any id, then mint it as `records_layout.md` §5 says (O200).

## Exit test

```bash
set -e
.venv/bin/pytest -q tests/test_tooling_config.py -k 'red_gates'
ls tests/ | grep -q 'agents_gates'
.venv/bin/pytest -q tests/ -k 'agents_gates' -rx   # each gate reported xfail with its reason
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Each gate's control passes, and each gate is shown red for its cause by the run the commit names. Then
`prepush: PASS <sha>` and every CI job read as `rules.md` says (six jobs since O169).
