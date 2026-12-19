# Status pass (O205): Bio-faithful integration

Lens: Bio-faithful integration. Base e48e5176. pymaxim 1.3.5 (`<worktree>/.venv`). Read: IP §2.5–§2.7, §6, §8, §9;
IG §4–§6; `npcs_and_sem.md` §12.2; `docs/standards_backlog/B5-performance-budgets.md`; `docs/plans/checklists.md`;
`docs/roadmap.md` Phase 3 rows; `check_other_lenses.md`, `delta_bio_faithful.md`. Maxim origin/main read only at
**2f6aeb16**. Ran three loopback-only probes (below), no outward request.

## 1. Statuses

| Finding | Severity | Status | Evidence |
|---|---|---|---|
| N-N2 phantom interruptions | NIT | **fixed** (registration); closure not named | IP §6.2 now lists: "**Phantom interruptions.** A failed thought resumes the agent as `cancelled(prefix)` (§2.6), so how often an NPC is interrupted depends on its placement's health. No value crosses `AgentPort`, but the rate does." The finding's defect was "unregistered in §6.2's OPEN list"; it is registered, and `npcs_and_sem.md` §12.2 points there ("Inference placement's divergences are owned by `inference_placement.md` §6.2"). **It does not name what would close it:** no trigger, no Phase 3 item, no red gate, and no meter (B5 counts placement changes, not failed thoughts per NPC). It also doesn't say that Maxim's own failure path differs (§3 (b) below). Carried into the named open item (a). |
| N-3 per-NPC placement-change meter | NIT | **deferred** (I set it, home recorded) | `docs/standards_backlog/B5-performance-budgets.md`: "Owed rows (inference placement, `docs/design/inference_placement.md` §8): at `phase1/agents`, gateway start time, …, collateral attempts per kill **and per-NPC changes of placement within a function**". Home: B5. Trigger: `phase1/agents`. Reason: the meter needs the lane's code. Two residues, neither reopens it: IP §8's own [now] B5 list stops at "collateral attempts per kill", so IP restates the B5 list and is already out of step with it; and the original N-3's "they have no gate or trigger" is still true of §6.2 (item (a)). The checklist has no test for the meter (grep: "changes of placement", "phantom" find nothing in `docs/plans/checklists.md`). |

**Second opinions (owners are other readers):**
- **N-B1 (BLOCKER):** looks **fixed** to me. IG §6 now reads "everything it perceived from NPCs that held them, by any
  channel, transitively. A string an NPC authors into the world (an imagined-object label, written text) carries its
  author's taint when the intent applies, and perceiving it transfers that taint." Re-run: A's notice board carries
  {G}; B reads it and gains {G}; B is ineligible for `third_party`. Residue, safe-side only: IG §6's third OPEN names
  re-tainting by a *guest's* world text, not by NPC-authored text that carries G's taint after `purge(G)` on its author.
  That over-taints; it does not leak.
- **N-S2 (SHOULD-FIX):** looks **fixed**. IG §4: "A start that times out restarts with backoff but never counts,
  because a loaded machine starts slowly and load must never move a pinned function (O48)"; IP §2.7: "Kills and start
  timeouts never count." The scenario's step 3 no longer counts. Residue: "a process that exits before `ready` is a
  failed start" still counts, so an OOM kill under memory load can still mark a placement down. Load or fault:
  the Concurrency or Performance reader decides.

## 2. New findings

None on fold-changed text. One contract defect surfaced from the locked Maxim (IG §5, not fold-changed text, so
reported under §3 (b), not as a new finding).

## 3. O205 named open items assigned to this lens

### (a) The OPEN divergences

The intent label is OPEN for all eight, by section heading. None is labelled EARN or ANALOG, and none names a closing
trigger, a Phase 3 item or a red gate. `npcs_and_sem.md` §12.2's heading promises "each with a red gate when there is
code"; there is no code yet, so the promise is not yet broken, but nothing in the tree says which gate.

| # | Divergence | Where | Names what closes it? | Phase 3 item in roadmap? |
|---|---|---|---|---|
| 1 | Capability changes within one NPC's life | IP §6.2 | No. Meter: B5 (`phase1/agents`) | None cited |
| 2 | Fatigue from a weaker model | IP §6.2 | No | None cited |
| 3 | Observed latency varies per reply | IP §6.2 | No | None cited (OD-A25 bears on it; not linked) |
| 4 | Taint spreads and persists | IP §6.2 → IG §6 | No (a deliberate privacy cost; reads as accepted, not closable) | None |
| 5 | Phantom interruptions | IP §6.2 | No | None cited (OD-A14's reply variants bear on it; not linked) |
| 6 | Taint spreads through conversation, persists until purged | IG §6 | No | None |
| 7 | Clearing rests on the agent's purge reach (O26's lower bound) | IG §6 | No | Roadmap guest-session gate "memory provenance with a purge that survives relay and extraction" bears on it; not linked |
| 8 | A guest's world text keeps re-tainting | IG §6 | No | None |

Items 4 and 6 overlap: IP §6.2's "Taint spreads and persists" points to IG §6, which states it as its first OPEN.
Items 7 and 8 are listed only in IG §6; IP §6.2's pointer reaches them only through IG.

