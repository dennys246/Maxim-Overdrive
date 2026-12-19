# Status pass: Concurrency and lanes (O205)

Lens: Concurrency and lanes. Base e48e5176, pymaxim 1.3.5 (not needed: every status here rests on our own contract
text). Read: IP §2.3 to §2.7, §6.2 to §6.4, §8; IG §3 to §5;
`npcs_and_sem.md` §4.4; `docs/plans/checklists.md` "The lane's model"; roadmap OD-A25; B5; known gap `npc-inference`;
the findings in `check_other_lenses.md` and `delta_concurrency.md`. `fold_check.md` only as a pointer. Ran nothing.

## Statuses

| Finding | Severity | Status | Evidence |
|---|---|---|---|
| N-S1 gateway crash never cools | SHOULD-FIX | **fixed** | IP §2.6, `failed(unreachable)` row: "placement: fault, including a gateway crash during the attempt; host only when collateral of a kill". IP §2.7: "A fault outcome starts a cooldown, and a cooling placement is ineligible." IP §2.4 `pinned`: "the first eligible placement in the list". Rerun: A's gateway is OOM-killed by the OS on each call. That is a crash, not a host kill: a fault, A cools, the retry goes to B. A's probe crashes too (a fault), so A cools again. No double count: a death the host caused is a kill (IG §4 lists the kills), and "After a kill. The old channel is closed before its attempts are declared", so the host knows the death was its own and the row's "host only when collateral of a kill" applies. A crash also never reaches "down" (IP §2.7: "Down for the session comes only from failed starts"), so crashes cool but never retire a placement. See new finding C-1 for the kills this row still treats as host collateral. |
| N-S2 start timeouts under load mark a pinned placement down | SHOULD-FIX | **fixed** | IG §4 "Starting": "A start that times out restarts with backoff but never counts, because a loaded machine starts slowly and load must never move a pinned function (O48)." IP §2.7: "Kills and start timeouts never count." Rerun: under load each restart passes `start_ceiling_s`, none counts, the placement is never down, the pinned function stays. What bounds a gateway that never starts: the request, not the gateway. IP §2.5: "The liveness ceiling ... starts when the request is enqueued. Past it, the request ends as `thought_failed(reason=timeout)`." The placement stays eligible (IP §2.3 lists only cooldown and down), so its requests wait and each ends at the ceiling. Restarts are spaced by backoff whose cap is "below the liveness ceiling" (IG §4 Tunables). No request waits forever. The cost of this choice is new finding C-2. |
| C7 instance model | SHOULD-FIX | **deferred** | `docs/plans/checklists.md`, "Deferred from the delta round (mechanism; trigger: writing that test in this step, unless Phase 4 is named)": "the instance model under concurrency (C7, Phase 4)". IP §8 Phase 4: "N concurrent calls with an injected auth failure. That test picks the instance model; if it needs more than one process per placement, that goes to the owner before it's built (O53)." Reason and trigger are written. |
| C9 bullet 1 orphaned server work after a kill | SHOULD-FIX | **deferred** | Same item as D6. Checklist: "disconnect behaviour of a non-streamed call (D6, Phase 4)". IP §8 Phase 4: "Whether a server aborts a non-streamed generation when the client disconnects. If it doesn't, the rule that frees slots after a kill is revisited." |
| C12 slot reservation per function | SHOULD-FIX | **deferred** | Checklist: "slot reservation per function (C12, on the slot-wait meter)". B5 row: "at Phase 4, ... slot wait, wait while another eligible placement was free". Liveness is not at stake: every slot wait ends at the ceiling (below). The delta's numeric trigger (speech waiting past about 1 s) is not written; only "on the slot-wait meter". |
| N2 chunks after cancel | NIT | **open** | The failure cannot happen today: IG §3, `chunk` is "**reserved**, never sent under O50". But the deferral itself is not written: neither OD-A25 (roadmap, IP §9) nor the checklist says that when streaming lands the host must drop chunks of a cancelled attempt. IG §3's protocol errors cover only "a `reply` or `chunk` for an attempt this generation never accepted", not one it accepted and then cancelled. One line in OD-A25's row or the checklist would make it deferred. |
| D6 disconnect under `stream=False` | SHOULD-FIX (mechanism) | **deferred** | As C9 bullet 1: checklist "(D6, Phase 4)" and IP §8 Phase 4 bullet 2, with the consequence written ("the rule that frees slots after a kill is revisited"). |
| D12 gateway sleeps on the injected clock | NIT (mechanism) | **deferred** | Checklist: "the gateway's own sleeps on the injected clock (D12, Phase 4)". IP §6.4 keeps the host side on one clock: "One injected host wall clock ... drives the lane, ceilings, delays, cooldowns and gateway supervision." |

