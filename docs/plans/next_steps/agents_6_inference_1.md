# Agent line, part 6: the inference gateway, placement and lifecycle (`phase1/agents-inference-1`)

Part 6 of the agent line's cut (O228; the cut's one owner is `docs/design/reviews/agents_audit/audit.md` §3). It builds
the lane's model (MS-S8, O18; O46–O54) on a scripted transport: the placement files, one gateway per placement, its
channel, lifecycle and classification. Maxim's router is never built on this path. Its only callers are tests until part
8 (O19). **Start when** O205's status pass (`inference_placement.md`, `inference_gateway.md`) and its fold session (NW1,
NF-2, TB-1) have merged with no BLOCKER the owner hasn't ruled on, part 0 has merged, and the lock step that brings
`openai` into `constraints/` has merged (without it `openai_compatible` raises `OptionalDependencyError`); if any
hasn't, stop and tell the owner. Parts 1 to 3 may run beside you: you share `pyproject.toml`, `loaders.py` and
`gate_rows.py` with them, so merge `main` before your gate. Follow [`rules.md`](rules.md).

**Your one job:** an NPC's model request reaches exactly one placement through its gateway, or comes back as a typed
outcome, and every rule of the two designs that decides which has its test.

## Scope

The designs own the contract; the tests are `checklists.md`'s "The lane's model", its first paragraph's list:
1. **Where the code lives** (`inference_gateway.md` §1): `inference_wire` beside the loaders, the gateway adapter,
   and the three import contracts that hold the layout.
2. **The three files** (`inference_placement.md` §2.1–§2.2): formats, loaders and gate rows, and every rejection (an
   uncovered function, an unfitting envelope, a tier a no-degrade function forbids, an uncovered tokenizer family,
   `call_ceiling_s` not below the liveness ceiling, a `server` member declaring `max_in_flight`, mismatched endpoint
   ids); a missing local model with guests present refuses the session at start, typed (its showing in the client is
   part 8's, after step 7), never falling through to a remote placement.
3. **Eligibility, queues and selection** (IP §2.3–§2.4): per-placement and per-group queues; `single`, `pinned` and
   `spill`; a load delay never moving a pinned function.
4. **Slots, bounds and cancel** (IP §2.5), **re-derived first:** since pymaxim 1.3.5 (#1902), a bound cancel event ends
   an abandoned read and closes its connection (`utils/http.py:688–750`), so "no transport frees the slot early" and F5
   no longer hold as written (`reviews/agents_audit/citations_135.md`; O205's pass measured a cancel at 1.0 s ending as
   `BackendTimeout` at 1.07 s). Fold the corrected rule into §2.5 in place before writing its tests.
5. **The gateway** (IG §2–§4): one per placement, the channel, the lifecycle; cooldown, probe re-issue and
   down-for-session on failed starts only; the ceiling kill's trigger and collateral; one `reply` per attempt, late
   replies after a cancel.
6. **Classification and outcomes** (IG §5, IP §2.6): each row tested, no reason or outcome crossing `AgentPort`;
   `BackendError` has nine direct subclasses at 1.3.5, and `LocalModelUnavailable` and `AutRouterUnavailable` have
   no row: give each its row in §5, in place.
7. **Health** (IP §2.7) and the gates (IG §9).
8. **The clock seam** the ceilings read, built where part 0 put its one owner, so tests use no wall clock or sleep.

**Not yours:** caches, taint, provenance, `NO_PROXY` and the dial test (part 7); real transports (Phase 4); anything
in `host/`.

## Files you may touch

`src/simcore/` (the `inference_wire` module and the gateway adapter, `inference_gateway.md` §1),
`src/simcore/adapters/loaders.py` (split it first if this part would take it past 500 lines), `data/` (the three
files' defaults), `scripts/lint_inputs.py`, `scripts/gate_rows.py` (or its agents module), `pyproject.toml`, `tests/`,
`tests/fixtures/`, `docs/design/inference_placement.md` §2 and `docs/design/inference_gateway.md` §5 (in place, items
4 and 6), `docs/plans/checklists.md` (as state), `docs/roadmap.md` (the Agents row) and
`docs/design/reviews/agents_inference_1/`.

## Review

Executor, Architecture, Wire integrity, Trust boundary, Concurrency and lanes, and Performance. One round, one delta,
then stop ([`rules.md`](rules.md)).

## Ids

Ask the coordinating session before minting any id, then mint it as `records_layout.md` §5 says (O200).

## Exit test

```bash
set -e
.venv/bin/pytest -q tests/test_input_allowlist.py tests/test_formats.py tests/test_validation.py
ls tests/ | grep -q 'inference'     # the files, queues, policies, lifecycle, classification
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Every rejection in item 2 has a test proved red by its plant. Then `prepush: PASS <sha>` and every CI job read as
`rules.md` says (six jobs since O169).
