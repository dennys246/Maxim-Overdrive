# Agent line, part 6: the inference gateway, placement and lifecycle (`phase1/agents-inference-1`)

Part 6 of the agent line's cut (O228; the cut's one owner is `docs/design/reviews/agents_audit/audit.md` §3). It builds
the lane's model (MS-S8, O18; O46–O54) on a scripted transport: the placement files, one gateway per placement, its
channel, lifecycle and classification. Maxim's router is never built on this path. Its only callers are tests until part
8 (O19). **Start when** O205's status pass (merged, #181) and its fold session (`phase1/inference-fold`;
O229 holds acceptance for it) have merged with no BLOCKER the owner hasn't ruled on, parts 0 and 2 (the clock seam) have
merged, and the lock step that brings `openai` into `constraints/` (`phase1/openai-lock`, its roadmap row) has merged
(without it `openai_compatible` raises `OptionalDependencyError`); if any hasn't, stop and tell the owner. Parts 1, 3
and 4 may run beside you: you share `pyproject.toml` with them, so merge `main` before your gate. The designs are the
text `phase1/inference-fold` accepted, which folds the 1.3.5 changes (§2.5's cancel, §5's two rows, §6's address check);
you build to it and make errata only. Follow [`rules.md`](rules.md).

**Your one job:** an NPC's model request reaches exactly one placement through its gateway, or comes back as a typed
outcome, and every rule of the two designs that decides which has its test.

## Scope

The designs own the contract; the tests are `checklists.md`'s "The lane's model", its first paragraph's list:
1. **Where the code lives** (`inference_gateway.md` §1): `inference_wire` beside the loaders, the gateway adapter,
   and the three import contracts that hold the layout.
2. **The three files** (`inference_placement.md` §2.1–§2.2): formats, loaders and gate rows, and every rejection (an
   uncovered function, an unfitting envelope, a tier a no-degrade function forbids, an uncovered tokenizer family,
   `call_ceiling_s` not below the liveness ceiling, a `server` member declaring `max_in_flight`, mismatched endpoint
   ids); a missing local model with guests present refuses the session at start, typed, through the start check and
   error code item 9 adds to IG first (its showing in the client is part 8's, after step 7), never falling through to a
   remote placement.
3. **Eligibility, queues and selection** (IP §2.3–§2.4): per-placement and per-group queues; `single`, `pinned` and
   `spill`; a load delay never moving a pinned function.
4. **Slots, bounds and cancel**, built and tested to the fold's text (IP §2.5 and F5: since pymaxim 1.3.5 (#1902) a
   bound cancel event ends an abandoned read, `utils/http.py:688–750`;
   `docs/design/reviews/inference_placement/status_pass.md` measured a cancel at 1.0 s ending as `BackendTimeout` at
   1.07 s).
5. **The gateway** (IG §2–§4): one per placement, the channel, the lifecycle; cooldown, probe re-issue and
   down-for-session on failed starts only; the ceiling kill's trigger and collateral; one `reply` per attempt, late
   replies after a cancel.
6. **Classification and outcomes** (IG §5, IP §2.6): each row tested, no reason or outcome crossing `AgentPort`;
   `BackendError` has nine direct subclasses at 1.3.5; build and test `LocalModelUnavailable` and `AutRouterUnavailable`
   to the fold's text (rows, or build-time only, as the owner rules).
7. **Health** (IP §2.7) and the gates (IG §9).
8. **The clock seam** the ceilings read: part 2's module, never a second one, so tests use no wall clock or sleep.
9. **O229's carried items, first:** O229 carries named items (`docs/design/reviews/inference_placement/status_pass.md`
   §3 and §5 (1)) to fold before the part that builds their contract; this part's are NW2 (no field names the model the
   gateway calls), C-1 (host-collateral kills retry one placement forever), C-2 (a gateway that never reaches `ready`
   never goes down; register its Known gap), and N-P1 (IG §4's retry bound omits the SDK's backoff); and, by O239, the
   start check behind item 2's missing local model with guests present: how the gateway finds the model missing at open
   (probing the server's model list, say) and the typed error it refuses with, added to IG. Fold each into the design in
   place as this part's first commit, before its tests, with Bio-faithful integration added to this part's lenses for
   that commit.
10. **The delta round's deferrals** whose tests are this part's (`checklists.md`, "Deferred from the delta round"):
    probe outcomes that are neither success nor fault (D8) with the probe tests, a start ceiling (D9) with the ceiling
    tests, collateral cost per kill and a ceiling rule from the reply tail (D-5) with the kill tests, and slot
    reservation per function (C12) with the slot tests. Outbox overflow (D11) is part 8's; the rest are part 7's or
    Phase 4's.

**Not yours:** caches, taint, provenance, `NO_PROXY` and the dial test (part 7); real transports (Phase 4); anything
in `host/`.

## Files you may touch

`src/simcore/` (the `inference_wire` module, beside the loaders and registered in `INPUT_GATES`, and the gateway
adapter, `inference_gateway.md` §1; `loaders.py` doesn't grow), `CLAUDE.md` (the `maxim`-importer line: the adapter
imports `maxim.models.language`, so give it its row in `tests/test_input_allowlist.py` and its import contract,
`maxim-through-adapters`), `data/` (the three files' defaults), `scripts/lint_inputs.py`,
`scripts/gate_rows_inference.py` (new; `gate_rows.py` doesn't grow), `pyproject.toml`, `tests/`, `tests/fixtures/`,
`docs/design/inference_placement.md` and `docs/design/inference_gateway.md` (errata, and item 9's carried items, in
place), `docs/known_gaps/` (C-2), `docs/plans/checklists.md` (as state), `docs/roadmap.md` (the Agents row) and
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