## New findings (on text the fold changed)

### C-1. SHOULD-FIX (contract): IP §2.6, `failed(unreachable)` row "host only when collateral of a kill", with IG §4 "What kills a gateway"

The fold closed N-S1 for crashes but routed every kill except the call ceiling to host collateral. IG §4 kills a
gateway for "no `pong` within `ping_ceiling_s` while an attempt is in flight", a protocol error, or a full outbox. IP
§2.5 attributes only the call-ceiling kill ("The call that passed the bound ends as `failed(call_timeout)`"). For the
other three, every attempt on the gateway is "collateral of a kill": host-attributed, retried, no cooldown, and kills
never count toward down.

Failure scenario: `agent_inference` pinned to `[A, B]`. A's server returns a body that wedges the gateway in native
code holding the GIL, so pongs stop on every call. Each attempt ends in a ping kill,
host collateral, retried on A. A never cools and B is never used: N-S1's never-cools scenario, one route over. Every
thought ends `thought_failed(timeout)` at the ceiling for the session. The contract needs to say which attempt, if
any, a ping, protocol or outbox kill attributes to the placement.

### C-2. SHOULD-FIX (contract, Known gap registration): IG §4 "A start that times out ... never counts", with IP §6.3

The fold chose to treat every start timeout as load. The other side of that choice is unregistered: a gateway that
hangs before `ready` for a non-load reason (an import that blocks, an endpoint check that never returns) is never
down and never cooled. Under `pinned` and `single`, every request waits on it until the ceiling, for the whole
session, with no failover. This is the same shape as F2 ("a hard-down server looks like load"), but on every
transport, `maxim_peer` and loopback included. IP §6.3 and `docs/known_gaps/npc-inference.md` name only F2, which is
limited to "the cloud and OpenAI-compatible transports". Either the start-hang case is a named Known gap with its
cost, or the contract tells a hang from a slow start.

## Liveness, end to end

The anchor is IP §2.5: the liveness ceiling "starts when the request is enqueued", and past it the request ends as
`thought_failed(reason=timeout)`. `npcs_and_sem.md` §4.4: "under every policy, a thought past its liveness ceiling,
counted from enqueue ..., ends as `thought_failed(reason=timeout)`, a logged record, so the world always moves again".
Each wait, checked against it:

- **Slot wait:** a request queued for a slot is enqueued, so the ceiling bounds it. The holder is bounded too: "A
  slot is held from dispatch until its attempt finishes", and `call_ceiling_s` (refused at load unless "below the
  smallest liveness ceiling", IP §2.2) kills any call past it. A slot held by a cancelled attempt is freed at the
  latest by that kill (IP §2.5, "held until the `reply` or a kill").
- **Cooling:** IP §2.4, "the request waits for it, bounded by the liveness ceiling".
- **Load delay:** IP §2.7, "requests keep waiting for it until the liveness ceiling".
- **Retries:** IP §2.6, "bounded by the liveness ceiling, as new attempts" of the same request.
- **Restarting gateway:** not named on its own, but the placement stays eligible and its requests are already
  enqueued, so the general ceiling bounds them. The restart loop is spaced by backoff below the ceiling (IG §4).
- **Start:** `start_ceiling_s` "below the liveness ceiling" (IG §4). A start that never succeeds is bounded per
  request, not per gateway (C-2 is the cost, not a liveness hole).
- **Down, consent, budget:** end "at once as `unavailable`" (IP §2.4). **Stopping:** "a bounded wait, then a kill"
  (IG §4). **The channel:** each reader "never blocks on a write", and a full outbox kills (IG §3, §4).
- **The world:** under `dilate`, "the host doesn't step past a segment's modelled time until it has arrived", and the
  ceiling ends that wait; `stop` ends it at once (`npcs_and_sem.md` §4.4). `Simulation.step` never calls a model.

**No unbounded wait found.** One looseness, not a liveness hole: the probe "is re-issued until one ends in `ok` or in
a fault" (IP §2.7), with no bound of its own on a run of load outcomes. Each attempt is bounded by `call_ceiling_s` and
requests behind it by their own ceilings. Whether a probe is a real request is not said.

## O205 named open items

None is assigned to this lens.