The Phase 3 items the designs do cite exist in `docs/roadmap.md`: OD-A14 (:318), OD-A23 (:327), OD-A24 (:328),
OD-A25 (:329), OD-I9 (:237), OD-I10 (:238). None of them is cited by an OPEN as its closer.

### (b) Maxim behaviour behind them, at 1.3.5 (and origin/main 2f6aeb16)

Probes (scratchpad `bio_faithful/`, run with `.venv/bin/python -I`):
- `probe.py`: backend signatures, error taxonomy, the failure fallback.
- `probe_cancel.py`: `utils.http.post` to my own silent loopback server, with a cancel event set at 0.6 s. Output:
  "HTTPTimeout after 0.78s: … The call was abandoned by its caller". The control without a cancel ran to its 1.5 s
  read timeout.
- `probe_peer_cancel.py`: `_MaximPeerBackend.complete_with_usage(stream=False)` against the same server, cancel at
  1.0 s. Output: "`BackendTimeout` after 1.08s; mro has BackendDown: False".

Findings:
1. **What Maxim does on a failed thought (N-N2's ground).** `agents/llm_worker.py:1332-1342`: an LLM failure becomes
   an `LLMProposal` with `strategy_used="fallback"`, `degraded=True`, carrying `original_request` so the loop can
   requeue it (bugs ledger D13); `runtime/loop_controller.py:1344-1412` requeues with a bounded budget, and
   `agent_loop.py:1159` counts consecutive fallbacks for stall detection. The fallback text is a canned reply that
   quotes the input (probe: "I'm not sure how to answer 'what is the fire doing'…"). So in Maxim a failed call is a
   degraded, retried turn, not an interruption. IP §2.6's mapping to `cancelled(prefix)` is the game's own choice. It
   is named as a divergence, but §6.2 doesn't say what it diverges from.
2. **Streaming (O50, F1) holds.** `complete_with_usage` takes `stream: bool` and no chunk sink on all three backends;
   `anthropic_backend.py:476-497` collects a stream into one `LLMResponse`. origin/main 2f6aeb16 is the same (no
   `chunk_sink`/`on_chunk` in `src/`). OD-A25 is still live.
3. **F2 holds.** `LLMResponse(content="")` returns: 5 in `anthropic_backend.py`, 2 in `openai_backend.py`, at 1.3.5 and
   at origin/main. OD-I9 is unfixed.
4. **F7 is stale in count, not in substance.** 1.3.5 has **nine** `BackendError` subclasses (adds
   `LocalModelUnavailable`, `AutRouterUnavailable`), at `types.py:83-303`, not seven at `:146-270`. None is a refusal.
   IG §5 has no row for the two new ones; they fall to "any other exception", `failed(unclassified)`, a fault.
5. **F5 and OD-A23 are stale at the locked version.** #1902 (merged after 043eab8f; `043eab8f` is an ancestor of
   origin/main, `db0ced38e` merged #1902) slices every read through `utils/http` under a bound cancel event and
   "httpx closes the connection, so the leader sees the client leave" (`utils/http.py:688-760`). So at 1.3.5 a cancel
   *does* end a non-streamed call early on the client side (probe 2). IP §2.5's rule (the slot is held until the
   `reply` or a kill) stays safe, because the reply simply comes sooner. But F5's sentence "no transport frees a slot
   early on cancel", and OD-A23's question, need re-reading against #1902. Whether the server stops generating stays
   IP §8's Phase 4 question.
6. **A cancelled call is classified as load (contract, IG §5).** At 1.3.5 a cancelled peer read raises
   **`BackendTimeout`**, not `BackendDown` (probe 3; `utils/http.py:1372-1375` "A timeout in type only … The router's
   own cancel guards (`_is_cancelled`) are what keep a cancelled call from cooling the server down";
   `maxim_peer_backend.py:1267-1270`). Same at origin/main (`http.py:1442-1445`, peer `:1420-1423`). IG §5's rows are
   "`BackendDown` after our cancel → `cancelled`" and "`BackendTimeout` → `failed(call_timeout)`". A gateway that
   cancels through Maxim's cancel event, as Maxim intends, therefore gets `failed(call_timeout)`, a load outcome, for
   every cancelled call. IP §2.7 then starts a load delay on a healthy placement each time a thought is interrupted
   or hits its ceiling. Maxim itself keys "cancelled" on its cancel state, not the exception type (`router.py:780-800`).
   Severity: SHOULD-FIX (contract: the classification table). It is not a fold-introduced defect, so I list it here
   for the coordinator to route; it is not a BLOCKER (no consent or determinism leak; it bends health, not the world).
7. **Lane models** (`worker_pool.py` LOCAL / CLOUD / PEER) hold at 1.3.5; the cited line moved (:72 → :83-94).
8. **OD-I10 has moved.** 1.3.5's `HTTPEndpoint.strict_address_check` docstring cites #1782: on an "any" endpoint it
   "still means no env proxy". The roadmap row still says "#1782 is open … in no release". Re-read before sending.
