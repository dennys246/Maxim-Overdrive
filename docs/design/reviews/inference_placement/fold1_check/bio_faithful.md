# Status check on the inference fold: Bio-faithful integration

Lens: Bio-faithful integration. Tree: 78200112 (fold diff 9736d741..78200112). pymaxim 1.3.5 installed in
`<worktree>/.venv` (`__version__ = "1.3.5"`). Read: the fold diff, IP §1.3, §2.5 to §2.7, §4.2, §9; IG §1 to §3,
§5; O231; `status_pass.md` §3, §4; `docs/roadmap.md` OD-I10 and OD-A23 rows; `phase1/agents-audit`'s `audit.md` §3
and `citations_135.md`. Ran: greps over the installed `maxim/` package for every raise and construction of
`LocalModelUnavailable` and `AutRouterUnavailable`, for every caller of the four functions that raise them, and for
the cancel paths in `router.py`, `utils/http.py`, `openai_backend.py`, `maxim_peer_backend.py` and
`anthropic_backend.py`. No behaviour probe: `openai` is not installed in the locked venv (the known gap), so the
`openai_compatible` path below is read from code, not run.

| Item | Severity | Status | Evidence |
|---|---|---|---|
| F5 (stale at 1.3.5) | SHOULD-FIX (as the pass carried it) | **open** | IP F5 now says a bound cancel ends a read "as `BackendTimeout` ... verified on `maxim_peer` and `openai_compatible`". True for `maxim_peer` (pass's probe: 1.0 s to 1.07 s; peer checkpoints raise `BackendDown` at `maxim_peer_backend.py:575`, `:955`). Wrong for `openai_compatible`: the SDK's cancelled read is caught by `openai_backend.py`'s `except Exception`, the loop breaks on `is_cancelled()` (`:456`) or `_wait_unless_abandoned` (`:523`, `:533`), and the call returns `LLMResponse(content="")` (`:559`). No `BackendTimeout` reaches the gateway. "Verified" cannot be a run either: `openai` is not in the lock. |
| BF-c (a cancelled call classified as load) | SHOULD-FIX | **open** | Fixed for `maxim_peer` only. IG §5 now reads "`BackendDown` or `BackendTimeout` after our `cancel` (IP F5) → `cancelled`". Re-run on `openai_compatible`, the transport of every local model (IP §2.2): thought cancelled at 1 s; the read ends within 0.25 s; the backend returns empty content with no stop reason; IG §5 gives `failed(empty)`; IP §2.6 and §2.7 make that a **load** outcome on `openai_compatible`; a load delay starts on a healthy placement. Same failure as before, by the other exception-free path. |
| BF-c's parity question: does IG drive cancel as Maxim's router does? | (part of BF-c) | **diverges, not named** | Maxim keys "cancelled" on its cancel state, not the exception type: `router.py:780-799` (`_is_cancelled`) turns every provider-state write into a no-op for a cancelled call, success and failure alike, and `:1455`, `:1491` stop dispatch on it. IG §5 keys on two exception types. Nothing in IG or IP names this as a divergence from `router.py`. The gateway knows it sent `cancel` (IG §3), so it holds the same state Maxim's router reads. |
| F7 / O231 (nine subclasses; no row) | SHOULD-FIX | **fixed** | Nine direct subclasses at `types.py:156-303` (grep of `class ...(BackendError`). Every `raise` of either class in the package: `cli.py:244`, `runtime/lane_backends.py:1981`, `:2617`, `simulation/orchestrator.py:690`, `:693`, exactly O231's list. `console/handle.py:167` constructs one for its `fix_hint` and does not raise it. Enclosing functions: `_refuse_if_named_model_missing`, `_ensure_lane_profiles_available` (called only by `build_primary_router`), `build_run_router`, `_build_aut_router`. Their callers are `cli`, `api`, `agentic_runtime`, `console/handle`, `orchestrator`, `research_orchestrator`. No backend module (`*_backend.py`, `backend_protocol.py`, `cloud_dispatch.py`, `closed_local.py`, `utils/http.py`) and none of the peer backend's call-time imports (`llm_worker`, `llm_server`, `llm_call_registry`, `utils.cancellation`) reference any of them. IG §5's sentence and O231 match the tree. One looseness, not a defect: `cli.py:244` is a CLI refusal after an agent build, not strictly "when it builds a router". |
| OD-A23 reads "answered at 1.3.5 except `anthropic`, unverified" | NIT | **partly true** | The transport is freed on `maxim_peer` and on `openai_compatible` with a `base_url` (timing). `anthropic` is not unverified: it is "no". `anthropic_backend.py` imports only `is_shutdown_requested` and `shutdown_wait`, builds `Anthropic(api_key=..., timeout=...)` with its own client (`:240`), and has no cancel checkpoint; Maxim's own docstring says so (`router.py:1087`: "a read through `utils/http` is one (#1902), a backend outside it is not"). The row should say `anthropic` runs to its end. |
| Roadmap OD-I10 row stale for part 7 | SHOULD-FIX (records) | **open** | `docs/roadmap.md:238` still reads "#1782 is open (milestone 1.3.5), in no release", while IP §9 now reads "Answered at 1.3.5". The only place that hands the row to part 7 is `fold_status.md` §2 ("part 7's to update by its brief; not edited here"). `audit.md` §3's part 7 row names `NO_PROXY` as an item, not the roadmap row. No reason and trigger in the tree. Two documents now disagree on one Phase 3 item. |
| Roadmap OD-A23 row | NIT | **not stale in a claim, not updated** | `docs/roadmap.md:327` makes no F5 claim; it still reads as an open question while IP §9 calls it answered except `anthropic`. Same unrecorded hand-off as OD-I10. |

## New findings

**NB-1 (SHOULD-FIX), `inference_gateway.md` §5, the row "`BackendDown` or `BackendTimeout` after our `cancel`", and
`inference_placement.md` §1.3 F5.** Text this fold changed. The row ties `cancelled` to exception types that only
`maxim_peer` produces. Failure scenario: an NPC on a local `openai_compatible` model is interrupted three times in a
minute. Each cancel ends the read early and returns empty content; each is `failed(empty)`, a load outcome; the
placement sits in back-to-back load delays, and under `pinned` every queued thought for that function waits toward
the liveness ceiling. Placement health then tracks how often the player interrupts NPCs, not the server. This is
BF-c still standing; I list it here only because the fold's own F5 sentence ("as `BackendTimeout` ... verified on
`openai_compatible`") states the false premise the row rests on. Maxim's own rule (cancel state, not type) closes
both, and needs no new mechanism: the gateway already knows it sent `cancel`.

No other new contract defect in the text the fold changed, under this lens.

## Stop rule

This check found no BLOCKER in text the fold added. NB-1 is SHOULD-FIX, the same class as BF-c, which the owner
carried as SHOULD-FIX (O229). It does not bear on the three acceptance holds (NW1, NF-2, TB-1), which are other
lenses' rows.
