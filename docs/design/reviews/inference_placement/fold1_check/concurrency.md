# Status check on the inference fold (O229): Concurrency and lanes

Lens: Concurrency and lanes. Tree 78200112 (fold diff 9736d741..78200112), pymaxim 1.3.5. Read: IP F5, §2.5 to §2.7, §6.3, §9; IG §2 to
§5; `status_pass.md` §2.1, §3 to §5; `status_concurrency.md`; O229; known gap `npc-inference`; the checklist; OD-A25;
`phase1/agents-audit` (668c737a) `audit.md` §1, §3 and `citations_135.md`. Maxim 1.3.5: `utils/cancellation.py`,
`utils/http.py`, `openai_backend.py`, `maxim_peer_backend.py`. Ran `<scratchpad>/fold_concurrency/probe_leak.py` (loopback, my own silent
server, `env -i`, `.venv/bin/python -I`); output below.

## Probe output (pymaxim 1.3.5, `utils.http.post`, read timeout 0.8 s)

```
a1 bound, cancelled at 0.3: 0.46s HTTPTimeout abandoned
a2 same thread, no rebind (leaked binding): 0.01s HTTPTimeout abandoned
b  same thread, fresh event bound: 0.81s HTTPTimeout TimeoutPolicy
c  worker bind=True  (pool of 1, no ctx.run): 0.52s abandoned
c  worker bind=False (pool of 1, no ctx.run): event_seen=True 0.00s abandoned
c  worker bind=True  (ctx.run per task): 0.51s abandoned
c  worker bind=False (ctx.run per task): event_seen=False 0.81s TimeoutPolicy
d  new thread sees binding: False
e  genuine timeout, cancel set after it: 0.80s HTTPTimeout TimeoutPolicy
```

So a binding left set does leak: a later call on the same thread, or on a reused pool worker, that binds nothing is
born cancelled and dials nothing (`http.py:719-724`, `_refuse_if_cancelled`). A call that binds its own fresh event
overwrites it (b). Maxim's own rule: the token "must be passed to `reset_cancel_event` in a finally block to avoid
leaking the binding into other requests" (`cancellation.py:119-123`).

## Statuses

| Item | Severity | Status | Evidence |
|---|---|---|---|
| F5 (stale at 1.3.5; slot rule and liveness) | (status-pass item) | **fixed** for the slot rule and liveness; one false sub-claim, new finding NC-1 | IP §2.5: "The slot is still held until the `reply` or a kill; a bound cancel only makes that `reply` come sooner (F5, IG §3)." IG §3: "An attempt is finished only by its one `reply`, or by its gateway's death." Rerun: a cancel ends a peer read in about 0.25 s (probe a1: 0.46 s for a cancel at 0.3 s); the slot frees on that `reply`. Liveness: every wait is still bounded by the liveness ceiling from enqueue (IP §2.5); a cancel only shortens a hold. Leak across calls: IG §3 binds "per call", so every call binds its own event and a leaked one is overwritten (probe b). The contract holds; the reset or `ctx.run` is mechanism (below). |
| BF-c (cancelled call classified as load) | SHOULD-FIX | **fixed** for `maxim_peer`, its scenario; not on `openai_compatible` (NC-1) | IG §5: "`BackendDown` or `BackendTimeout` after our `cancel` (IP F5) → `cancelled`", and the `BackendTimeout` row now reads "otherwise". Rerun on the peer: a cancelled read raises `BackendTimeout` (`maxim_peer_backend.py:1267-1270`), our cancel came first, so `cancelled`: no load delay. **The race asked about:** the peer's `BackendTimeout` drops the cause (`elapsed_s` only), so the gateway can only key on its own cancel state, which the row does. A genuine transport timeout whose `cancel` frame is read before classification becomes `cancelled`; one classified before the frame becomes `failed(call_timeout)`. `cancelled` is neither host nor placement (IP §2.6 kind "—"; it is in neither §2.7 list), so it changes no health: one load signal lost, on a request that has already ended. `failed(call_timeout)` is placement load, which is true. Either order frees the slot on the `reply`; thread timing picks it, live only, and no thought or world outcome depends on it. Not a defect. |
| C-1 (host-collateral kills retry a wedged placement forever) | SHOULD-FIX | **deferred** | `status_pass.md` §5 (1), the owner's ruling (O229 (1): accepted "with ... the rest of the pass's §3"): "The other §3 findings are carried as named open items, each to fold before the agent-line part that builds its contract: ... the gateway channel and classification (NW2, C-1, C-2, N-P1, BF-c)." Reason: the owner limited the fold to NW1, NF-2, TB-1. Trigger: that part (part 6, `agents-inference-1`: "ceilings, the classification and outcome rows"). Weakness: `audit.md` part 6's row doesn't name C-1, C-2 or N-P1; only `fold_status.md` maps them to part 6. Contract text unchanged (IP §2.6 `failed(unreachable)` row, IG §4). |
| C-2 (a gateway that never reaches `ready`) | SHOULD-FIX (registration) | **deferred**, same record; **not registered as a Known gap** | Same `status_pass.md` §5 (1) line. IP §6.3 still lists only O50, F2, first hops and spend; `docs/known_gaps/npc-inference.md` is unchanged ("no streaming yet, load versus failure, first hops, spend"). IG §4 "A start that times out restarts with backoff but never counts" stands with no cost recorded. C-2 is carried, not registered. |
| N-P1 (tunables rule omits SDK backoff and retry count) | SHOULD-FIX | **deferred**, same record | Same line. IG §4 Tunables text is unchanged: "(1 + the retries the transport can't switch off) × `transport_timeout_s` at or below `call_ceiling_s`". |
| Concurrency N2 (chunks after a cancel, once streaming lands) | NIT | **open** | Not a §3 finding, so O229 (1) and `status_pass.md` §5 don't carry it. The OD-A25 row (`docs/roadmap.md:329`, IP §9) and the checklist still don't say the host drops chunks of a cancelled attempt; the fold edited neither. Only `fold_status.md` names "OD-A25's trigger". IG §3's protocol errors still cover only an attempt "this generation never accepted". |

## New findings (contract, on text the fold changed)

### NC-1. SHOULD-FIX: IP F5 ("as `BackendTimeout` ... verified on `maxim_peer` and `openai_compatible`") with IG §5's new cancel row

On `openai_compatible` a cancel never reaches the gateway as `BackendTimeout`. At 1.3.5 `complete_with_usage` catches
every exception in its retry loop (`openai_backend.py:497`), and on a cancel it breaks out: the loop head's
`is_cancelled()` (`:456-459`) or `_wait_unless_abandoned` (`:141-153`, called at `:523`, `:533`); with retries zeroed, `attempt <
max_retries` is false and it breaks anyway. It then returns `LLMResponse(content="")` (`:559`). IG §5 reads that as
"empty content and an `absent` stop reason → `failed(empty)`", and its cancel row covers exceptions only. IP §2.6 makes
`failed(empty)` **load** on `openai_compatible`. `citations_135.md`'s F5 row says the same ("openai's retry loop also
stops on `is_cancelled()`"), and `openai` is not in the lock, so the "verified" could not have been run in the locked
environment.

Failure scenario: a local model on `openai_compatible` (IP §2.2, the transport for every local model), `pinned`. The
player interrupts an NPC mid-thought; the host sends `cancel`; the gateway sets the bound event; the read ends and the
backend returns empty content; the gateway replies `failed(empty)`; IP §2.7 starts a load delay on a healthy
placement, and every queued request for that function waits it out. That is BF-c's scenario, one transport over. The
same holds on `anthropic` wherever its call returns `content=""` (`anthropic_backend.py:380-412`), which F5 already
marks unverified. The contract needs the cancel rule keyed to "after our `cancel`" for every result, empty content
included, or F5 must say the rule covers `maxim_peer` only.

No BLOCKER found. NC-1 is in text the fold added.

## Not findings

- **Binding scope (mechanism, part 6's checklist).** IG §3's "per call" is enough as contract. The build should bind a
  fresh event per attempt and reset it in `finally` (or run each call under `copy_context().run`), with a test that a
  call after a cancelled call on the same worker is not born cancelled (probe a2, c). No checklist line names it today.
